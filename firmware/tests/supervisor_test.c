#include <assert.h>
#include <stdio.h>
#include "supervisor.h"
#include "flight_computer.h"
#include "receiver_diag.h"
static void inhibited(kfc_snapshot_t s){
    assert(!s.status.actuation_supported);
    assert(!s.status.pilot_override_verified);
}
int main(void){
    ks_observation_t o={0};
    kfc_snapshot_t s=kfc_snapshot(&o,1000);
    assert(s.status.receiver==KS_RECEIVER_UNCONFIGURED);
    assert(s.status.imu==KS_IMU_UNCONFIGURED);inhibited(s);
    o.receiver_configured=true;
    s=kfc_snapshot(&o,1000);assert(s.status.receiver==KS_RECEIVER_NO_DATA);inhibited(s);
    o.receiver_seen=true;o.receiver_last_ms=1000;o.receiver_frames=9;
    s=kfc_snapshot(&o,2000);assert(s.status.receiver==KS_RECEIVER_STREAM_PRESENT&&s.status.receiver_age_ms==1000);inhibited(s);
    s=kfc_snapshot(&o,2001);assert(s.status.receiver==KS_RECEIVER_STALE);inhibited(s);
    s=kfc_snapshot(&o,999);assert(s.status.receiver==KS_RECEIVER_NO_DATA);inhibited(s);
    o.imu_configured=true;s=kfc_snapshot(&o,2000);assert(s.status.imu==KS_IMU_UNRESPONSIVE);
    o.imu_responded=true;o.imu_identity=0xff;s=kfc_snapshot(&o,2000);assert(s.status.imu==KS_IMU_UNRECOGNIZED);
    o.imu_identity=0x71;s=kfc_snapshot(&o,2000);assert(s.status.imu==KS_IMU_MPU9250_PRESENT);inhibited(s);
    s=kfc_snapshot(NULL,0);inhibited(s);
    krc_diag_t r={0};
    uint8_t packet[32]={0x20,0x40}; /* synthetic frame; channels are not decoded */
    uint16_t sum=0xffff-0x20-0x40;
    packet[30]=(uint8_t)sum;packet[31]=(uint8_t)(sum>>8);
    krc_observe(&r,packet,8,10);assert(!r.seen);
    krc_observe(&r,packet+8,24,11);assert(r.seen&&r.valid_frames==1&&r.last_valid_ms==11);
    packet[31]^=1;krc_observe(&r,packet,32,12);assert(r.invalid_frames==1&&r.last_valid_ms==11);
    packet[31]^=1;krc_observe(&r,packet,32,13);assert(r.valid_frames==2&&r.last_valid_ms==13);
    puts("PASS controller supervision / snapshot invariants / receiver framing diagnostics");return 0;
}
