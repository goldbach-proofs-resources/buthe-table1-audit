/* walk.c -- per-slot (count, first moment) of the 562-rough integers.
 * Slot = 3145728 consecutive integers, 32768 bins of 96; bin j = (a+96j, a+96(j+1)].
 * rough = no prime divisor <= 562   (Lean: Rough 562 n)
 * Prints: slot  a  cnt  mom   with cnt = sum_j c_j, mom = sum_j j*c_j.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define NPM 128
static int P[NPM], NP;
static uint64_t INV6[NPM];
static void mkprimes(void){
    for (int m=2;m<=562;m++){int ok=1;for(int k=0;k<NP;k++){if((long long)P[k]*P[k]>m)break;if(m%P[k]==0){ok=0;break;}}if(ok)P[NP++]=m;}
    for(int k=0;k<NP;k++){uint64_t p=P[k],v=1;for(uint64_t x=1;x<p;x++)if((6*x)%p==1){v=x;break;}INV6[k]=v;}
}
#define SLOT  3145728ULL
#define NBIN  32768
#define CV    1048576ULL      /* val6 candidates: j < 2^20 */
#define CBITS 131072          /* bytes */

static uint8_t *B;            /* candidate bits, 1 = still rough */
static inline void clr(uint64_t j){ B[j>>3] &= (uint8_t)~(1u<<(j&7)); }

static void slot_sieve(uint64_t a){
    memset(B,0xFF,CBITS);
    for (int k=0;k<NP;k++){
        uint64_t p=P[k];
        if (p<5) continue;   /* val6 is never divisible by 2 or 3 */
        uint64_t L=2*p;
        /* the j mod 2p with p | val6(a,j): j even -> a+3j+1, j odd -> a+3j+5 */
        for (uint64_t par=0; par<2; par++){
            /* solve a + 3j + 1 + par*4 == 0 (mod p), j parity = par */
            /* j = par + 2t  => a + 3par + 6t + 1 + 4par = 0 mod p */
            uint64_t c0 = (a + 4*par + 1) % p;
            uint64_t t = ((p - c0) % p) * INV6[k] % p;
            uint64_t j = par + 2*t;
            if (j>=L) j-=L;
            for (; j<CV; j+=L) clr(j);
        }
    }
}
int main(int argc,char**argv){
    mkprimes();
    B=(uint8_t*)malloc(CBITS);
    if(!B){fprintf(stderr,"oom\n");return 3;}
    if (argc<3){fprintf(stderr,"usage: walk <a0> <nslots>\n");return 2;}
    uint64_t a0=strtoull(argv[1],0,10);
    long ns=atol(argv[2]);
    printf("slot\ta\tcnt\tmom\n");
    for(long s=0;s<ns;s++){
        uint64_t a=a0+(uint64_t)s*SLOT;
        slot_sieve(a);
        uint64_t cnt=0,mom=0;
        const uint32_t *W=(const uint32_t*)B;
        for(uint64_t b=0;b<NBIN;b++){        /* 32 val6 candidates = 4 bytes per bin */
            uint64_t c=__builtin_popcount(W[b]);
            cnt+=c; mom+=b*c;
        }
        printf("%ld\t%llu\t%llu\t%llu\n",s,(unsigned long long)a,(unsigned long long)cnt,(unsigned long long)mom);
        fflush(stdout);
    }
    return 0;
}
