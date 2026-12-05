"""Exact integer port of Psi14's tg (Task7009fae2...:218-261).  Pure Python integers."""
from tables import *

M128=(1<<128)-1
def ent(tab,k): return (tab>>(128*k))&M128

def logIncLo(A,h):
    q=2*A+h
    return 2*D*h//q + 2*D*h**3//(3*q**3) + 2*D*h**5//(5*q**5)
def logIncHi(A,h):
    q=2*A+h
    return logIncLo(A,h) + 2*D*h**7//(7*q**5*(4*A*(A+h))) + 4

def raw2(n):
    b=n.bit_length()-1-5            # Nat.log2 n - 5
    d=1<<b; m=n//d; t=n%d
    lo = b*lo2 + ent(tabLo2,m-32) + logIncLo(m*d,t)
    hi = b*hi2 + ent(tabHi2,m-32) + logIncHi(m*d,t)
    return lo,hi

def rawBounds(n):                    # PsiWalkFive.rawBounds (E's 9-digit tables)
    b=n.bit_length()-1-5
    d=1<<b; m=n//d; t=n%d
    lo = b*loTwo + ent(logLowTable,m-32) + logIncLo(m*d,t)
    hi = b*hiTwo + ent(logHighTable,m-32) + logIncHi(m*d,t)
    return lo,hi

def base72(n): return (2**72*raw2(n)[0])//D + 2**43
def lin72(n):  return (2**72)//n
def quad71(n): return (2**71 + (n*n-1))//(n*n)
def phase(n0,u): return base72(n0) + lin72(n0)*u - quad71(n0)*u*u

def pageLen(n):
    if n<=NS: return 1
    if n<=NH: return 24<<((n-1)//NS).bit_length()-1 if (n-1)//NS>0 else 24
    return 98304
def pageLen_exact(n):
    if n<=NS: return 1
    if n<=NH:
        q=(n-1)//NS
        return 24<<(q.bit_length()-1)
    return 98304
def pageStart(n):
    L=pageLen_exact(n); return 1+L*((n-1)//L)
def tg(n):
    n0=pageStart(n); return phase(n0,n-n0)>>48
def c0(n0): return base72(n0)&((1<<48)-1)

if __name__=='__main__':
    import sys
    # 1. spot check the docstring formula  tg n = (base72 + lin72*u - quad71*u^2)/2^48
    for n in [385,1000,24576,24577,69206016,69206017,10**12,10**12+12345]:
        n0=pageStart(n); u=n-n0
        a=(base72(n0)+lin72(n0)*u-quad71(n0)*u*u)//(1<<48)
        assert a==tg(n),(n,a,tg(n))
    print('spot ok; pageStart(1e12)=',pageStart(10**12),'u=',10**12-pageStart(10**12))
    print('tg(1e12)=',tg(10**12),' floor(2^24 ln 1e12)=',int((10**12).bit_length()))
    from decimal import Decimal,getcontext
    getcontext().prec=60
    import math
    print('2^24*ln(1e12) =', Decimal(2**24)*Decimal(math.log(10**12)))
    print('tg(1e12)      =', tg(10**12))
    print('offset        =', Decimal(2**24)*Decimal(math.log(10**12))-tg(10**12))
