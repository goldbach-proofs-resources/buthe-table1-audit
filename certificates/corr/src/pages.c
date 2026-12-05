/* pages.c -- independent N_j / W_j (Psi14:80-94) on the 2^24 tag grid.
 *
 *   N2(k)=#{(a,c)   in atoms(pCap4)^2   : tg a+tg c <= k}      W2(k) = sum of the tag sums
 *   N3(k)=#{(a,c,d) in atoms(tCap4)^3   : sum <= k}            W3(k) likewise
 *   N4(k)=#{...     in atoms(qCap4)^4   : sum <= k}            W4(k) likewise
 *   tg n = floor(2^24 ln n)   (a valid TagBound tag; the module's tg can differ by +1)
 *
 * prints one line per key:  k N2 W2 N3 W3 N4 W4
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
static const uint64_t PCAP4 = 1776203961ULL, TCAP4 = 3154891ULL, QCAP4 = 5603ULL;

static uint32_t *TG; static uint32_t *VAL;
static uint64_t NA, N3A, N4A;

static int cmpu32(const void *x, const void *y) {
    uint32_t a = *(const uint32_t *)x, b = *(const uint32_t *)y;
    return (a > b) - (a < b);
}

static void build(void) {
    uint64_t blk = 1u << 22;
    uint8_t *b = (uint8_t *)malloc((blk + 7) / 8);
    uint64_t alloc = (uint64_t)(PCAP4 * 0.10) + 1000;
    TG = (uint32_t *)malloc(alloc * 4); VAL = (uint32_t *)malloc(alloc * 4);
    if (!TG || !VAL || !b) { fprintf(stderr, "oom\n"); exit(3); }
    NA = 0; uint64_t near = 0;
    for (uint64_t lo = 0; lo < PCAP4; lo += blk) {
        uint64_t hi = lo + blk; if (hi > PCAP4) hi = PCAP4;
        uint64_t n = hi - lo;
        memset(b, 0xFF, (n + 7) / 8);
        for (int k = 0; k < NP; k++) {
            uint64_t p = P[k];
            uint64_t m0 = (lo / p + 1) * p;
            if (m0 < p) m0 = p;
            for (uint64_t m = m0; m <= hi; m += p) { uint64_t i = m - lo - 1; b[i >> 3] &= (uint8_t)~(1u << (i & 7)); }
        }
        for (uint64_t i = 0; i < n; i++) {
            if (!((b[i >> 3] >> (i & 7)) & 1)) continue;
            uint64_t v = lo + i + 1;
            if (v < 2) continue;
            long double t = 16777216.0L * logl((long double)v);
            long double fl = floorl(t);
            if (t - fl < 1e-6L || fl + 1 - t < 1e-6L) near++;
            TG[NA] = (uint32_t)fl; VAL[NA] = (uint32_t)v;
            NA++;
        }
    }
    free(b);
    N3A = 0; while (N3A < NA && VAL[N3A] <= TCAP4) N3A++;
    N4A = 0; while (N4A < NA && VAL[N4A] <= QCAP4) N4A++;
    fprintf(stderr, "atoms<=%llu : %llu (near-boundary tags %llu) N3A=%llu N4A=%llu tag[0]=%u tag[last]=%u\n",
        (unsigned long long)PCAP4, (unsigned long long)NA, (unsigned long long)near,
        (unsigned long long)N3A, (unsigned long long)N4A, TG[0], TG[NA - 1]);
}

typedef struct { uint32_t *v; uint64_t n; } PL;

static PL pairs_within(uint64_t n, uint64_t lim) {
    uint64_t cnt = 0, j = n;
    for (uint64_t i = 0; i < n && (uint64_t)TG[i] <= lim; i++) {
        uint64_t t = TG[i];
        while (j > 0 && (uint64_t)TG[j - 1] + t > lim) j--;
        if (j == 0) break;
        cnt += j;
    }
    PL r; r.n = 0; r.v = (uint32_t *)malloc((cnt ? cnt : 1) * 4);
    if (!r.v) { fprintf(stderr, "oom pairs %llu\n", (unsigned long long)cnt); exit(3); }
    j = n;
    for (uint64_t i = 0; i < n && (uint64_t)TG[i] <= lim; i++) {
        uint64_t t = TG[i];
        while (j > 0 && (uint64_t)TG[j - 1] + t > lim) j--;
        if (j == 0) break;
        for (uint64_t k = 0; k < j; k++) r.v[r.n++] = (uint32_t)(t + TG[k]);
    }
    qsort(r.v, r.n, 4, cmpu32);
    return r;
}

static void nw2(uint64_t k, uint64_t *N, long double *W) {
    uint64_t j = NA, cnt = 0; long double w = 0, S = 0;
    for (uint64_t i = 0; i < NA; i++) S += (long double)TG[i];      /* S = sum of the first j tags */
    for (uint64_t i = 0; i < NA && (uint64_t)TG[i] <= k; i++) {
        uint64_t t = TG[i], x = k - t;
        while (j > 0 && (uint64_t)TG[j - 1] > x) { j--; S -= (long double)TG[j]; }
        cnt += j;
        w += (long double)t * (long double)j + S;
    }
    *N = cnt; *W = w;
}
static void nw3(const PL *pl, uint64_t n, uint64_t k, uint64_t *N, long double *W) {
    uint64_t j = n, cnt = 0; long double w = 0, S = 0;
    for (uint64_t i = 0; i < n; i++) S += (long double)TG[i];
    for (uint64_t i = 0; i < pl->n && (uint64_t)pl->v[i] <= k; i++) {
        uint64_t s = pl->v[i], x = k - s;
        while (j > 0 && (uint64_t)TG[j - 1] > x) { j--; S -= (long double)TG[j]; }
        cnt += j;
        w += (long double)s * (long double)j + S;
    }
    *N = cnt; *W = w;
}

