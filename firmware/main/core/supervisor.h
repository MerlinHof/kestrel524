#ifndef KESTREL_SUPERVISOR_H
#define KESTREL_SUPERVISOR_H
#include <stdint.h>
#include <stdbool.h>

/* Ground-only capability boundary.
 * Receiver frames prove a serial stream, NOT RF pilot authority.
 * This module cannot authorize or emit actuation.
 */
typedef enum {
    KS_RECEIVER_UNCONFIGURED,
    KS_RECEIVER_NO_DATA,
    KS_RECEIVER_STALE,
    KS_RECEIVER_STREAM_PRESENT
} ks_receiver_state_t;
typedef enum {
    KS_IMU_UNCONFIGURED,
    KS_IMU_UNRESPONSIVE,
    KS_IMU_UNRECOGNIZED,
    KS_IMU_MPU9250_PRESENT
} ks_imu_state_t;
typedef struct {
    bool receiver_configured;
    bool receiver_seen;
    uint64_t receiver_last_ms;
    uint32_t receiver_frames;
    uint32_t receiver_errors;
    bool imu_configured;
    bool imu_responded;
    uint8_t imu_identity;
} ks_observation_t;
typedef struct {
    ks_receiver_state_t receiver;
    ks_imu_state_t imu;
    bool receiver_age_known;
    uint64_t receiver_age_ms;
    bool actuation_supported;
    bool pilot_override_verified;
} ks_status_t;
ks_status_t ks_supervise(const ks_observation_t *observation,uint64_t now_ms);
const char *ks_receiver_name(ks_receiver_state_t state);
const char *ks_imu_name(ks_imu_state_t state);
#endif
