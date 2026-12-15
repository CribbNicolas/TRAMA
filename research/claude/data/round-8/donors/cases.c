/* C side of round 8: the rows of spec/cases whose "Why" column names C. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    volatile int64_t seven = 7, two = 2;
    volatile double half = 2.5, mhalf = -2.5, quarter = 0.5, big = 1e30;
    printf("div.-7%%2\t%lld\n", (long long)(-seven % two));
    printf("rnd.round(2.5)\t%g\n", round(half));
    printf("rnd.round(-2.5)\t%g\n", round(mhalf));
    printf("rnd.round(0.5)\t%g\n", round(quarter));
    printf("rnd.rint(2.5)\t%g\n", rint(half));
    printf("rnd.printf(%%.0f, 2.5)\t%.0f\n", half);
    printf("rnd.printf(%%.0f, -2.5)\t%.0f\n", mhalf);
    printf("rnd.printf(%%.0f, 0.5)\t%.0f\n", quarter);
    printf("rnd.llround(1e30)\t%lld\n", llround(big));
    printf("str.printf(%%g, 1.0)\t%g\n", 1.0);
    printf("str.printf(%%g, 1e21)\t%g\n", 1e21);
    if (argc > 1) { volatile int64_t m = INT64_MIN, n = -1; printf("div.min%%-1\t%lld\n", (long long)(m % n)); }
    return 0;
}
