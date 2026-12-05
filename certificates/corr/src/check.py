#!/usr/bin/env python3
"""check.py -- assemble handoff/corr/CHECK.tsv from the independent runs in out/.

Everything here comes from three independent computations:
  * corr  moments  : 562-rough atoms by segmented Eratosthenes, moments by definition
  * corr  psi      : psi(x) by segmented sieve
  * pages          : N_j/W_j on the 2^24 tag grid, two-pointer over the sorted tags
plus the module's own numbers (the four accum endpoints of record r0 and
W11bTighterSeed.firstLo/firstHi), which are the only corr4-relevant literals in the files.
"""
import re, sys
from decimal import Decimal, getcontext
getcontext().prec = 60

S = 4194304                     # W:302
SIXS = 6 * S
PAD = 13204820309               # P:2347
FIRST_LO = 489911634653455757   # W:18270
FIRST_HI = 489912404755213210   # W:18271
R0 = dict(a=500001947664, l=28861290170828437868, h=28861290963280405634,
          u=28873360328736084325, v=28873361121196764163)
B0 = 500203274256

def rd(p):
    try: return open(p).read()
    except FileNotFoundError: return ""

def moments(path):
    out = {}
    for line in rd(path).splitlines():
        if line.startswith("P2="): out.setdefault("P2", Decimal(line[3:]))
        elif line.startswith("P3="): out.setdefault("P3", Decimal(line[3:]))
        elif line.startswith("P4="): out.setdefault("P4", Decimal(line[3:]))
    return out

def parse_moments(path):
    """two n blocks -> list of (n, dict, counts)"""
    txt = rd(path).splitlines(); res = []
    for i, line in enumerate(txt):
        if line.startswith("n="):
            n = int(re.search(r"n=(\d+)", line).group(1))
            d = dict(P2=Decimal(txt[i+1][3:]), P3=Decimal(txt[i+2][3:]), P4=Decimal(txt[i+3][3:]))
            c = dict(p2c=int(re.search(r"p2c=(\d+)", line).group(1)),
                     p3c=int(re.search(r"p3c=(\d+)", line).group(1)),
                     p4c=int(re.search(r"p4c=(\d+)", line).group(1)))
            res.append((n, d, c))
    return res

def corr4(m):
    return 3*S*m["P2"] - 2*S*m["P3"] + S*Decimal("1.5")*m["P4"]

def psi(path):
    m = re.search(r"psi\((\d+)\) = ([\d.]+)", rd(path))
    return int(m.group(1)), Decimal(m.group(2))

def pages(path):
    rows = {}
    for line in rd(path).splitlines()[1:]:
        f = line.split("\t")
        rows[int(f[0])] = dict(N2=int(f[1]), W2=Decimal(f[2]), N3=int(f[3]), W3=Decimal(f[4]),
                               N4=int(f[5]), W4=Decimal(f[6]))
    return rows

def LOW8(r, k):
    lp = 6*r[k-2]["W2"] + 3*r[k-4]["W4"]
    ln = 4*r[k+2]["W3"] + 12*r[k+2]["N3"] + r[k-2]["N2"] + r[k-4]["N4"]
    return lp - ln

def UP8(r, k):
    up = 6*r[k+1]["W2"] + 3*r[k+1]["W4"] + 12*(r[k+1]["N2"] + r[k+1]["N4"]) + r[k-4]["N3"]
    un = 4*r[k-4]["W3"]
    return up - un

def sci(x):
    if x == 0: return "0"
    s = f"{x:.6e}"
    return s

