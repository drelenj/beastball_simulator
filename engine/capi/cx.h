#ifndef CX_ABI_H
#define CX_ABI_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct cx_match cx_match;
enum { CX_UNIMPLEMENTED = -1 };
int cx_create(const char *rules_path, cx_match **out);
int cx_step(cx_match *, uint32_t ms);
int cx_snapshot(const cx_match *, uint8_t *buffer, size_t *size);
int cx_load_snapshot(cx_match *, const uint8_t *bytes, size_t size);
int cx_hash(const cx_match *, uint8_t out[32]);
void cx_destroy(cx_match *);
#ifdef __cplusplus
}
#endif
#endif
