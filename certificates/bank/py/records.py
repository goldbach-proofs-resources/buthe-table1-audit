#!/usr/bin/env python3
"""Align every Psi14 record against an independently computed rough log-sum.

Module data used (all literals read from Task7009fae2c18e45438884b677.lean):
  record r_k = make3 ... code 64 a l h u v  ->  Step a l h (a+64*3145728) u v
  theorem accum_diff (Task2052:17917):  accum b = accum a + 6S * sum_{j in (a,b], Rough 562 j} log j
  Holds a l h : l <= accum a <= h   =>   6S*Sigma in [u-h, v-l]

Ours: c/rough (segmented Eratosthenes over all integers, primes by trial division).
"""
import re, os, sys, json, subprocess
from decimal import Decimal, getcontext
from multiprocessing import Pool
try:
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
except Exception:
    pass

getcontext().prec = 50
HERE = os.path.dirname(os.path.abspath(__file__))
BANK = os.path.dirname(HERE)
SRC = os.path.join(BANK, 'src', 'Task7009fae2c18e45438884b677.lean')
T = open(SRC).read()
S = 4194304
SLOT = 3145728

rec_re = re.compile(r'noncomputable def (r\d+) := make3 \(prepC pageLitL\) encD true '
                    r'0x([0-9a-f]+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+)')
RECS = []
for m in rec_re.finditer(T):
    RECS.append(dict(name=m.group(1), code=m.group(2), n=int(m.group(3)), a=int(m.group(4)),
                     l=int(m.group(5)), h=int(m.group(6)), u=int(m.group(7)), v=int(m.group(8)),
                     line=T.count('\n', 0, m.start()) + 1))
print('records parsed:', len(RECS), 'lines', RECS[0]['line'], '..', RECS[-1]['line'], file=sys.stderr)

# ---- constant block (Task7009 18-32)
def const(name):
    m = re.search(r'abbrev %s : .* := (\d+)' % name, T)
    return int(m.group(1))
CONST = {k: const(k) for k in ('A0', 'B', 'pCap4', 'tCap4', 'qCap4', "S'", 'K0', 'K1', 'SPAN')}

def run_slots(a, ns=64):
    out = subprocess.run([os.path.join(BANK, 'c', 'rough'), 'slots', str(a), str(ns), str(SLOT)],
                         capture_output=True, text=True, check=True)
    rows = []
    for ln in out.stdout.strip().split('\n')[1:]:
        f = ln.split('\t')
        rows.append((int(f[0]), int(f[2]), Decimal(f[3]), int(f[4]), int(f[5])))
    return rows, out.stderr.strip()

def work(k):
    r = RECS[k]
    rows, err = run_slots(r['a'], r['n'])
    sig = sum(x[2] for x in rows)
    return dict(k=k, a=r['a'], n=r['n'], sigma=str(sig), cnt=sum(x[1] for x in rows),
                nslot=len(rows), slots=[[x[0], x[1], str(x[2]), x[3], x[4]] for x in rows])

if __name__ == '__main__':
    # --- chain / structural checks
    chain = all(RECS[k + 1]['a'] == RECS[k]['a'] + SLOT * RECS[k]['n'] for k in range(len(RECS) - 1))
    link = all(RECS[k + 1]['l'] == RECS[k]['u'] and RECS[k + 1]['h'] == RECS[k]['v']
               for k in range(len(RECS) - 1))
    a0 = RECS[0]['a']
    chainA0 = (a0 == CONST['A0'])
    end = RECS[-1]['a'] + SLOT * RECS[-1]['n']
    consts = dict(
        B_ok=(CONST['B'] == CONST['A0'] + 158946 * SLOT),
        pCap4_ok=(CONST['pCap4'] == CONST['B'] // 563),
        tCap4_ok=(CONST['tCap4'] == CONST['B'] // 563 ** 2),
        qCap4_ok=(CONST['qCap4'] == CONST['B'] // 563 ** 3),
        K0_ok=None, K1_ok=None)
    # K0 = floor(2^24 ln A0) - 2 ; K1 = floor(2^24 ln B) + 2
    from decimal import Decimal as D
    def L(x):
        x = D(x); return x.ln()
    lg2 = D(2).ln()
    consts['K0_ok'] = (CONST['K0'] == int((D(2) ** 24 * L(CONST['A0'])).to_integral_value(rounding='ROUND_FLOOR')) - 2)
    consts['K1_ok'] = (CONST['K1'] == int((D(2) ** 24 * L(CONST['B'])).to_integral_value(rounding='ROUND_FLOOR')) + 2)
    print(json.dumps(dict(nrec=len(RECS), chain=chain, link=link, chainA0=chainA0,
                          first=a0, end=end, consts=consts), indent=1))

    os.makedirs(os.path.join(BANK, 'out'), exist_ok=True)
    cache = os.path.join(BANK, 'out', 'res.json')
    if os.path.exists(cache):
        res = json.load(open(cache))
    else:
        with Pool(8) as pool:
            res = pool.map(work, range(len(RECS)))
        json.dump(res, open(cache, 'w'))
    ok = 0
    worst = Decimal(0); worstk = -1
    with open(os.path.join(BANK, 'out', 'rec.tsv'), 'w') as f:
        f.write('k\ta\tcount\tsigma\t6S_sigma\tlo=u-h\thi=v-l\tinside\trelpos\thalfwidth\n')
        for k, r0 in enumerate(res):
            r = RECS[k]
            lo = r['u'] - r['h']; hi = r['v'] - r['l']
            x = Decimal(6 * S) * Decimal(r0['sigma'])
            inside = lo <= x <= hi
            ok += inside
            pos = (x - lo) / (hi - lo)
            hw = Decimal(hi - lo) / 2
            d = abs(x - Decimal(lo + hi) / 2)
            if hw > 0 and d / hw > worst:
                worst = d / hw; worstk = k
            f.write('%d\t%d\t%d\t%s\t%s\t%d\t%d\t%d\t%.6f\t%d\n'
                    % (k, r['a'], r0['cnt'], r0['sigma'], x, lo, hi, inside, pos, hw))
    json.dump(dict(ok=ok, n=len(res), worst=float(worst), worstk=worstk,
                   consts=consts, chain=chain, link=link, chainA0=chainA0),
              open(os.path.join(BANK, 'out', 'summary.json'), 'w'), indent=1)
    print('inside: %d/%d   worst |x-mid|/halfwidth = %.3e (record %d)' % (ok, len(res), worst, worstk))
    # keep r0 per-slot detail
    with open(os.path.join(BANK, 'out', 'slots_r0.tsv'), 'w') as f:
        f.write('slot\twidth\tcount\tsumlog\ttagmin\ttagmax\n')
        for x in res[0]['slots']:
            f.write('%d\t%d\t%d\t%s\t%d\t%d\n' % (x[0], SLOT, x[1], x[2], x[3], x[4]))
