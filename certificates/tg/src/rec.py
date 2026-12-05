"""Exact integer reproduction of the record endpoints l,h,u,v.

u,v = addBounds a l h (mass (fastBits a))          (slotEnd with m = true; Task7009:3020-3022)
mass = (sum_j c_j, sum_j j*c_j) over the 32768 bins of the slot  (Task2052:19146, 5011, 5071, 5107)
baseL a = 2^44 * (rawBounds a).1 / D ;  baseU a = ceil(2^44 * (rawBounds a).2 / D)
slopeL b s = s*2^46 / b ; slopeU a s = ceil(s*2^46 / a) ;  F = 2^24
"""
from tables import *
from tg import rawBounds, logIncLo, logIncHi

def baseL(a):
    return fracScale*gridScale*rawBounds(a)[0]//D
def baseU(a):
    return (fracScale*gridScale*rawBounds(a)[1]+D-1)//D
def slopeL(b,span): return (span<<46)//b
def slopeU(a,span): return ((span<<46)+a-1)//a
def ceilQuot(x,d): return (x+d-1)//d

def addBounds(a,l,h,cnt,mom):
    lo = l + (6*(cnt*(4*baseL(a)) + mom*slopeL(a+3145728,96)))//F
    hi = h + ceilQuot(6*(cnt*(4*baseU(a)) + (mom+cnt)*slopeU(a,96)), F)
    return lo,hi

if __name__=='__main__':
    import json,sys
    recs=json.load(open('out/records.json'))
    slots={}
    for line in open(sys.argv[1] if len(sys.argv)>1 else 'out/slots_r0.tsv'):
        if line.startswith('slot'): continue
        s,a,c,m=line.split(); slots[int(s)]=(int(a),int(c),int(m))
    r=recs[0]
    l,h=r['l'],r['h']
    for i in range(64):
        a,c,m=slots[i]
        assert a==r['a']+3145728*i
        l,h=addBounds(a,l,h,c,m)
    print('seed  l,h =',r['l'],r['h'])
    print('calc  u,v =',l,h)
    print('module u,v=',r['u'],r['v'])
    print('delta     =',l-r['u'],h-r['v'])
    print('EXACT     =', l==r['u'] and h==r['v'])