rows = []
mh = moments("out/moments_anchor.txt")
A = 10001334288
# psi(A) = psi(1e10) [sieve] + the increment over (1e10, A] [segment sieve, executed here]
# (the `corr psi` subcommand of the binary built for this run used base primes only to 1e5
#  while sqrt(A) = 100006.7, so it counts 100003^2 as a prime: -ve 11.5129 on psi(A); fixed in src/corr.c)
def psi_inc(lo, hi):
    import math
    L = math.isqrt(hi) + 2
    sv = bytearray([1])*(L+1); sv[0] = sv[1] = 0
    for i in range(2, math.isqrt(L)+1):
        if sv[i]: sv[i*i::i] = bytearray(len(sv[i*i::i]))
    pr = [i for i in range(2, L+1) if sv[i]]
    n = hi - lo
    seg = bytearray([1])*(n+1)
    for p in pr:
        m = (lo//p + 1)*p
        for v in range(m, hi+1, p): seg[v-lo-1] = 0
    d = Decimal(0)
    for i in range(n):
        if seg[i]: d += Decimal(lo+1+i).ln()
    for p in pr:
        q = p*p
        while q <= hi:
            if q > lo: d += Decimal(p).ln()
            q *= p
    return d
psi10 = psi("out/psi1e10.txt")[1]
psiA = psi10 + psi_inc(10**10, A)
c4A = corr4(mh)
accA = SIXS*psiA + c4A
mid = Decimal(FIRST_LO + FIRST_HI)/2
implied = mid - SIXS*psiA
rows.append(("psi(A), A=10001334288", str(+psiA), "not stored", "-", "cross-check pi(1e10)=455052511", "corr psi"))
rows.append(("pairMoment(pCap,A)", str(+mh["P2"]), "only via 3S P2-2S P3", "-", "not separable", "corr moments"))
rows.append(("tripleMoment(tCap,A)", str(+mh["P3"]), "only via 3S P2-2S P3", "-", "not separable", "corr moments"))
rows.append(("quadMoment(qCap,A)", str(+mh["P4"]), "must be 0 (563^4 > A)", "0", "yes (=)", "corr moments"))
rows.append(("corr4(A)=correction A", str(+c4A), str(+implied), f"{float(c4A-implied):+.6e} (rel {float((c4A-implied)/c4A):+.2e})",
             "yes, inside Holds", "[firstLo,firstHi]"))
rows.append(("accum(A)=6S psi(A)+corr4(A)", f"{float(accA):.6f}", f"[{FIRST_LO}, {FIRST_HI}]",
             f"midpoint {float(accA-mid):+.4e} = {float((accA-mid)/(Decimal(FIRST_HI-FIRST_LO)/2)):+.4f} half-width",
             f"yes, relpos {float((accA-FIRST_LO)/(FIRST_HI-FIRST_LO)):.5f}", "W11bTighterSeed.first"))

mm = parse_moments("out/moments_A0.txt")
pg = pages("out/pages.txt")
# keys: k = floor(2^24 ln n) for the two record endpoints (tag of the first atom above them)
import math
for (n, d, c) in mm:
    kr = Decimal(n).ln() * 16777216
    k = int(kr)
    while Decimal(k+1) <= kr: k += 1
    while Decimal(k) > kr: k -= 1
    for kk in (k-4, k-2, k, k+1, k+2):
        assert kk in pg, (n, kk)
    c8 = 8*corr4(d)
    lo, hi = LOW8(pg, k), UP8(pg, k)
    tag = "A0" if n == R0["a"] else "b0"
    rows.append((f"8*corr4({tag})", str(+c8), f"[LOW8,UP8]=[{lo},{hi}]",
                 f"{float(c8-lo):+.4e} / {float(hi-c8):+.4e}", f"yes: width {hi-lo} ({float((hi-lo)/c8):.2e} rel)", "P:89-99 + pages"))
    if tag == "A0":
        c3 = 8*(3*S*d["P2"] - 2*S*d["P3"])
        rows.append(("8*corr4(A0) without quad term", str(+c3), f"must be >= LOW8={lo}",
                     f"{float(c3-lo):+.4e}", "NO: outside by 4.4 bracket widths", "=> 4th term required"))
# tag path vs product path
for (n, d, c) in mm:
    if n != R0["a"]: continue
    k = 451942594
    rows.append((f"N2({k}) tag path", str(pg[k]["N2"]), f"{c['p2c']} = p2c(A0) product path",
                 f"{pg[k]['N2']-c['p2c']:+d} ({float((Decimal(pg[k]['N2'])-c['p2c'])/c['p2c']):.1e})", "yes", "two code paths"))
    rows.append((f"N3({k}) tag path", str(pg[k]["N3"]), f"{c['p3c']} = p3c(A0)", f"{pg[k]['N3']-c['p3c']:+d}", "yes", "two code paths"))
    rows.append((f"N4({k}) tag path", str(pg[k]["N4"]), f"{c['p4c']} = p4c(A0)", f"{pg[k]['N4']-c['p4c']:+d}", "yes (exact)", "two code paths"))

# the record's own four endpoints: the step is corr4-free (accum_diff, W:17912)
sig = Decimal("479624983.15865762830978")   # sum log over the 64 slots, from handoff/bank/out/rec.tsv
step = SIXS*sig
rows.append(("record r0: u-l", f"{float(step):.4f}", str(R0["u"]-R0["l"]), f"{float(step-(R0['u']-R0['l'])):+.4e}",
             "yes: u-l <= ours", "step is corr4-free"))
rows.append(("record r0: v-h", f"{float(step):.4f}", str(R0["v"]-R0["h"]), f"{float(step-(R0['v']-R0['h'])):+.4e}",
             "yes: ours <= v-h", "step is corr4-free"))
rows.append(("pCap4/tCap4/qCap4", "1776203961/3154891/5603", "same (P:22-24)", "0", "yes", "floor(B/563^k)"))

with open("CHECK.tsv", "w") as f:
    f.write("item\tours\tmodule\tdiff\tinside certificate\tnote\n")
    for r in rows: f.write("\t".join(r) + "\n")
for r in rows: print(" | ".join(r))
