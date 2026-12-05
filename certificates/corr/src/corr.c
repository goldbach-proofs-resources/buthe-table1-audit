/* corr.c -- independent computation of the corr4 half of Psi14 (goldbach.tech psi walk).
 *
 * Nothing here uses the Lean module's bank/masks/tables: the 562-rough atoms come from a
 * segmented Eratosthenes over the primes <= 562, the tags are floor(2^24 * ln n) (a valid
 * tag in the sense of Psi14 `TagBound`), and the moments are the plain definitions
 *
 *   pairMoment   b n = sum_{a,c in atoms b, a*c<=n}     log (a*c)
 *   tripleMoment b n = sum_{a,c,d  in atoms b, a*c*d<=n} log (a*c*d)
 *   quadMoment   b n = sum_{a,c,d,e in atoms b, acde<=n} log (a*c*d*e)
 *
 * commands
 *   moments <cap> <n>...      P2,P3,P4 at every n (cap = the atom bound; clamped to n/563)
 *   psi <X>                   psi(X) = sum_{p^k<=X} log p, by segmented sieve
 *   rough <cap>               count of atoms and sum of tags (sanity)
 *   count <a> <nslots> <w>    per-slot atom count (for the walk increments)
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

/* ---------------- atoms ---------------- */
static uint32_t *AV;   /* atom values            */
static uint32_t *AT;   /* atom tags (floored)    */
static uint64_t  NA;   /* number of atoms        */
static double    S24 = 16777216.0;

static void atoms_build(uint64_t cap, int want_tag) {
    uint64_t blk = 1u << 22;                 /* 4 Mi numbers per block */
    uint8_t *b = (uint8_t *)malloc((blk + 7) / 8);
    if (!b) { fprintf(stderr, "oom block\n"); exit(3); }
    /* upper bound of #atoms < cap/563*0.09 -- grow-on-demand instead of a guess */
    uint64_t alloc = (uint64_t)((double)cap * 0.10) + 1000;
    AV = (uint32_t *)malloc(alloc * sizeof(uint32_t));
    if (want_tag) AT = (uint32_t *)malloc(alloc * sizeof(uint32_t));
    if (!AV || (want_tag && !AT)) { fprintf(stderr, "oom atoms %llu\n", (unsigned long long)alloc); exit(3); }
    NA = 0;
    uint64_t badfrac = 0, near = 0;
    for (uint64_t lo = 0; lo < cap; lo += blk) {
        uint64_t hi = lo + blk; if (hi > cap) hi = cap;
        uint64_t n = hi - lo;                /* numbers lo+1 .. hi */
        memset(b, 0xFF, (n + 7) / 8);
        for (int k = 0; k < NP; k++) {
            uint64_t p = P[k];
            uint64_t m0 = (lo / p + 1) * p;  /* first multiple of p > lo */
            if (m0 == 0) m0 = p;
            for (uint64_t m = m0; m <= hi; m += p) {
                uint64_t i = m - lo - 1;
                b[i >> 3] &= (uint8_t)~(1u << (i & 7));
            }
        }
        for (uint64_t i = 0; i < n; i++) {
            if (!((b[i >> 3] >> (i & 7)) & 1)) continue;
            uint64_t v = lo + i + 1;
            if (v < 2) continue;
            AV[NA] = (uint32_t)v;
            if (want_tag) {
                long double lg = logl((long double)v);
                long double t = (long double)S24 * lg;
                long double fl = floorl(t);
                if (t - fl > 1.0L - 1e-6L || t - fl < 1e-6L) near++;
                if (fl < 0 || fl > 4294967295.0L) badfrac++;
                AT[NA] = (uint32_t)fl;
            }
            NA++;
        }
    }
    free(b);
    fprintf(stderr, "atoms<=%llu : %llu  (alloc %llu) near-boundary %llu bad %llu\n",
            (unsigned long long)cap, (unsigned long long)NA,
            (unsigned long long)alloc, (unsigned long long)near, (unsigned long long)badfrac);
}

/* count of atoms <= x (two-pointer free, binary search) */
static uint64_t cnt_le(uint64_t x) {
    if (NA == 0 || x < AV[0]) return 0;
    uint64_t lo = 0, hi = NA;         /* first index with AV[idx] > x */
    while (lo < hi) { uint64_t mid = (lo + hi) / 2; if (AV[mid] <= x) lo = mid + 1; else hi = mid; }
    return lo;
}

/* ---------------- moments ---------------- */
/* P4 helper: sorted list of pair products of the atoms <= sm (the only ones that can be
   a factor pair of a quadruple with product <= n), plus prefix sums of their logs */
static uint64_t *Q4V; static long double *Q4S; static uint64_t NQ4;
static int cmpu(const void *x, const void *y) {
    uint64_t a = *(const uint64_t *)x, b = *(const uint64_t *)y;
    return (a > b) - (a < b);
}

