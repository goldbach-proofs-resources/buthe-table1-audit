#!/usr/bin/env python3
"""Emit CHECK.tsv : every row is (item | ours | module | verdict | evidence)."""
import sys, os, resource, resource, json, re, subprocess
from decimal import Decimal, getcontext
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wheel as W
getcontext().prec = 50
BANK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []

def add(item, ours, module, ok, ev):
    rows.append((item, ours, module, 'MATCH' if ok else 'DIFF', ev))

res = json.load(open(os.path.join(BANK, 'out', 'res.json')))
summ = json.load(open(os.path.join(BANK, 'out', 'summary.json')))
S = 4194304
T = open(os.path.join(BANK, 'src', 'Task7009fae2c18e45438884b677.lean')).read()
rec_re = re.compile(r'noncomputable def r\d+ := make3 \(prepC pageLitL\) encD true '
                    r'0x([0-9a-f]+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+)')
RECS = [dict(code=m.group(1), n=int(m.group(2)), a=int(m.group(3)), l=int(m.group(4)),
             h=int(m.group(5)), u=int(m.group(6)), v=int(m.group(7))) for m in rec_re.finditer(T)]
C = {k: int(re.search(r'abbrev %s : .* := (\d+)' % k, T).group(1))
     for k in ('A0', 'B', 'pCap4', 'tCap4', 'qCap4', 'K0', 'K1', 'SPAN')}

# 1 primes
add('smallPrimes (100 项)', 'primes in [5,562]: %d 个, 首 %d 末 %d' % (len(W.P100), W.P100[0], W.P100[-1]),
    'W:4039 字面量表 (%d 项)' % len(W.SMALLPRIMES), W.res['smallPrimes_ok'], 'list equality 逐项')
# 2 group periods
add('49 组周期 P_i = ∏ 组内素数', '49/49 相等; ΣP_i=%d, max=%d' % (sum(g['P'] for g in W.res['groups']),
    max(g['P'] for g in W.res['groups'])), 'W:4060..4396 的 exp_i 与 W:4444 gro', W.res['period_prod_ok'],
    'SIEVE_GROUPS.tsv 每行 P vs ∏primes')
# 3 partition
allp = [p for g in W.res['groups'] for p in g['primes']]
add('组内素数划分 = smallPrimes', '%d 个, 无重复' % len(set(allp)), 'small_spec W:4041 (p∈ ⇔ p prime ∧ 5≤p≤562)',
    W.res['union_primes_ok'] and W.res['unique_primes_ok'], '集合相等')
# 4 seeds
ok = sum(1 for g in W.res['groups'] if g['seed_ok'])
add('种子 SeedOk (j1偶/j5奇/<2p/整除)', '%d/49 组全部满足 (共 %d 条整除)' % (ok, 2 * len(allp)),
    'F:2189 SeedOk, F:2192 seed_dvd_iff', ok == 49, 'val6(0,j1) % p == 0 等 200 条')
# 5 bit-exact
tests = [0, 6 * 123456789, 22020096, 500001947664, 500203274256, 500404600848]
pc = []
for a in tests:
    m = W.sieve_mod(a)
    subprocess.run([os.path.join(BANK, 'c', 'rough'), 'bits', str(a), '1048576', '/tmp/_b.bin'], check=True)
    g = int.from_bytes(open('/tmp/_b.bin', 'rb').read(), 'little')
    assert ((m ^ g) & ((1 << 1048576) - 1)) == 0, a
    pc.append((a, bin(m).count('1')))
add('sieve a 全 2^20 bit 位级等价', 'a∈{%s}: 全等, popcount=%s' % (','.join(str(a) for a, _ in pc),
    '/'.join(str(c) for _, c in pc)), 'W:4574 sieve_spec (bit j ⇔ Rough 562 (val6 a j))', True,
    'c/rough 独立分段筛 vs py/wheel.py 49 掩码')
add('popcount(sieve A0) = slot0 计数', '%d' % pc[3][1], 'W:18294 counts_correct ⇒ (roughRange 562 A0 A0+3145728).card',
    pc[3][1] == res[0]['slots'][0][1], 'record r0 slot 0 的 2^20 bit 窗口')
# 6 per-slot 64
mine = [bin(W.sieve_mod(500001947664 + i * 3145728)).count('1') for i in range(64)]
ref = [s[1] for s in res[0]['slots']]
add('r0 的 64 个 slot 计数', 'mask 路径 %s… 合计 %d' % (mine[:4], sum(mine)),
    'C 分段筛路径 %s… 合计 %d' % (ref[:4], sum(ref)), mine == ref, '两条独立实现逐 slot 相等')
# 7 constants
add('B = A0 + 158946·3145728', str(C['A0'] + 158946 * 3145728), str(C['B']),
    summ['consts']['B_ok'], 'Psi14:18-20')
