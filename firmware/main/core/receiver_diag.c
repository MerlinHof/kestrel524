#include "receiver_diag.h"
#include <string.h>
static void retain_suffix(krc_diag_t *d){
    size_t i=1;
    while(i<d->used&&d->bytes[i]!=0x20)i++;
    const size_t remain=d->used-i;
    if(remain)memmove(d->bytes,d->bytes+i,remain);
    d->used=remain;
}
void krc_observe(krc_diag_t *d,const uint8_t *data,size_t size,uint64_t now){
    if(!d||!data)return;
    for(size_t i=0;i<size;i++){
        uint8_t b=data[i];
        if(!d->used&&b!=0x20)continue;
        d->bytes[d->used++]=b;
        if(d->used==2&&d->bytes[1]!=0x40){d->invalid_frames++;retain_suffix(d);}
        if(d->used!=sizeof(d->bytes))continue;
        uint16_t check=0xffff;
        for(size_t k=0;k<30;k++)check=(uint16_t)(check-d->bytes[k]);
        uint16_t wire=(uint16_t)d->bytes[30]|((uint16_t)d->bytes[31]<<8);
        if(d->bytes[1]==0x40&&check==wire){
            d->valid_frames++;d->seen=true;d->last_valid_ms=now;d->used=0;
        }else{d->invalid_frames++;retain_suffix(d);}
    }
}