int main(int argc, char **argv) {
    mkprimes();
    if (argc < 2) { fprintf(stderr, "usage: pages key...\n"); return 2; }
    build();
    long nk = argc - 1;
    uint64_t *K = (uint64_t *)malloc(nk * 8);
    uint64_t kmax = 0;
    for (long i = 0; i < nk; i++) { K[i] = strtoull(argv[i + 1], 0, 10); if (K[i] > kmax) kmax = K[i]; }
    uint64_t lim = kmax - TG[0] + 4;
    PL pl3 = pairs_within(N3A, lim);
    PL pl4 = pairs_within(N4A, lim);
    fprintf(stderr, "pairlim=%llu pairs3=%llu pairs4=%llu\n", (unsigned long long)lim,
            (unsigned long long)pl3.n, (unsigned long long)pl4.n);
    long double *PQ = (long double *)malloc((pl4.n + 1) * sizeof(long double));
    PQ[0] = 0; for (uint64_t i = 0; i < pl4.n; i++) PQ[i + 1] = PQ[i] + (long double)pl4.v[i];
    printf("k\tN2\tW2\tN3\tW3\tN4\tW4\n");
    for (long i = 0; i < nk; i++) {
        uint64_t N2, N3, N4; long double W2, W3, W4;
        nw2(K[i], &N2, &W2);
        nw3(&pl3, N3A, K[i], &N3, &W3);
        /* quads: pairs of pairs; the inner prefix is over the sorted pair list */
        { uint64_t j = pl4.n, cnt = 0; long double w = 0;
          for (uint64_t a = 0; a < pl4.n && (uint64_t)pl4.v[a] <= K[i]; a++) {
              uint64_t s = pl4.v[a], x = K[i] - s;
              while (j > 0 && (uint64_t)pl4.v[j - 1] > x) j--;
              cnt += j; w += (long double)s * (long double)j + PQ[j];
          }
          N4 = cnt; W4 = w; }
        printf("%llu\t%llu\t%.0Lf\t%llu\t%.0Lf\t%llu\t%.0Lf\n", (unsigned long long)K[i],
               (unsigned long long)N2, W2, (unsigned long long)N3, W3,
               (unsigned long long)N4, W4);
    }
    return 0;
}
