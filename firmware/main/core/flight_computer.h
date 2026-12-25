#ifndef KESTREL_FLIGHT_COMPUTER_H
#define KESTREL_FLIGHT_COMPUTER_H
#include "supervisor.h"

/* Flight-computer status/telemetry boundary. No command or write API.
 * The HTTP task receives a snapshot by value, not mutable controller state.
 */
typedef struct {
    uint32_t schema;
    uint64_t observed_ms;
    ks_status_t status;
    uint32_t receiver_frames;
    uint32_t receiver_errors;
    uint8_t imu_identity;
} kfc_snapshot_t;
kfc_snapshot_t kfc_snapshot(const ks_observation_t *o,uint64_t now_ms);
#endif
