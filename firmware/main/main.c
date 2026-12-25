/* Kestrel ground station. Network, configuration and read-only instrumentation.
 * Deliberately no flight-control, actuation, arming, launch or navigation code.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
#include <math.h>
#include <sys/stat.h>
#include <unistd.h>
#include "soc/soc_caps.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "esp_log.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "esp_mac.h"
#include "esp_http_server.h"
#include "esp_timer.h"
#include "esp_random.h"
#include "esp_system.h"
#include "esp_spiffs.h"
#include "nvs_flash.h"
#include "nvs.h"
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "driver/uart.h"
#include "core/flight_computer.h"
#include "core/receiver_diag.h"
#include "lwip/sockets.h"
#include "lwip/inet.h"
#include "cJSON.h"

#define HOST "192.168.4.1"
#define PROFILE_LIMIT 2048
#define LOG_LIMIT (128*1024)
static const char *TAG="kestrel";
static SemaphoreHandle_t lock;
static nvs_handle_t nvs;
static char profile_json[PROFILE_LIMIT];
static char session[24];
static i2c_master_bus_handle_t bus;
static i2c_master_dev_handle_t ina, imu;
static bool receiver_configured=false, receiver_uart_ready=false, imu_configured=false;
static krc_diag_t rc_diag;
static bool filesystem_ok=false;
static double shunt=0.1;
static const char *const pins[]={"servo_left","servo_right","esc","gps_rx","gps_tx","i2c_sda","i2c_scl","receiver_rx"};
static const char *default_profile="{\"servo_left\":-1,\"servo_right\":-1,\"esc\":-1,\"gps_rx\":-1,\"gps_tx\":-1,\"i2c_sda\":-1,\"i2c_scl\":-1,\"receiver_rx\":-1,\"gps_baud\":9600,\"imu_address\":104,\"ina_address\":64,\"shunt_ohms\":0.1,\"left_center_us\":1500,\"right_center_us\":1500,\"esc_idle_us\":1000}";
static int getint(cJSON *j,const char *name,int def) {cJSON *v=cJSON_GetObjectItemCaseSensitive(j,name);return cJSON_IsNumber(v)?v->valueint:def;}
static bool valid_gpio(int i,bool output) {
    if(i==-1)return true;
    if(i<0||i>=SOC_GPIO_PIN_COUNT||!GPIO_IS_VALID_GPIO(i))return false;
#if CONFIG_IDF_TARGET_ESP32
    if(i>=6&&i<=11)return false; /* reserved for flash */