static void q4_build(uint64_t cap, uint64_t lim) {
    /* atoms <= cap whose value <= lim/563 (a quadruple factor is at most n/563^3) */
    uint64_t m = cnt_le(lim);
    uint64_t mc = cnt_le(cap); if (mc < m) m = mc;
    uint64_t n = (m < NA ? m : NA);
    NQ4 = 0;
    for (uint64_t a = 0; a < n; a++) if ((uint64_t)AV[a] <= cap)
        for (uint64_t c = 0; c < n; c++) if ((uint64_t)AV[c] <= cap) {
            uint64_t p = (uint64_t)AV[a] * AV[c];
            if (p > lim) break;
            NQ4++;
        }
    Q4V = (uint64_t *)malloc(NQ4 * sizeof(uint64_t));
    Q4S = (long double *)malloc((NQ4 + 1) * sizeof(long double));
    if (!Q4V || !Q4S) { fprintf(stderr, "oom q4 %llu\n", (unsigned long long)NQ4); exit(3); }
    uint64_t k = 0;
    for (uint64_t a = 0; a < n; a++) if ((uint64_t)AV[a] <= cap)
        for (uint64_t c = 0; c < n; c++) if ((uint64_t)AV[c] <= cap) {
            uint64_t p = (uint64_t)AV[a] * AV[c];
            if (p > lim) break;
            Q4V[k++] = p;
        }
    /* insertion into value order is not needed: sort by product (qsort, NQ4 is small) */
    qsort(Q4V, NQ4, sizeof(uint64_t), cmpu);
    Q4S[0] = 0;
    for (uint64_t i = 0; i < NQ4; i++) Q4S[i + 1] = Q4S[i] + logl((long double)Q4V[i]);
}

/* (count, logsum) of the ordered pairs (a,c) of atoms <= cap with a*c <= x */
static void pairstats(uint64_t cap, uint64_t x, uint64_t *cnt, long double *sl) {
    /* binary search on the sorted pair-product list */
    uint64_t lo = 0, hi = NQ4;
    while (lo < hi) { uint64_t mid = (lo + hi) / 2; if (Q4V[mid] <= x) lo = mid + 1; else hi = mid; }
    *cnt = lo; *sl = Q4S[lo];
}

static void moments(uint64_t cap, uint64_t n) {
    /* atoms actually allowed: value <= min(cap, n/563) */
    uint64_t hi = n / 563; if (cap < hi) hi = cap;
    uint64_t m = cnt_le(hi);

    /* P2 = sum log(a*c) = 2 sum_a log a * #{c <= n/a} */
    long double p2 = 0; uint64_t p2c = 0;
    uint64_t j = NA;                     /* one past the largest atom with AV <= n/AV[a] */
    for (uint64_t a = 0; a < m; a++) {
        uint64_t x = n / AV[a];
        while (j > 0 && (uint64_t)AV[j - 1] > x) j--;
        /* atoms j-1 .. 0 are <= x; also every atom is <= cap: A(x) = j */
        p2 += 2.0L * logl((long double)AV[a]) * (long double)j;
        p2c += j;
    }

    /* P3 = 3 sum_{a,c} log a * #{d <= min(cap,n/(ac))} ; dense count table up to cap' */
    uint64_t c3 = (n / 563 / 563) < cap ? (n / 563 / 563) : cap;   /* largest third factor */
    uint32_t *tab = (uint32_t *)calloc(c3 + 2, sizeof(uint32_t));
    if (!tab) { fprintf(stderr, "oom tab\n"); exit(3); }
    { uint64_t k = 0; for (uint64_t x = 0; x <= c3 + 1; x++) { while (k < NA && (uint64_t)AV[k] <= x && k < NA) k++; tab[x] = (uint32_t)k; } }
    long double p3 = 0; uint64_t p3c = 0;
    uint64_t mp = cnt_le(n / 563);       /* a,c must satisfy ac <= n/563 */
    for (uint64_t a = 0; a < mp; a++) {
        for (uint64_t c = 0; c < mp; c++) {
            uint64_t p = (uint64_t)AV[a] * AV[c];
            if (p > n / 563) break;
            uint64_t x = n / p; if (x > c3) x = c3;
            uint64_t d = tab[x];
            p3 += 3.0L * logl((long double)AV[a]) * (long double)d;
            p3c += d;
        }
    }
    free(tab);

    /* P4 = sum_{a,c,d,e} log(acde) = 4 sum_{pairs p} [ log p * A2(n/p) + M2(n/p) ]
       where A2/M2 = count / log-sum of ordered atom pairs with product <= n/p */
    q4_build(cap, n / 563 / 563);
    long double p4 = 0; uint64_t p4c = 0;
    for (uint64_t i = 0; i < NQ4; i++) {
        uint64_t x = n / Q4V[i];
        uint64_t cnt; long double sl;
        pairstats(cap, x, &cnt, &sl);
        p4 += logl((long double)Q4V[i]) * (long double)cnt + sl;   /* P4 = A + B, A = B */
        p4c += cnt;
    }

    printf("n=%llu cap=%llu atoms=%llu p2c=%llu p3c=%llu p4c=%llu\n",
           (unsigned long long)n, (unsigned long long)cap, (unsigned long long)NA,
           (unsigned long long)p2c, (unsigned long long)p3c, (unsigned long long)p4c);
    printf("P2=%.21Lg\nP3=%.21Lg\nP4=%.21Lg\n", p2, p3, p4);
}