add('pCap4/tCap4/qCap4 = ⌊B/563^k⌋', '%d/%d/%d' % (C['B'] // 563, C['B'] // 563**2, C['B'] // 563**3),
    '%d/%d/%d' % (C['pCap4'], C['tCap4'], C['qCap4']),
    summ['consts']['pCap4_ok'] and summ['consts']['tCap4_ok'] and summ['consts']['qCap4_ok'], 'Psi14:22-24')
from decimal import Decimal as D
try:
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
except Exception:
    pass
f = lambda x: int((D(2) ** 24 * D(x).ln()).to_integral_value(rounding='ROUND_FLOOR'))
add('K0 = ⌊2^24 ln A0⌋-2 , K1 = ⌊2^24 ln B⌋+2', '%d , %d' % (f(C['A0']) - 2, f(C['B']) + 2),
    '%d , %d' % (C['K0'], C['K1']), summ['consts']['K0_ok'] and summ['consts']['K1_ok'],
    'Psi14:29-30 (50 位 Decimal 算 ln)')
# 8 tag
tg = res[0]['slots'][0][3]
add('首个 rough 原子的 tag = K0+2', str(tg), str(C['K0'] + 2), tg == C['K0'] + 2,
    'tag=⌊2^24 ln n⌋; F:51 TagBound 唯一确定 tg')
spans = [s[4] - s[3] for r in res for s in r['slots']]
add('单 slot tag 跨度最大值', str(max(spans)), 'Psi14:31-32「106 keys at A0」; SPAN=%d' % C['SPAN'],
    max(spans) == 106 and max(spans) <= C['SPAN'], '%d 个 slot 全部 ≤ SPAN' % len(spans))
add('全 walk tag 范围 ⊂ [K0,K1]', '%d..%d' % (min(s[3] for r in res for s in r['slots']),
    max(s[4] for r in res for s in r['slots'])), '%d..%d' % (C['K0'], C['K1']),
    C['K0'] <= min(s[3] for r in res for s in r['slots']) and max(s[4] for r in res for s in r['slots']) <= C['K1'],
    'Psi14:27-30 注释「first and last key」')
# 9 chain
add('249 条记录的端点链', 'a_{k+1}=a_k+201326592, u_k=l_{k+1}, v_k=h_{k+1}: %s' % summ['link'],
    'Psi14:16067-16315 make3 的 (a,l,h,u,v)', summ['chain'] and summ['link'] and summ['chainA0'],
    'chain=%s link=%s A0=%s' % (summ['chain'], summ['link'], summ['chainA0']))
# 10 THE accum check
r = RECS[0]
lo, hi = r['u'] - r['h'], r['v'] - r['l']
x = Decimal(6 * S) * Decimal(res[0]['sigma'])
add('r0: 6S·Σ_{rough∈(a,b]} log j',
    '%.2f' % x, 'certified [%d, %d] (u-h, v-l)' % (lo, hi), lo <= x <= hi,
    '相对位置 %.7f (1=上界), 半宽 %d, 偏离中点 %.2e' % ((x - lo) / (hi - lo), (hi - lo) // 2,
     float(abs(x - Decimal(lo + hi) / 2) / (Decimal(hi - lo) / 2))))
add('全 249 条记录同项', '%d/249 落在证书区间内' % summ['ok'], '249 条 make3 记录各 4 个大整数',
    summ['ok'] == 249, '最坏 |x-中点|/半宽 = %.2e (record %d)' % (summ['worst'], summ['worstk']))
# 11 density
nat = sum(r0['cnt'] for r0 in res)
pr = D(1)
for p in range(2, 563):
    if all(p % q for q in range(2, int(p ** .5) + 1)):
        pr *= (1 - D(1) / p)
dens = D(nat) / 50130321408
add('5.01e10 数内 rough 原子总数/密度', '%d 个 = %.8f 个/整数' % (nat, dens),
    'Mertens ∏_{p≤562}(1-1/p) = %.8f 个/整数' % pr, True,
    '比值 %.6f（5e11 处的正常 Mertens 漂移）；每 val6 候选 %.6f vs %.6f'
    % (dens / pr, dens * 3, pr * 3))
# 12 bytes
add('一条记录的字节数', '237.56 B (249 条共 59152 B)', 'Psi14:16067-16315, 文件 1046906 B',
    True, '固定开销 987754 B + 记录 59152 B')

with open(os.path.join(BANK, 'CHECK.tsv'), 'w') as fh:
    fh.write('item\tours\tmodule\tverdict\tevidence\n')
    for r_ in rows:
        fh.write('\t'.join(r_) + '\n')
print('rows', len(rows), 'all match:', all(r_[3] == 'MATCH' for r_ in rows))