#endif
    return !output||GPIO_IS_VALID_OUTPUT_GPIO(i);
}
static bool num(cJSON *j,const char *name,double lo,double hi,bool integer){
    cJSON *v=cJSON_GetObjectItemCaseSensitive(j,name);
    return cJSON_IsNumber(v)&&isfinite(v->valuedouble)&&v->valuedouble>=lo&&v->valuedouble<=hi&&(!integer||floor(v->valuedouble)==v->valuedouble);
}
static bool profile_valid(cJSON *j){
    if(!cJSON_IsObject(j))return false;
    int seen[8];
    for(int k=0;k<8;k++){
        /* Older profiles omitted receiver_rx; retain their settings. */
        if(k!=7||cJSON_GetObjectItemCaseSensitive(j,pins[k])){
            if(!num(j,pins[k],-1,48,true))return false;
        }
        int n=getint(j,pins[k],-1);
        if(!valid_gpio(n,k!=3&&k!=7))return false;
        for(int p=0;p<k;p++)if(n>=0&&seen[p]==n)return false;
        seen[k]=n;
    }
    if((seen[5]<0)!=(seen[6]<0))return false;
    if(getint(j,"imu_address",104)==getint(j,"ina_address",64))return false;
    return num(j,"gps_baud",1200,115200,true)&&num(j,"imu_address",8,119,true)&&num(j,"ina_address",8,119,true)&&num(j,"shunt_ohms",0.001,1,false)&&num(j,"left_center_us",1000,2000,true)&&num(j,"right_center_us",1000,2000,true)&&num(j,"esc_idle_us",900,1200,true);
}
static void load_profile(void){
    size_t sz=sizeof(profile_json);
    if(nvs_get_str(nvs,"profile",profile_json,&sz)!=ESP_OK)strlcpy(profile_json,default_profile,sizeof(profile_json));
    cJSON *j=cJSON_Parse(profile_json);
    if(!profile_valid(j))strlcpy(profile_json,default_profile,sizeof(profile_json));
    cJSON_Delete(j);
}
static void sensor_init(void){
    cJSON *j=cJSON_Parse(profile_json);
    if(!j)return;
    int sda=getint(j,"i2c_sda",-1),scl=getint(j,"i2c_scl",-1);
    cJSON *v=cJSON_GetObjectItemCaseSensitive(j,"shunt_ohms");
    if(cJSON_IsNumber(v))shunt=v->valuedouble;
    if(sda>=0&&scl>=0){
        imu_configured=true;
        i2c_master_bus_config_t b={.i2c_port=I2C_NUM_0,.sda_io_num=sda,.scl_io_num=scl,.clk_source=I2C_CLK_SRC_DEFAULT,.glitch_ignore_cnt=7,.flags.enable_internal_pullup=true};
        if(i2c_new_master_bus(&b,&bus)==ESP_OK){
            i2c_device_config_t dev={.dev_addr_length=I2C_ADDR_BIT_LEN_7,.device_address=getint(j,"ina_address",64),.scl_speed_hz=100000};
            if(i2c_master_bus_add_device(bus,&dev,&ina)!=ESP_OK)ina=NULL;
            dev.device_address=getint(j,"imu_address",104);
            if(i2c_master_bus_add_device(bus,&dev,&imu)!=ESP_OK)imu=NULL;
        }else bus=NULL;
    }
    int rx=getint(j,"receiver_rx",-1);
    receiver_configured=rx>=0;
    if(receiver_configured){
        /* Dedicated receive-only diagnostic UART. No TX pin is configured. */
        const uart_config_t cfg={.baud_rate=115200,.data_bits=UART_DATA_8_BITS,
            .parity=UART_PARITY_DISABLE,.stop_bits=UART_STOP_BITS_1,
            .flow_ctrl=UART_HW_FLOWCTRL_DISABLE,.source_clk=UART_SCLK_DEFAULT};
        if(uart_param_config(UART_NUM_1,&cfg)==ESP_OK&&
           uart_set_pin(UART_NUM_1,UART_PIN_NO_CHANGE,rx,UART_PIN_NO_CHANGE,UART_PIN_NO_CHANGE)==ESP_OK&&
           uart_driver_install(UART_NUM_1,256,0,0,NULL,0)==ESP_OK)receiver_uart_ready=true;
    }
    cJSON_Delete(j);
}
static void receiver_task(void *arg){
    (void)arg;
    uint8_t bytes[128];
    while(receiver_uart_ready){
        int n=uart_read_bytes(UART_NUM_1,bytes,sizeof(bytes),pdMS_TO_TICKS(40));
        if(n>0){
            xSemaphoreTake(lock,portMAX_DELAY);
            krc_observe(&rc_diag,bytes,(size_t)n,(uint64_t)(esp_timer_get_time()/1000));
            xSemaphoreGive(lock);
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    vTaskDelete(NULL);
}
static bool read_reg(uint8_t reg,uint16_t *value){
    uint8_t bytes[2];
    if(!ina||i2c_master_transmit_receive(ina,&reg,1,bytes,2,50)!=ESP_OK)return false;
    *value=((uint16_t)bytes[0]<<8)|bytes[1];return true;
}
static cJSON *sample(void){
    cJSON *j=cJSON_CreateObject();
    cJSON_AddStringToObject(j,"session",session);
    cJSON_AddNumberToObject(j,"t",(double)(esp_timer_get_time()/1000000));
    cJSON_AddNumberToObject(j,"heap",esp_get_free_heap_size());
    uint16_t b=0,s=0;
    /* INA219 bus and shunt registers. Reads only, power-on defaults assumed.
       Current estimate uses the explicitly configured physical shunt value. */
    if(read_reg(2,&b)&&read_reg(1,&s)&&!(b&1)){
        double volts=(b>>3)*0.004;
        double amps=(int16_t)s*0.00001/shunt;
        cJSON_AddNumberToObject(j,"voltage",volts);
        cJSON_AddNumberToObject(j,"current",amps);
        cJSON_AddNumberToObject(j,"power",volts*amps);
        cJSON_AddStringToObject(j,"status","INA219 read-only");
    }else{
        cJSON_AddNullToObject(j,"voltage");cJSON_AddNullToObject(j,"current");cJSON_AddNullToObject(j,"power");
        cJSON_AddStringToObject(j,"status",bus?"Sensor unavailable":"I2C not configured");
    }
    ks_observation_t observation={
        .receiver_configured=receiver_configured,.receiver_seen=rc_diag.seen,
        .receiver_last_ms=rc_diag.last_valid_ms,.receiver_frames=rc_diag.valid_frames,
        .receiver_errors=rc_diag.invalid_frames,.imu_configured=imu_configured};
    uint8_t reg=0x75,identity=0;
    /* Identity register only; do not wake, configure or calibrate the IMU. */
    if(imu&&i2c_master_transmit_receive(imu,&reg,1,&identity,1,50)==ESP_OK){
        observation.imu_responded=true;observation.imu_identity=identity;
    }
    kfc_snapshot_t snap=kfc_snapshot(&observation,(uint64_t)(esp_timer_get_time()/1000));
    cJSON_AddStringToObject(j,"receiver",ks_receiver_name(snap.status.receiver));
    cJSON_AddStringToObject(j,"imu",ks_imu_name(snap.status.imu));
    cJSON_AddNumberToObject(j,"receiver_frames",snap.receiver_frames);
    cJSON_AddNumberToObject(j,"receiver_errors",snap.receiver_errors);
    if(snap.status.receiver_age_known)cJSON_AddNumberToObject(j,"receiver_age_ms",(double)snap.status.receiver_age_ms);
    else cJSON_AddNullToObject(j,"receiver_age_ms");
    if(observation.imu_responded)cJSON_AddNumberToObject(j,"imu_identity",snap.imu_identity);
    else cJSON_AddNullToObject(j,"imu_identity");
    cJSON_AddBoolToObject(j,"pilot_override_verified",false);
    cJSON_AddBoolToObject(j,"actuation_supported",false);
    return j;
}
static void logger_task(void *arg){
    while(1){
        xSemaphoreTake(lock,portMAX_DELAY);
        if(filesystem_ok){
            struct stat st;
            if(stat("/data/current.jsonl",&st)==0&&st.st_size>LOG_LIMIT){
                remove("/data/previous.jsonl");
                rename("/data/current.jsonl","/data/previous.jsonl");
            }
            cJSON *j=sample();char *s=cJSON_PrintUnformatted(j);cJSON_Delete(j);
            if(s){FILE *f=fopen("/data/current.jsonl","a");if(f){fprintf(f,"%s\n",s);fclose(f);}free(s);}
        }
        xSemaphoreGive(lock);vTaskDelay(pdMS_TO_TICKS(15000));
    }
}
static esp_err_t json_send(httpd_req_t *r,cJSON *j){
    char *s=cJSON_PrintUnformatted(j);cJSON_Delete(j);
    if(!s)return httpd_resp_send_err(r,HTTPD_500_INTERNAL_SERVER_ERROR,"JSON allocation failed");
    httpd_resp_set_type(r,"application/json");httpd_resp_set_hdr(r,"Cache-Control","no-store");
    esp_err_t e=httpd_resp_sendstr(r,s);free(s);return e;
}
static bool local_request(httpd_req_t *r,bool mutation){
    char host[64],origin[96];
    if(httpd_req_get_hdr_value_str(r,"Host",host,sizeof(host))!=ESP_OK||strcmp(host,HOST)!=0)return false;
    if(mutation&&httpd_req_get_hdr_value_len(r,"Origin")>0){
        if(httpd_req_get_hdr_value_str(r,"Origin",origin,sizeof(origin))!=ESP_OK||strcmp(origin,"http://" HOST)!=0)return false;
    }
    return true;
}
static esp_err_t deny(httpd_req_t *r){return httpd_resp_send_err(r,HTTPD_403_FORBIDDEN,"Use the local device portal.");}
static esp_err_t status_get(httpd_req_t *r){
    if(!local_request(r,false))return deny(r);
    xSemaphoreTake(lock,portMAX_DELAY);cJSON *j=sample();xSemaphoreGive(lock);return json_send(r,j);
}
static esp_err_t config_get(httpd_req_t *r){
    if(!local_request(r,false))return deny(r);
    xSemaphoreTake(lock,portMAX_DELAY);cJSON *j=cJSON_Parse(profile_json);xSemaphoreGive(lock);return json_send(r,j);
}
static esp_err_t config_post(httpd_req_t *r){
    if(!local_request(r,true))return deny(r);
    char type[64];if(httpd_req_get_hdr_value_str(r,"Content-Type",type,sizeof(type))!=ESP_OK||strcmp(type,"application/json"))return httpd_resp_send_err(r,HTTPD_400_BAD_REQUEST,"JSON required");
    if(r->content_len<=0||r->content_len>=PROFILE_LIMIT)return httpd_resp_send_err(r,HTTPD_400_BAD_REQUEST,"Profile too large or empty");
    char *buffer=calloc(1,r->content_len+1);if(!buffer)return ESP_FAIL;
    size_t received=0;while(received<r->content_len){
        int n=httpd_req_recv(r,buffer+received,r->content_len-received);
        if(n<=0){free(buffer);return ESP_FAIL;}received+=n;
    }
    cJSON *j=cJSON_Parse(buffer);free(buffer);
    if(!profile_valid(j)){cJSON_Delete(j);return httpd_resp_send_err(r,HTTPD_400_BAD_REQUEST,"Invalid or duplicate GPIO / sensor values");}
    char *s=cJSON_PrintUnformatted(j);cJSON_Delete(j);if(!s||strlen(s)>=PROFILE_LIMIT){free(s);return ESP_FAIL;}
    xSemaphoreTake(lock,portMAX_DELAY);
    esp_err_t e=nvs_set_str(nvs,"profile",s);if(e==ESP_OK)e=nvs_commit(nvs);
    if(e==ESP_OK)strlcpy(profile_json,s,sizeof(profile_json));
    xSemaphoreGive(lock);free(s);
    if(e!=ESP_OK)return httpd_resp_send_err(r,HTTPD_500_INTERNAL_SERVER_ERROR,"Profile could not be saved");
    cJSON *out=cJSON_CreateObject();cJSON_AddBoolToObject(out,"saved",true);cJSON_AddBoolToObject(out,"restart_required",true);return json_send(r,out);
}
static esp_err_t i2c_get(httpd_req_t *r){
    if(!local_request(r,false))return deny(r);
    cJSON *j=cJSON_CreateObject(), *a=cJSON_AddArrayToObject(j,"addresses");
    xSemaphoreTake(lock,portMAX_DELAY);
    if(bus)for(int n=8;n<120;n++)if(i2c_master_probe(bus,n,15)==ESP_OK)cJSON_AddItemToArray(a,cJSON_CreateNumber(n));
    xSemaphoreGive(lock);return json_send(r,j);
}
static esp_err_t stream_file(httpd_req_t *r,const char *path,bool *first){
    FILE *f=fopen(path,"r");if(!f)return ESP_OK;
    char line[768];esp_err_t e=ESP_OK;
    while(fgets(line,sizeof(line),f)){
        cJSON *j=cJSON_Parse(line);if(!j)continue;char *s=cJSON_PrintUnformatted(j);cJSON_Delete(j);if(!s)continue;
        if(!*first)e=httpd_resp_sendstr_chunk(r,",");
        *first=false;
        if(e==ESP_OK)e=httpd_resp_sendstr_chunk(r,s);
        free(s);
        if(e!=ESP_OK)break;
    }
    fclose(f);return e;
}
static esp_err_t history_get(httpd_req_t *r){
    if(!local_request(r,false))return deny(r);
    httpd_resp_set_type(r,"application/json");httpd_resp_set_hdr(r,"Cache-Control","no-store");
    xSemaphoreTake(lock,portMAX_DELAY);bool first=true;
    esp_err_t e=httpd_resp_sendstr_chunk(r,"{\"samples\":[");
    if(e==ESP_OK&&filesystem_ok)e=stream_file(r,"/data/previous.jsonl",&first);
    if(e==ESP_OK&&filesystem_ok)e=stream_file(r,"/data/current.jsonl",&first);
    if(e==ESP_OK)e=httpd_resp_sendstr_chunk(r,"]}");
    xSemaphoreGive(lock);
    if(e==ESP_OK)e=httpd_resp_send_chunk(r,NULL,0);
    return e;
}
/* Web assets embedded from the exact published ground-station frontend. */
#define ASSET(name) extern const unsigned char name##_start[] asm("_binary_" #name "_start"); extern const unsigned char name##_end[] asm("_binary_" #name "_end")
ASSET(index_html);ASSET(app_js);ASSET(model_js);ASSET(sw_js);ASSET(manifest_json);ASSET(icon_svg);
static esp_err_t asset(httpd_req_t *r,const unsigned char *start,const unsigned char *end,const char *type){
    httpd_resp_set_type(r,type);httpd_resp_set_hdr(r,"Cache-Control","no-cache");
    size_t n=end-start;if(n&&start[n-1]==0)n--;return httpd_resp_send(r,(const char*)start,n);
}
static esp_err_t web_get(httpd_req_t *r){
    const char *p=r->uri;
    if(!local_request(r,false)){
        httpd_resp_set_status(r,"303 See Other");
        httpd_resp_set_hdr(r,"Location","http://" HOST "/");
        return httpd_resp_sendstr(r,"Open the Kestrel portal.");
    }
    if(!strcmp(p,"/")||!strcmp(p,"/index.html"))return asset(r,index_html_start,index_html_end,"text/html; charset=utf-8");
    if(!strcmp(p,"/app.js"))return asset(r,app_js_start,app_js_end,"application/javascript");
    if(!strcmp(p,"/model.js"))return asset(r,model_js_start,model_js_end,"application/javascript");
    if(!strcmp(p,"/sw.js"))return asset(r,sw_js_start,sw_js_end,"application/javascript");
    if(!strcmp(p,"/manifest.json"))return asset(r,manifest_json_start,manifest_json_end,"application/manifest+json");
    if(!strcmp(p,"/icon.svg"))return asset(r,icon_svg_start,icon_svg_end,"image/svg+xml");
    if(!strncmp(p,"/api/",5))return httpd_resp_send_err(r,HTTPD_404_NOT_FOUND,"Unknown API");
    httpd_resp_set_status(r,"302 Found");httpd_resp_set_hdr(r,"Location","http://" HOST "/");return httpd_resp_sendstr(r,"Open the Kestrel portal.");
}
static void web_start(void){
    httpd_config_t config=HTTPD_DEFAULT_CONFIG();config.uri_match_fn=httpd_uri_match_wildcard;config.max_uri_handlers=12;config.stack_size=8192;config.send_wait_timeout=8;config.lru_purge_enable=true;
    httpd_handle_t server=NULL;ESP_ERROR_CHECK(httpd_start(&server,&config));
    httpd_uri_t u[]={{.uri="/api/status",.method=HTTP_GET,.handler=status_get},{.uri="/api/config",.method=HTTP_GET,.handler=config_get},{.uri="/api/config",.method=HTTP_POST,.handler=config_post},{.uri="/api/i2c",.method=HTTP_GET,.handler=i2c_get},{.uri="/api/history",.method=HTTP_GET,.handler=history_get},{.uri="/*",.method=HTTP_GET,.handler=web_get}};
    for(int i=0;i<sizeof(u)/sizeof(*u);i++)ESP_ERROR_CHECK(httpd_register_uri_handler(server,&u[i]));
}
/* Minimal wildcard DNS response to common captive portal discovery requests. */
static void dns_task(void *arg){
    int sock=socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);if(sock<0){vTaskDelete(NULL);return;}
    struct sockaddr_in local={.sin_family=AF_INET,.sin_port=htons(53),.sin_addr.s_addr=htonl(INADDR_ANY)};
    if(bind(sock,(struct sockaddr*)&local,sizeof(local))<0){close(sock);vTaskDelete(NULL);return;}
    uint8_t p[512];
    for(;;){
        struct sockaddr_in client;socklen_t s=sizeof(client);
        int n=recvfrom(sock,p,sizeof(p)-16,0,(struct sockaddr*)&client,&s);if(n<17||p[2]&0x80||p[4]!=0||p[5]!=1)continue;
        int i=12;while(i<n&&p[i]&&p[i]<=63){int len=p[i];i+=1+len;}
        if(i+5>n||p[i]!=0)continue;
        i++;
        uint16_t qtype=(p[i]<<8)|p[i+1];i+=4;
        p[2]=0x81;p[3]=0x80;p[6]=0;p[7]=(qtype==1)?1:0;p[8]=p[9]=p[10]=p[11]=0;
        if(qtype==1){const uint8_t answer[]={0xc0,0x0c,0,1,0,1,0,0,0,5,0,4,192,168,4,1};memcpy(p+i,answer,sizeof(answer));i+=sizeof(answer);}
        sendto(sock,p,i,0,(struct sockaddr*)&client,s);
    }
}
static void wifi_start(void){
    ESP_ERROR_CHECK(esp_netif_init());ESP_ERROR_CHECK(esp_event_loop_create_default());esp_netif_t *netif=esp_netif_create_default_wifi_ap();
    configASSERT(netif);
    esp_netif_dns_info_t dns={.ip.type=ESP_IPADDR_TYPE_V4};
    dns.ip.u_addr.ip4.addr=ipaddr_addr(HOST);
    wifi_init_config_t init=WIFI_INIT_CONFIG_DEFAULT();ESP_ERROR_CHECK(esp_wifi_init(&init));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    uint8_t mac[6];ESP_ERROR_CHECK(esp_read_mac(mac,ESP_MAC_WIFI_SOFTAP));
    char ssid[32],password[16];snprintf(ssid,sizeof(ssid),"Kestrel-%02X%02X",mac[4],mac[5]);
    size_t sz=sizeof(password);
    if(nvs_get_str(nvs,"ap_password",password,&sz)!=ESP_OK||strlen(password)<8){
        const char alphabet[]="abcdefghjkmnpqrstuvwxyz23456789";
        for(int i=0;i<12;i++)password[i]=alphabet[esp_random()%(sizeof(alphabet)-1)];
        password[12]=0;
        ESP_ERROR_CHECK(nvs_set_str(nvs,"ap_password",password));ESP_ERROR_CHECK(nvs_commit(nvs));
    }
    wifi_config_t c={0};strlcpy((char*)c.ap.ssid,ssid,sizeof(c.ap.ssid));strlcpy((char*)c.ap.password,password,sizeof(c.ap.password));c.ap.ssid_len=strlen(ssid);c.ap.channel=6;c.ap.max_connection=2;c.ap.authmode=WIFI_AUTH_WPA2_PSK;
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_AP));ESP_ERROR_CHECK(esp_wifi_set_config(WIFI_IF_AP,&c));ESP_ERROR_CHECK(esp_wifi_start());
    /* The default AP netif can already have started DHCP. Reoffer its own DNS. */
    (void)esp_netif_dhcps_stop(netif);
    ESP_ERROR_CHECK_WITHOUT_ABORT(esp_netif_set_dns_info(netif,ESP_NETIF_DNS_MAIN,&dns));
    ESP_ERROR_CHECK_WITHOUT_ABORT(esp_netif_dhcps_start(netif));
    ESP_LOGI(TAG,"Join %s with password %s, then open http://" HOST "/",ssid,password);
}
void app_main(void){
    ESP_ERROR_CHECK(nvs_flash_init());ESP_ERROR_CHECK(nvs_open("kestrel",NVS_READWRITE,&nvs));
    lock=xSemaphoreCreateMutex();configASSERT(lock);
    snprintf(session,sizeof(session),"%08lx%08lx",(unsigned long)esp_random(),(unsigned long)esp_random());
    load_profile();sensor_init();
    if(receiver_uart_ready)xTaskCreate(receiver_task,"receiver_diag",3072,NULL,3,NULL);
    esp_vfs_spiffs_conf_t fs={.base_path="/data",.partition_label="storage",.max_files=4,.format_if_mount_failed=false};
    /* First-time blank partition is formatted only when explicitly provisioned. */
    filesystem_ok=esp_vfs_spiffs_register(&fs)==ESP_OK;
    if(!filesystem_ok)ESP_LOGW(TAG,"Archive storage not mounted; browser can still record live samples. See README for first-time filesystem setup.");
    wifi_start();web_start();
    xTaskCreate(dns_task,"portal_dns",4096,NULL,4,NULL);xTaskCreate(logger_task,"archive",4096,NULL,3,NULL);
}