static void psi_sieve(uint64_t X) {
    /* primes up to sqrt(X)+2 by simple sieve (the base list must reach sqrt(X)) */
    uint64_t L = (uint64_t)sqrtl((long double)X) + 2; if (L < 100000) L = 100000;
    uint8_t *s = (uint8_t *)calloc(L + 1, 1);
    for (uint64_t i = 2; i * i <= L; i++) if (!s[i]) for (uint64_t j = i * i; j <= L; j += i) s[j] = 1;
    uint64_t *pr = (uint64_t *)malloc(sizeof(uint64_t) * 10000); uint64_t np = 0;
    for (uint64_t i = 2; i <= L; i++) if (!s[i]) pr[np++] = i;
    free(s);
    fprintf(stderr, "base primes %llu\n", (unsigned long long)np);
    long double tot = 0; uint64_t npr = 0;
    uint64_t blk = 1u << 22;
    uint8_t *b = (uint8_t *)malloc((blk + 7) / 8);
    for (uint64_t lo = 0; lo < X; lo += blk) {
        uint64_t hi = lo + blk; if (hi > X) hi = X;
        uint64_t n = hi - lo;
        memset(b, 0xFF, (n + 7) / 8);
        for (uint64_t k = 1; k < np; k++) {           /* skip 2, handle the odd case below */
            uint64_t p = pr[k];
            uint64_t m0 = (lo / p + 1) * p; if (m0 < 2 * p) m0 = 2 * p;
            if (!(m0 & 1)) m0 += p;
            for (uint64_t m = m0; m <= hi; m += 2 * p) { uint64_t i = m - lo - 1; b[i >> 3] &= (uint8_t)~(1u << (i & 7)); }
        }
        for (uint64_t i = 0; i < n; i++) {
            uint64_t v = lo + i + 1;
            if (v < 2) continue;
            if (v == 2) { tot += logl(2.0L); npr++; continue; }
            if (!((v & 1))) continue;
            if ((b[i >> 3] >> (i & 7)) & 1) { tot += logl((long double)v); npr++; }
        }
    }
    /* add the higher prime powers: log p for p^k <= X, k >= 2 */
    long double pp = 0; uint64_t npp = 0;
    for (uint64_t k = 0; k < np; k++) {
        uint64_t p = pr[k], q = p * p;
        if (p * p > X) break;
        while (q <= X) { pp += logl((long double)p); npp++; if (q > X / p) break; q *= p; }
    }
    printf("psi(%llu) = %.21Lg\nprimes=%llu primepowers_k>=2=%llu\n", (unsigned long long)X, tot + pp,
           (unsigned long long)npr, (unsigned long long)npp);
    free(b); free(pr);
}

static void counts(uint64_t a, long ns, uint64_t w) {
    uint64_t nt = (uint64_t)ns * w;
    uint8_t *b = (uint8_t *)malloc((nt + 7) / 8);
    memset(b, 0xFF, (nt + 7) / 8);
    for (int k = 0; k < NP; k++) {
        uint64_t p = P[k];
        uint64_t m0 = (a / p + 1) * p;
        for (uint64_t m = m0; m <= a + nt; m += p) { uint64_t i = m - a - 1; b[i >> 3] &= (uint8_t)~(1u << (i & 7)); }
    }
    printf("slot\tcount\tsumlog\n");
    for (long s = 0; s < ns; s++) {
        long double sm = 0; uint64_t c = 0;
        for (uint64_t i = (uint64_t)s * w; i < (uint64_t)(s + 1) * w; i++)
            if ((b[i >> 3] >> (i & 7)) & 1) { sm += logl((long double)(a + i + 1)); c++; }
        printf("%ld\t%llu\t%.21Lg\n", s, (unsigned long long)c, sm);
    }
    free(b);
}

int main(int argc, char **argv) {
    mkprimes();
    if (argc < 2) { fprintf(stderr, "cmd?\n"); return 2; }
    if (!strcmp(argv[1], "moments")) {
        uint64_t cap = strtoull(argv[2], 0, 10);
        atoms_build(cap, 0);
        for (int i = 3; i < argc; i++) moments(cap, strtoull(argv[i], 0, 10));
        free(AV); return 0;
    }
    if (!strcmp(argv[1], "psi")) { psi_sieve(strtoull(argv[2], 0, 10)); return 0; }
    if (!strcmp(argv[1], "count")) { counts(strtoull(argv[2], 0, 10), atol(argv[3]), strtoull(argv[4], 0, 10)); return 0; }
    if (!strcmp(argv[1], "rough")) { atoms_build(strtoull(argv[2], 0, 10), 1);
        long double st = 0; for (uint64_t i = 0; i < NA; i++) st += AT[i];
        printf("atoms=%llu first=%llu last=%llu tagfirst=%llu taglast=%llu\n",
            (unsigned long long)NA, (unsigned long long)AV[0], (unsigned long long)AV[NA-1],
            (unsigned long long)AT[0], (unsigned long long)AT[NA-1]); return 0; }
    fprintf(stderr, "unknown cmd\n"); return 2;
}
