"""Distribution of tg(n) - floor(2^24 ln n)  over [1e12, 1e12+1e11]."""
import random
from collections import Counter
from decimal import Decimal, getcontext
from tables import *
from tg import tg, pageStart, base72, lin72, quad71, raw2
getcontext().prec=50

def fl(n):
    lo,hi=raw2(n); a=(Sf*lo)//D; b=(Sf*hi)//D
    return a if a==b else None

def stats(it, tag):
    c=Counter(); amb=0; dl=[]
    for n in it:
        f=fl(n)
        if f is None: amb+=1; continue
        c[tg(n)-f]+=1
        n0=pageStart(n); u=n-n0
        dl.append(Decimal(base72(n0)+lin72(n0)*u-quad71(n0)*u*u)/Decimal(2**48)/Decimal(Sf)-Decimal(n).ln())
    N=sum(c.values())
    return dict(tag=tag,N=N,amb=amb,counts=dict(c),
                frac_plus1=c[1]/N,
                lift_min=float(min(dl)),lift_max=float(max(dl)))

if __name__=='__main__':
    random.seed(2026)
    A=10**12
    r1=stats(range(A, A+(1<<18)), 'contiguous_2^18_from_1e12')
    r2=stats((random.randrange(A, A+10**11) for _ in range(20000)), 'random_20000_in_[1e12,1.1e12]')
    with open('TG_DIFF.tsv','w') as f:
        f.write("# tg(n) - floor(2^24 ln n) over [1e12, 1e12+1e11]\n")
        f.write("# A = %d ;  B = %d\n"%(A, A+10**11))
        f.write("# window\tN\tdiff_0\tdiff_+1\tfrac_+1\tambiguous\tlift_min(2^24*ln n - phase/2^48... in log units)\tlift_max\n")
        for r in (r1,r2):
            f.write("%s\t%d\t%d\t%d\t%.5f\t%d\t%.3e\t%.3e\n"%(
                r['tag'],r['N'],r['counts'].get(0,0),r['counts'].get(1,0),r['frac_plus1'],r['amb'],
                r['lift_min'],r['lift_max']))
        f.write("# frac_+1 ~ 1/32 = 0.03125 ; diff is always in {0,+1}\n#\n# sample rows: n\ttg(n)\tfloor(2^24 ln n)\tdiff\n")
        for n in [A, A+1, A+4095, A+98304, A+10**6, A+10**9, A+10**10, 11*10**11-1]+[random.randrange(A,A+10**11) for _ in range(16)]:
            g=tg(n); q=fl(n)
            f.write("%d\t%d\t%s\t%s\n"%(n,g,q if q is not None else 'amb',(g-q) if q is not None else 'amb'))
    print(open('TG_DIFF.tsv').read())
