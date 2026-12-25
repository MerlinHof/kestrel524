#include "supervisor.h"
#include <stddef.h>

ks_status_t ks_supervise(const ks_observation_t *o,uint64_t now){
    ks_status_t s={.receiver=KS_RECEIVER_UNCONFIGURED,.imu=KS_IMU_UNCONFIGURED};
    if(!o)return s;
    if(o->receiver_configured){
        s.receiver=KS_RECEIVER_NO_DATA;
        if(o->receiver_seen&&now>=o->receiver_last_ms){
            s.receiver_age_known=true;
            s.receiver_age_ms=now-o->receiver_last_ms;
            /* Diagnostic display freshness only; never a flight-safety timer. */
            s.receiver=s.receiver_age_ms<=1000?KS_RECEIVER_STREAM_PRESENT:KS_RECEIVER_STALE;
        }
    }
    if(o->imu_configured){
        s.imu=!o->imu_responded?KS_IMU_UNRESPONSIVE:
          (o->imu_identity==0x71?KS_IMU_MPU9250_PRESENT:KS_IMU_UNRECOGNIZED);
    }
    /* Always false for the ground release: a UART stream does not establish
       a working RF link or independent pilot override. */
    s.actuation_supported=false;
    s.pilot_override_verified=false;
    return s;
}
const char *ks_receiver_name(ks_receiver_state_t s){
    switch(s){case KS_RECEIVER_UNCONFIGURED:return "Unconfigured";
    case KS_RECEIVER_NO_DATA:return "No valid serial data";
    case KS_RECEIVER_STALE:return "Serial data stale";
    case KS_RECEIVER_STREAM_PRESENT:return "Serial stream present";
    default:return "Unknown";}
}
const char *ks_imu_name(ks_imu_state_t s){
    switch(s){case KS_IMU_UNCONFIGURED:return "Unconfigured";
    case KS_IMU_UNRESPONSIVE:return "No I2C response";
    case KS_IMU_UNRECOGNIZED:return "Unrecognized ID";
    case KS_IMU_MPU9250_PRESENT:return "MPU-9250 identity detected";
    default:return "Unknown";}
}
