#include <stdio.h>
#include <stdint.h>
#include <string.h>
__attribute__((noinline)) static float mac(float a, float b, float c) { return a * b + c; }
int main(void) { uint64_t s = 88172645463325252ull; uint32_t h = 0; for (int i = 0; i < 1000000; i++) { float v[3]; for (int k = 0; k < 3; k++) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; v[k] = (float)(s % 2000001) / 1000.0f - 1000.0f; } float r = mac(v[0], v[1], v[2]); uint32_t b; memcpy(&b, &r, 4); h = h * 31 + b; } printf("%08x\n", h); return 0; }
