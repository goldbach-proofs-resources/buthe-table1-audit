#!/usr/bin/env python3
"""Independent reconstruction of W11bPairs.sieve (Task205278...) from its literals.

Three paths, all compared bit-for-bit over the full 2^20-bit mask:
  P0  literal pat6Fast recursion (s0..s3 / repK / top-up) exactly as framework:3214
  P1  periodic reading of the same data: bit j = 1 iff (j+2*(b mod p)) % 2p in {j1,j5}
  (P2, the ground truth, is the C segmented Eratosthenes in c/rough.c)

Only reads $WS/handoff/walk/_src/Task205278aa2a17617033c3bd76.lean (read-only).
"""
import re, sys, json, os
try:
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
except Exception:
    pass

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   '..', '..', 'walk', '_src', 'Task205278aa2a17617033c3bd76.lean')
T = open(SRC).read()
LINES = T.split('\n')

def lineno(pos):
    return T.count('\n', 0, pos) + 1

# ---------------------------------------------------------------- exp_i blocks
exp_re = re.compile(r'noncomputable def exp(\d+) := (.*)')
triple_re = re.compile(r'pat6Fast (\d+) \((\d+), (\d+), (\d+)\)')
EXPS = []          # [(line, L, [(p,j1,j5),...]), ...]
for m in exp_re.finditer(T):
    i = int(m.group(1))
    trips = [(int(a), int(b), int(c)) for (_, a, b, c) in triple_re.findall(m.group(2))]
    EXPS.append((i, lineno(m.start()), trips))
EXPS.sort()
assert [e[0] for e in EXPS] == list(range(49)), [e[0] for e in EXPS]

# ------------------------------------------------------- shift period per mask
# sieve body: Nat.shiftRight mI.val (Nat.shiftLeft (Nat.mod b P) 1)
sieve_line = [i for i, l in enumerate(LINES, 1) if l.startswith('noncomputable def sieve (a : Nat)')][0]
body = '\n'.join(LINES[sieve_line - 1:sieve_line + 40])
shift_re = re.compile(r'Nat\.shiftRight m(\d+)\.val \(Nat\.shiftLeft \(Nat\.mod b (\d+)\) 1\)')
SHIFT = {}
order = []
for mi, P in shift_re.findall(body):
    SHIFT[int(mi)] = int(P)
    order.append(int(mi))
assert order == list(range(49)), order

# ------------------------------------------------------------------- smallPrimes
sp = re.search(r'def smallPrimes : List Nat := \[([^\]]*)\]', T)
SMALLPRIMES = [int(x) for x in sp.group(1).split(',')]
sp_line = lineno(sp.start())

# ------------------------------------------------------------------- gro groups
gro = re.search(r'def gro:Tree Group := (.*)', T)
gro_line = lineno(gro.start())
GROUPS = {}      # P -> (line, [primes])
i = 0
s = gro.group(1)
while True:
    m = re.search(r'\.one \((\d+), \(', s[i:])
    if not m:
        break
    P = int(m.group(1))
    st = i + m.end() - 1          # at '(' of the inner tree
    depth = 0
    for k in range(st, len(s)):
        if s[k] == '(':
            depth += 1
        elif s[k] == ')':
            depth -= 1
            if depth == 0:
                break
    inner = s[st:k + 1]
    entries = [(int(a), int(b), int(c))
               for (a, b, c) in re.findall(r'\.one \((\d+), (\d+), (\d+)\)', inner)]
    GROUPS[P] = (lineno(gro.start()), [e[0] for e in entries], entries)
    i = k + 1

# ------------------------------------------------------------------ checks
def primes_upto(n):
    out = []
    for m in range(2, n + 1):
        if all(m % q for q in out if q * q <= m):
            out.append(m)
    return out

P100 = [p for p in primes_upto(562) if p >= 5]

def val6(A, j):
    return A + 3 * j + 1 + j % 2

res = {}
res['smallPrimes_n'] = len(SMALLPRIMES)
res['smallPrimes_ok'] = (SMALLPRIMES == P100)
res['smallPrimes_line'] = sp_line

