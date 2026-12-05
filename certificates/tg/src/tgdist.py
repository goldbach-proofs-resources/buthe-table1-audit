import random
from decimal import Decimal, getcontext
from tables import *
from tg import tg, pageStart, base72, lin72, quad71, raw2
getcontext().prec=50
def fl(n):
    lo,hi=raw2(n); a=(Sf*lo)//D; b=(Sf*hi)//D
    return a if a==b else None
random.seed(11)
from collections import Counter
c=Counter(); amb=0; worst=0
for _ in range(20000):
    n=random.randrange(10**12,11*10**11)
    f=fl(n)
    if f is None: amb+=1; continue
    d=tg(n)-f; c[d]+=1
    # distance of phase/2^72 (lifted) from ln n, in tag units
    n0=pageStart(n); u=n-n0
    lifted=Decimal(base72(n0)+lin72(n0)*u-quad71(n0)*u*u)/Decimal(2**48)/Decimal(Sf)
    v=Decimal(n).ln()
    worst=max(worst, abs(lifted-v))
print('tag difference tg - floor(2^24 ln n):', dict(c), 'ambiguous:',amb, 'n=',sum(c.values()))
print('  fraction +1 = %.5f   (1/32 = 0.03125)'%(c[1]/sum(c.values())))
print('max |phase/2^72 - ln n| in log units = %.3e  (relative %.2e)'%(worst,worst/Decimal(27.6)))
