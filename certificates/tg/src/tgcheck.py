"""tg: definition properties + difference vs floor(2^24 ln n)."""
from decimal import Decimal, getcontext
import random, json
from tables import *
from tg import raw2, rawBounds, tg, pageStart, pageLen_exact, base72, lin72, quad71, phase
getcontext().prec=60
L2=Decimal(2).ln()
def lnD(n): return Decimal(n).ln()

def floor_Slog(n):
    """exact floor(2^24 ln n) from the two-sided integer bracket of raw2; None if ambiguous."""
    lo,hi=raw2(n)
    a=(Sf*lo)//D; b=(Sf*hi)//D
    return a if a==b else None

if __name__=='__main__':
    random.seed(7)
    # (1) the defining property  tg-1/32 <= S' log n < tg+1
    worst_lo=Decimal(1); worst_hi=Decimal(10)
    bad=0
    for _ in range(3000):
        n=random.randrange(385,2**31)
        t=tg(n); v=Sf*lnD(n)
        lo=v-(Decimal(t)-Decimal(1)/32); hi=Decimal(t)+1-v
        worst_lo=min(worst_lo,lo); worst_hi=min(worst_hi,hi)
        if lo<0 or hi<=0: bad+=1
    print('TagBound violations:',bad,'/3000')
    print('min (S\'log n - (tg-1/32)) =',worst_lo)
    print('min ((tg+1) - S\'log n)  =',worst_hi)
    # (2) how far below S' log n is tg  (delta), and its spread
    ds=[]
    for _ in range(3000):
        n=random.randrange(10**12,11*10**11)
        ds.append(Sf*lnD(n)-tg(n))
    print('delta in [1e12,1.1e12]: min=%.9f max=%.9f mean=%.9f  (1/32=%.9f)'%(
        min(ds),max(ds),sum(ds)/len(ds),1/32))
    # (3) exact difference vs floor(2^24 ln n)
    from collections import Counter
    cnt=Counter(); amb=0
    for _ in range(400):
        n=random.randrange(10**12,11*10**11)
        f=floor_Slog(n)
        if f is None: amb+=1; continue
        cnt[tg(n)-f]+=1
    print('tag-diff vs floor(2^24 ln n):',dict(cnt),' ambiguous:',amb)
