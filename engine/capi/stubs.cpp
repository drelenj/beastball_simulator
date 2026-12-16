#include "cx.h"
int cx_create(const char *, cx_match **m) {
  if (m)
    *m = nullptr;
  return CX_UNIMPLEMENTED;
}
int cx_step(cx_match *, uint32_t) { return CX_UNIMPLEMENTED; }
int cx_snapshot(const cx_match *, uint8_t *, size_t *) {
  return CX_UNIMPLEMENTED;
}
int cx_load_snapshot(cx_match *, const uint8_t *, size_t) {
  return CX_UNIMPLEMENTED;
}
int cx_hash(const cx_match *, uint8_t *) { return CX_UNIMPLEMENTED; }
void cx_destroy(cx_match *) {}
