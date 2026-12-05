"""Extract the 128-bit-table literals and constants, 1:1 from the Lean sources."""
import re
import os
_H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P14=os.path.join(_H,'../walk/_src/Task7009fae2c18e45438884b677.lean')
F94=os.path.join(_H,'../walk/_src/Taska94d632967570e9e5d4aeac8.lean')

def lit(path, name):
    txt=open(path).read()
    m=re.search(r'def %s : (?:ℕ|Nat) := 0x([0-9a-f]+)'%name, txt)
    if not m: raise SystemExit('missing '+name)
    return int(m.group(1),16)

tabLo2, tabHi2 = lit(P14,'tabLo2'), lit(P14,'tabHi2')
logLowTable, logHighTable = lit(F94,'logLowTable'), lit(F94,'logHighTable')
M128=(1<<128)-1
def ent(tab,k): return (tab>>(128*k))&M128

D=10**30
loTwo=693147180300000000000000000000
hiTwo=693147180800000000000000000000
lo2=693147180559940000000000000000
hi2=693147180559950000000000000000
S=1<<22; Sf=1<<24; gridScale=1<<20; fracScale=1<<24
F=1<<24; PAD=13204820309; WORD=3145728
A0=500001947664; B=1000002830352; K0=451942592; K1=463571659; SPAN=1023
NS=24576; NH=69206016

if __name__=='__main__':
    for nm,t in [('tabLo2',tabLo2),('tabHi2',tabHi2),('logLowTable',logLowTable),('logHighTable',logHighTable)]:
        print(nm, 'bits=', t.bit_length(), 'entries=', t.bit_length()/128)
    # cross-check: the E tables (logLowTable/logHighTable) must equal logBaseLo/logBaseHi
    def logIncLo(A,h):
        q=2*A+h
        return 2*D*h//q + 2*D*h**3//(3*q**3) + 2*D*h**5//(5*q**5)
    def logIncHi(A,h):
        q=2*A+h
        return logIncLo(A,h) + 2*D*h**7//(7*q**5*(4*A*(A+h))) + 4
    lo=[5*loTwo]
    for k in range(31): lo.append(lo[-1]+logIncLo(32+k,1))
    hi=[5*hiTwo]
    for k in range(31): hi.append(hi[-1]+logIncHi(32+k,1))
    ok_lo=all(ent(logLowTable,k)==lo[k] for k in range(32))
    ok_hi=all(ent(logHighTable,k)==hi[k] for k in range(32))
    print('logBaseLo recomputed == logLowTable:',ok_lo)
    print('logBaseHi recomputed == logHighTable:',ok_hi)
    # Psi14 tables on lo2/hi2
    lo2t=[5*lo2]
    for k in range(31): lo2t.append(lo2t[-1]+logIncLo(32+k,1))
    hi2t=[5*hi2]
    for k in range(31): hi2t.append(hi2t[-1]+logIncHi(32+k,1))
    print('tabLo2 == logBaseLo2:',all(ent(tabLo2,k)==lo2t[k] for k in range(32)))
    print('tabHi2 == logBaseHi2:',all(ent(tabHi2,k)==hi2t[k] for k in range(32)))
