#ifndef KESTREL_RECEIVER_DIAG_H
#define KESTREL_RECEIVER_DIAG_H
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
/* Receive-only iBUS framing diagnostics. No channel decoding or commands. */
typedef struct {
    uint8_t bytes[32];
    size_t used;
    uint32_t valid_frames;
    uint32_t invalid_frames;
    bool seen;
    uint64_t last_valid_ms;
} krc_diag_t;
void krc_observe(krc_diag_t *d,const uint8_t *bytes,size_t size,uint64_t now_ms);
#endif
