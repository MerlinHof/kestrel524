#include "flight_computer.h"
kfc_snapshot_t kfc_snapshot(const ks_observation_t *o,uint64_t now){
    kfc_snapshot_t s={.schema=1,.observed_ms=now,.status=ks_supervise(o,now)};
    if(o){s.receiver_frames=o->receiver_frames;s.receiver_errors=o->receiver_errors;s.imu_identity=o->imu_identity;}
    return s;
}
