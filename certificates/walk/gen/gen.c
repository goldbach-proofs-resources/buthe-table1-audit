/* gen.c — per-block prime data for a psibound walk block, at x ~ 1e12.
 * Usage: ./gen A L K   (A even, L = half block length, K blocks)
 * Block k = (A + 2kL, A + 2(k+1)L].  Output per block:
 *   k  a  b  c(primes)  ppSum(sum of log p over prime powers p^j, j>=2)  thetaSum
 * Sieve base primes up to sqrt(A+2KL)+2.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static long long A0, L, K; static long long top;
static int *bp; static int nbp;
static void sieve_base(long long n){
  char *c=calloc(n+1,1); bp=malloc(sizeof(int)*(n+1)); nbp=0;
  for(long long i=2;i<=n;i++){ if(!c[i]){ bp[nbp++]=(int)i; if(i*i<=n) for(long long j=i*i;j<=n;j+=i) c[j]=1; } }
  free(c);
}
int main(int argc,char**argv){
  A0=atoll(argv[1]); L=atoll(argv[2]); K=atoll(argv[3]);
  long long a=A0, b=A0+2*L*K; top=b;
  long long R=(long long)sqrtl((long double)top)+2; sieve_base(R);
  fprintf(stderr,"[gen] A=%lld L=%lld K=%lld top=%lld baseprimes=%d\n",A0,L,K,top,nbp);
  unsigned char *m=malloc(L);
  for(long long k=0;k<K;k++){
    a=A0+2*L*k; long long bl=a+2*L;
    memset(m,1,L);
    for(int t=1;t<nbp;t++){
      long long p=bp[t]; if(p*p>bl-1) break;
      long long s;
      if(p*p>=a+1) s=p*p; else { s=((a+1)+p-1)/p*p; }
      if((s&1)==0) s+=p;
      if(s>bl-1) continue;
      long long i=(s-(a+1))/2; if(i<0) i+=p;
      for(; i<L; i+=p) m[i]=0;
    }
    long long c=0; long double th=0, pp=0;
    for(long long i=0;i<L;i++) if(m[i]){ long long n=a+2*i+1; c++; th+=logl((long double)n); }
    /* prime powers */
    for(int t=0;t<nbp;t++){
      long long p=bp[t]; if(p>1000000+1000 && (long long)p*p>bl) break;
      long double lp=logl((long double)p);
      long long q=p*p;
      while(q<=bl){ if(q>a) pp+=lp; if(q>bl/(long long)p) break; q*=p; }
    }
    printf("%lld %lld %lld %lld %.17Lg %.17Lg\n",k,a,bl,c,pp,th);
    fflush(stdout);
  }
  return 0;
}
