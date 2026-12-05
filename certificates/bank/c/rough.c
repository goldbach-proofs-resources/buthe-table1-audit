/* rough.c -- independent segmented Eratosthenes for the 562-rough indicator.
 *
 * "562-rough" = no prime divisor <= 562 (Lean: Rough 562 n : forall d, d.Prime
 *  -> d|n -> 562 < d).  Nothing here uses the wheel / masks / seeds of the
 *  Lean module: primes come from trial division, striking from real division.
 *
 * commands
 *   slots <a> <nslots> <slotw>       per-slot atom count, sum log n, tag min/max
 *   bits  <a> <n> <out>              bitmap (bit j) of val6 a j rough, j<n
 *   trial <a> <n> <out>              same, but by per-number trial division
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define NPM 128
static int P[NPM], NP;
static void mkprimes(void) {
    for (int m = 2; m <= 562; m++) {
        int ok = 1;
        for (int k = 0; k < NP; k++) { if ((long long)P[k]*P[k] > m) break; if (m % P[k] == 0) { ok = 0; break; } }
        if (ok) P[NP++] = m;
    }
}
static inline unsigned long long val6(unsigned long long A, unsigned long long j) {
    return A + 3*j + 1 + (j & 1);
}

/* sieving buffer */
static uint8_t *B; static unsigned long long NT;   /* NT numbers: (a, a+NT] */

static void sieve_all(unsigned long long a, unsigned long long nt) {
    NT = nt;
    unsigned long long nbytes = (nt + 7) / 8;
    B = (uint8_t*)malloc(nbytes);
    if (!B) { fprintf(stderr, "oom %llu\n", nbytes); exit(3); }
    memset(B, 0xFF, nbytes);
    for (int k = 0; k < NP; k++) {
        unsigned long long p = P[k];
        unsigned long long m0 = (a / p + 1) * p;      /* first multiple of p > a */
        if (m0 <= a) m0 += p;
        for (unsigned long long m = m0; m <= a + nt; m += p) B[(m - a - 1) >> 3] &= (uint8_t)~(1u << ((m - a - 1) & 7));
    }
    /* trailing bits past nt are garbage but never read */
}
static inline int isrough(unsigned long long i) { return (B[i >> 3] >> (i & 7)) & 1; }

int main(int argc, char **argv) {
    mkprimes();
    if (argc < 2) { fprintf(stderr, "need cmd\n"); return 2; }
    if (!strcmp(argv[1], "slots")) {
        unsigned long long a = strtoull(argv[2], 0, 10);
        long ns = atol(argv[3]); unsigned long long sw = strtoull(argv[4], 0, 10);
        unsigned long long nt = (unsigned long long)ns * sw;
        sieve_all(a, nt);
        long double tot = 0; unsigned long long totc = 0;
        printf("slot\tn\tcount\tsumlog\ttagmin\ttagmax\n");
        for (long s = 0; s < ns; s++) {
            long double sm = 0; unsigned long long c = 0;
            long long tmin = (1LL<<62), tmax = -1;
            unsigned long long lo = (unsigned long long)s * sw, hi = lo + sw;
            for (unsigned long long i = lo; i < hi; i++) if (isrough(i)) {
                unsigned long long n = a + i + 1;
                double lg = log((double)n);
                sm += (long double)lg;
                long long tg = (long long)(16777216.0 * lg);
                if (tg < tmin) tmin = tg; if (tg > tmax) tmax = tg;
                c++;
            }
            tot += sm; totc += c;
            printf("%ld\t%llu\t%llu\t%.21Lg\t%lld\t%lld\n", s, sw, c, sm, tmin, tmax);
        }
        fprintf(stderr, "TOTAL count=%llu sum=%.21Lg\n", totc, tot);
        free(B); return 0;
    }
    if (!strcmp(argv[1], "bits") || !strcmp(argv[1], "trial")) {
        unsigned long long a = strtoull(argv[2], 0, 10);
        unsigned long long n = strtoull(argv[3], 0, 10);
        if (!strcmp(argv[1], "bits")) sieve_all(a, 3*n + 8);
        unsigned long long nb = (n + 7) / 8;
        uint8_t *o = (uint8_t*)calloc(nb, 1);
        for (unsigned long long j = 0; j < n; j++) {
            unsigned long long v = val6(a, j); int r;
            if (!strcmp(argv[1], "bits")) r = isrough(v - a - 1);
            else { r = 1; for (int k = 0; k < NP; k++) if (v % P[k] == 0) { r = 0; break; } }
            if (r) o[j >> 3] |= (uint8_t)(1u << (j & 7));
        }
        FILE *f = fopen(argv[4], "wb"); fwrite(o, 1, nb, f); fclose(f);
        free(o); if (B) free(B);
        return 0;
    }
    fprintf(stderr, "bad cmd\n"); return 2;
}
