from tables import *
from tg import raw2, rawBounds, base72, lin72, quad71, phase, pageStart, tg
from decimal import Decimal, getcontext
getcontext().prec=50
ns=[500001947664, 999999995905, 10**12, 1100000000000, 2**31-1]
print("n            rawBounds_hi-lo   rel      raw2_hi-lo   rel      baseL(bits) base72(bits) tg(bits)")
for n in ns:
    a,b=rawBounds(n); c,d=raw2(n)
    print(f"{n:<13d} {b-a:>16d} {(b-a)/(Decimal(10)**30*Decimal(n).ln()):.2e}  {d-c:>14d} {(d-c)/(Decimal(10)**30*Decimal(n).ln()):.2e}   "
          f"{(fracScale*gridScale*a//D).bit_length():>9d} {base72(n).bit_length():>10d} {tg(n).bit_length():>7d}")
print()
print("delta = 2^24 ln n - tg n  (tag units):")
for n in ns:
    v=Decimal(2**24)*Decimal(n).ln(); print(f"  n={n:<13d} delta={float(v-tg(n)):.6f}  tg-floor(2^24 ln n)={tg(n)-int(v)}")
print()
n0=pageStart(10**12); print("page: n0=",n0,"pageLen=",98304,"u range 0..98303")
print("base72 bits",base72(n0).bit_length(),"lin72",lin72(n0),"quad71",quad71(n0))
print("phase max bits",phase(n0,98303).bit_length())
print("c0(n0) =",hex(base72(n0)&((1<<48)-1)),"= 2^48 * frac")
print("min d(tg)/dn within a page:", (lin72(n0)-2*quad71(n0)*98303)/2**48)
print("tag span of one page:", (phase(n0,98303)-phase(n0,0))>>48)