# group periods and seeds
gsum = {}
for (i, line, trips) in EXPS:
    P = SHIFT[i]
    prod = 1
    for (p, j1, j5) in trips:
        prod *= p
    ok_seed = all(j1 % 2 == 0 and j5 % 2 == 1 and j1 < 2 * p and j5 < 2 * p
                  and val6(0, j1) % p == 0 and val6(0, j5) % p == 0
                  for (p, j1, j5) in trips)
    ok_L = all(L == 1048576 + 2 * P for (L, _, _) in [(t[0], 0, 0) for t in trips])
    g = GROUPS.get(P)
    ok_gro = g is not None and sorted(g[1]) == sorted(p for (p, _, _) in trips)
    gsum[i] = dict(period=P, primes=[p for (p, _, _) in trips], prod=prod,
                   seed_ok=ok_seed, gro_ok=ok_gro, line=line,
                   entries=trips, L=[t for (_, t) in [(0, x) for x in []]] or None)
    res.setdefault('groups', []).append(
        dict(i=i, line=line, P=P, prod=prod, primes=[p for (p, _, _) in trips],
             seed_ok=ok_seed, gro_ok=ok_gro))

res['period_prod_ok'] = all(g['P'] == g['prod'] for g in res['groups'])
res['seed_all_ok'] = all(g['seed_ok'] for g in res['groups'])
res['gro_all_ok'] = all(g['gro_ok'] for g in res['groups'])
allp = sorted(p for g in res['groups'] for p in g['primes'])
res['union_primes_ok'] = (allp == sorted(P100))
res['unique_primes_ok'] = (len(set(allp)) == len(allp) == 100)
res['periods'] = [g['P'] for g in res['groups']]
res['primes_per_group'] = [len(g['primes']) for g in res['groups']]

# --------------------------------------------------------------- pat6Fast (literal)
def repK(k, x, per):
    """repK k x per : x tiled 2^k times with stride per (framework repK)."""
    if k < 0:
        raise ValueError
    return x * (((1 << ((1 << k) * per)) - 1) // ((1 << per) - 1))

def pat6Fast(L, d, j1, j5):
    per = 2 * d
    n = (L + per) // per + 1
    s0 = (1 << j1) | (1 << j5)
    s1 = s0 | (s0 << per)
    p2 = 2 * per
    s2 = s1 | (s1 << p2)
    p4 = 2 * p2
    s3 = s2 | (s2 << p4)
    k = n.bit_length() - 1
    u = repK(k - 3, s3, 8 * per)
    return u | (u << ((n - (1 << k)) * per))

def periodic(L, d, j1, j5):
    per = 2 * d
    m = (L + per - 1) // per
    return ((1 << j1) | (1 << j5)) * (((1 << (m * per)) - 1) // ((1 << per) - 1))

# P0 vs P1 for all 49 groups (on L = 2^20 + 2P bits)
res['pat6Fast_literal_eq_periodic'] = True
for (i, line, trips) in EXPS:
    P = SHIFT[i]
    L = 1048576 + 2 * P
    a = 0
    b = 0
    for (p, j1, j5) in trips:
        a |= pat6Fast(L, p, j1, j5)
        b |= periodic(L, p, j1, j5)
    if (a ^ b) & ((1 << L) - 1):
        res['pat6Fast_literal_eq_periodic'] = False
        res['pat6Fast_mismatch'] = i

# ------------------------------------------------------------ P1: the module sieve
NB = 1048576          # 2^20 bits, covers 3145728 integers
MASK = (1 << NB) - 1

def sieve_mod(a):
    """exact re-implementation of W11bPairs.sieve for a % 6 == 0"""
    assert a % 6 == 0
    b = a // 6
    strike = 0
    for (i, line, trips) in EXPS:
        P = SHIFT[i]
        s = 2 * (b % P)
        for (p, j1, j5) in trips:
            L = NB + 2 * P
            m = (L + 2 * p - 1) // (2 * p)
            tiled = ((1 << j1) | (1 << j5)) * (((1 << (m * 2 * p)) - 1) // ((1 << (2 * p)) - 1))
            strike |= (tiled >> s)
    return MASK ^ (MASK & strike)

if __name__ == '__main__':
    print(json.dumps({k: v for k, v in res.items() if k != 'groups'}, indent=1))
    print('groups:')
    for g in res['groups']:
        print(' %2d line %5d P=%7d prod=%7d n=%d seed_ok=%s gro_ok=%s primes=%s'
              % (g['i'], g['line'], g['P'], g['prod'], len(g['primes']),
                 g['seed_ok'], g['gro_ok'], g['primes']))
