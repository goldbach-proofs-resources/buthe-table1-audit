"""Chain the walk from r0's (l,h) seed and compare every record's four endpoints with the module."""
import json, sys
from tables import *
from rec import addBounds

def load_slots(path):
    d={}
    for line in open(path):
        if line.startswith('slot'): continue
        s,a,c,m=line.split(); d[int(s)]=(int(a),int(c),int(m))
    return d

def main(slotfile, nrec, out):
    slots=load_slots(slotfile)
    recs=json.load(open('out/records.json'))[:nrec]
    l,h=recs[0]['l'],recs[0]['h']     # the only seed taken from the module
    rows=[]
    for k,r in enumerate(recs):
        L,H=l,h
        for i in range(64):
            a,c,m=slots[k*64+i]
            assert a==r['a']+3145728*i
            l,h=addBounds(a,l,h,c,m)
        ok = (L==r['l'] and H==r['h'] and l==r['u'] and h==r['v'])
        rows.append(dict(rec=r['name'],a=r['a'],our=(L,H,l,h),mod=(r['l'],r['h'],r['u'],r['v']),ok=ok))
    with open(out,'w') as f:
        f.write("record\ta\tour_l\tour_h\tour_u\tour_v\tmod_l\tmod_h\tmod_u\tmod_v\tall4_byte_equal\n")
        for x in rows:
            f.write("%s\t%d\t%s\t%s\t%s\t%s\t%d\t%d\t%s\t%s\t%s\n"%(
                x['rec'],x['a'],*x['our'],*x['mod'],'YES' if x['ok'] else 'NO'))
    n=sum(1 for x in rows if x['ok'])
    print(f"records: {len(rows)}   all four endpoints byte-equal: {n}")
    for i in range(4):
        m=sum(1 for x in rows if x['our'][i]==x['mod'][i])
        print(f"  endpoint #{i} ({'lhuv'[i]}): {m}/{len(rows)} equal")
    for x in rows:
        if not x['ok']:
            print("first mismatch", x['rec'], [x['our'][i]-x['mod'][i] for i in range(4)]); break
    return rows
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'out/slots_all.tsv', int(sys.argv[2]) if len(sys.argv)>2 else 249,
         sys.argv[3] if len(sys.argv)>3 else 'CHECK.tsv')
