"""Record table for a new interval, on the chain grid a_k = A0 + k*201326592."""
import json, sys
from tables import *
from rec import addBounds
from check_all import load_slots

def chain(slotfile, upto_slot):
    slots=load_slots(slotfile)
    recs=json.load(open('out/records.json'))
    l,h=recs[0]['l'],recs[0]['h']
    out=[]
    nrec=upto_slot//64
    for k in range(nrec):
        L,H=l,h; a0=A0+k*201326592
        for i in range(64):
            a,c,m=slots[k*64+i]; assert a==a0+3145728*i
            l,h=addBounds(a,l,h,c,m)
        out.append((k,a0,L,H,l,h))
    return out

if __name__=='__main__':
    lo,hi=10**12, 10**12+10**11
    rows=chain('out/slots_all.tsv', 190784)     # records 0..2980
    # verify the first 249 against the module
    mod=json.load(open('out/records.json'))
    assert all((r[2],r[3],r[4],r[5])==(m['l'],m['h'],m['u'],m['v']) for r,m in zip(rows[:249],mod)), 'chain broke'
    k0=min(r[0] for r in rows if r[1]+201326592>lo)
    sel=[r for r in rows if r[0]>=k0]
    with open('records_new.tsv','w') as f:
        f.write("# record table on the Psi14 chain grid a_k = %d + k*201326592 (64 slots per record, m = true)\n"%A0)
        f.write("# target interval [%d, %d] ; first grid point <= target: record %d at a=%d ; last covered end = %d\n"%(
            lo,hi,k0,rows[k0][1],rows[-1][1]+201326592))
        f.write("# u,v are EXACT (bit-identical arithmetic), from cnt,mom of the 562-rough sieve + the E log tables.\n")
        f.write("# every (l,h) is the previous record's (u,v); the seed is r0's (l,h) = (%d, %d)\n"%(
            rows[0][2],rows[0][3]))
        f.write("record\ta\tl\th\tu\tv\tcovers\n")
        for k,a,l,h,u,v in sel:
            f.write("%d\t%d\t%d\t%d\t%d\t%d\t[%d,%d)\n"%(k,a,l,h,u,v,a,a+201326592))
    print('rows written:',len(sel),' records',sel[0][0],'..',sel[-1][0])
    print('first a=',sel[0][1],' last end=',sel[-1][1]+201326592)
    print('covers [%d,%d] ?'%(lo,hi), sel[0][1]<=lo and sel[-1][1]+201326592>=hi)
