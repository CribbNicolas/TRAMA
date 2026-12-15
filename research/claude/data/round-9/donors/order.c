/* Round 9, C: A3, the order of two arguments. C leaves it unspecified; this prints what GCC chose. */
#include <stdio.h>
static int first = 0;
static long fa(void) { if (!first) first = 'A'; return 1; }
static long fb(void) { if (!first) first = 'B'; return 2; }
static long add(long x, long y) { return x + y; }
int main(void) { add(fa(), fb()); printf("A3 add(fa(), fb()): first called\tf%c\n", first + 32); return 0; }
