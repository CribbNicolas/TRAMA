#include <stdio.h>
#include <string.h>
#include <stdint.h>
__attribute__((noinline)) static float norm2(const float* xs, int n) { float s = 0.0f; for (int i = 0; i < n; i++) s += xs[i] * xs[i]; return s; }
int main(void) { static float xs[1000]; for (int k = 0; k < 1000; k++) xs[k] = (float)k * 0.1f - 37.3f; float r = norm2(xs, 1000); uint32_t b; memcpy(&b, &r, 4); printf("%08x\n", b); return 0; }
