/* The bytes a C trim built on isspace() removes, in the "C" locale, compared with Unicode White_Space. */
#include <ctype.h>
#include <stdio.h>
int main(void) {
    int n = 0;
    printf("c isspace (C locale, bytes 0-127):");
    for (int c = 0; c < 128; c++) if (isspace(c)) { printf(" %04X", c); n++; }
    printf("\t%d\n", n);
    return 0;
}
