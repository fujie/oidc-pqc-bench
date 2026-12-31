/* cpu_clock.c - estimate the effective core clock and the TSC rate from user space (x86-64).
 *
 * Runs a chain of dependent 64-bit multiplications. Each takes 3 cycles on current Intel
 * and AMD cores, so the elapsed time gives the clock the core really runs at. The
 * "cpu MHz" shown inside a guest is often only the nominal frequency.
 *
 * Prints one JSON object. Build and run:  cc -O2 -o cpu_clock tools/cpu_clock.c && ./cpu_clock
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#if !defined(__x86_64__)
int main(void) { puts("{}"); return 0; }
#else
#define ROUNDS 21

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static int cmp(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

int main(void) {
    const uint64_t n = 10000000; /* iterations per round, 8 multiplications each */
    double ghz[ROUNDS], t0 = now();
    uint64_t c0 = __builtin_ia32_rdtsc();
    for (int r = 0; r < ROUNDS; r++) {
        uint64_t x = 1;
        double s = now();
        for (uint64_t i = 0; i < n; i++)
            __asm__ volatile("imul %0,%0\n\timul %0,%0\n\timul %0,%0\n\timul %0,%0\n\t"
                             "imul %0,%0\n\timul %0,%0\n\timul %0,%0\n\timul %0,%0" : "+r"(x) : : "cc");
        ghz[r] = n * 8.0 * 3.0 / (now() - s) / 1e9;
    }
    double tsc = (double)(__builtin_ia32_rdtsc() - c0) / (now() - t0) / 1e9;
    qsort(ghz, ROUNDS, sizeof ghz[0], cmp);
    printf("{\"effective_ghz_median\": %.3f, \"effective_ghz_min\": %.3f, "
           "\"effective_ghz_max\": %.3f, \"tsc_ghz\": %.3f}\n",
           ghz[ROUNDS / 2], ghz[0], ghz[ROUNDS - 1], tsc);
    return 0;
}
#endif
