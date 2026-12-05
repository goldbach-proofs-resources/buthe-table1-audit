#!/usr/bin/env python3
"""emit.py -- emit a psi(x)-interval certificate module of the Psi14 family.

The template is the accepted main module `Task7009fae2c18e45438884b677.lean`
(Psi14); every block that does not depend on the interval is copied verbatim
(see SKELETON.md).  Three modes:

  --selftest            regenerate the template interval from the template and
                        report what changed (must be: nothing except the
                        namespace / import / final composition).
  --prefix K            emit a module for [A0, A0 + K*201326592], a prefix of the
                        same chain: B (and hence pCap4/tCap4/qCap4/cells/plan
                        literals) is unchanged, so the bank literals, the plan
                        block and the literal equations are copied verbatim and
                        the records r0..r(K-1) are the template's.  This is not
                        curve fitting: the page digits at a key depend only on
                        the bank cells and the plan pieces *below* that key, so
                        a prefix of the window sees identical pages; the kernel
                        `recordCheck3` re-checks every one of the 64 slots.
  --plan-audit A0 B     derive (pCap4,tCap4,qCap4,K0,K1,CW,KS,NG,WN) from an
                        interval and compare with the template; prints the
                        formulas needed for a genuinely new chain.

No data is ever "fitted": values either come from the accepted module or are
derived by the documented formulas, and every emitted record is re-checked by
`decide +kernel` when the module is compiled.
"""
import argparse, re, sys, math, json, os

REC = 64 * 3145728  # numbers per record
A0SYM = 'A0'
TEMPLATE_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'walk', '_src',
                                'Task7009fae2c18e45438884b677.lean')

RE_REC = re.compile(
    r'^noncomputable def r(\d+) := make3 \(prepC pageLitL\) encD true '
    r'(0x[0-9a-f]+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) \(by decide\)$')


def read_template(path):
    src = open(path, encoding='utf-8').read().split('\n')
    if src and src[-1] == '':
        src.pop()
    # locate anchors (1-based line numbers in SKELETON.md)
    def find(pat, start=0):
        rx = re.compile(pat)
        for i in range(start, len(src)):
            if rx.search(src[i]):
                return i
        raise SystemExit('anchor not found: ' + pat)
    a = {}
    a['import'] = 3                      # 0-based index of the chain import
    a['ns'] = find(r'^namespace Psi14$')
    a['consts'] = find(r'^/-- start of this walk')
    a['tables'] = find(r'^/-! ### Tags -/')
    a['r0'] = find(r'^noncomputable def r0 := make3')
    a['wk0'] = find(r'^theorem wk0 :')
    a['walkA'] = find(r'^theorem walkA :')
    a['final'] = find(r'^theorem Conjectures\.Cuts\.')
    a['end_ns'] = find(r'^end Psi14$', a['walkA'])  # `end Psi14`
    return src, a


def records(src, a):
    out = []
    for line in src[a['r0']:a['wk0']]:
        if not line.strip():
            continue
        m = RE_REC.match(line)
        if not m:
            raise SystemExit('bad record line: ' + line[:80])
        g = m.groups()
        out.append(dict(i=int(g[0]), code=g[1], n=int(g[2]), a=int(g[3]),
                        l=int(g[4]), h=int(g[5]), u=int(g[6]), v=int(g[7]),
                        raw=line))
    return out


def rec_line(r):
    return ('noncomputable def r%d := make3 (prepC pageLitL) encD true %s %d '
            '%d %d %d %d %d (by decide)' % (r['i'], r['code'], r['n'], r['a'],
                                            r['l'], r['h'], r['u'], r['v']))


def compose(names):
    """balanced composition of `Step` proofs"""
    if len(names) == 1:
        return names[0]
    m = len(names) // 2
    return '(Step.comp %s %s)' % (compose(names[:m]), compose(names[m:]))


def mk_walk(recs, k, ns):
    """wk theorems (32 records each), walkA, endStateA, rangeA for the first k records"""
    rs = recs[:k]
    lines = []
    wk = []
    for g in range((k + 31) // 32):
        chunk = rs[32 * g:32 * g + 32]
        l, h = chunk[0]['l'], chunk[0]['h']
        u, v = chunk[-1]['u'], chunk[-1]['v']
        a0 = chunk[0]['a']
        b = chunk[-1]['a'] + chunk[-1]['n'] * 3145728
        name = 'wk%d' % g
        ptxt = ' '.join('r%d.down' % r['i'] for r in chunk)
        lines.append('theorem %s : Step %d %d %d %d %d %d :=\n  %s'
                     % (name, a0, l, h, b, u, v,
                        compose(['r%d.down' % r['i'] for r in chunk])))
        wk.append(name)
    A0 = rs[0]['a']
    l0, h0 = rs[0]['l'], rs[0]['h']
    bend = rs[-1]['a'] + rs[-1]['n'] * 3145728
    ue, ve = rs[-1]['u'], rs[-1]['v']
    if len(wk) == 1:
        walk = wk[0]
    else:
        lines.append('theorem walkA : Step %s %d %d %d %d %d :=\n  %s'
                     % (A0SYM, l0, h0, bend, ue, ve, compose(wk)))
        walk = 'walkA'
    lines.append('')
    lines.append('/-- PUBLIC: the end state of this part of the walk at %d (start state of the file that continues it). -/'
                 % bend)
    lines.append('theorem endStateA : Holds %d %d %d := (%s endState).1' % (bend, ue, ve, walk))
    lines.append('')
    lines.append('theorem rangeA : RangeBoth %s %d := (%s endState).2' % (A0SYM, bend, walk))
    return '\n'.join(lines), (A0, bend, l0, h0, ue, ve)


def selftest(args):
    src, a = read_template(args.template)
    recs = records(src, a)
    body = mk_walk(recs, len(recs), 'Psi14')[0]
    # what the template has between wk0 and the root theorem
    tpl = '\n'.join(src[a['wk0']:a['end_ns']])
    # normalise whitespace for the comparison
    norm = lambda s: [l.rstrip() for l in s.split('\n') if l.strip()]
    same = norm(body) == norm(tpl)
    print('template:', args.template)
    print('records:', len(recs), 'bytes/record: %.2f' % (
        sum(len(r['raw']) + 1 for r in recs) / len(recs)))
    print('wk block identical:', same)
    if not same:
        import difflib
        for d in list(difflib.unified_diff(norm(tpl), norm(body), 'template',
                                           'emitted', lineterm=''))[:20]:
            print(d)
    return 0 if same else 1


def emit(args):
    src, a = read_template(args.template)
    recs = records(src, a)
    if args.prefix <= 0 or args.prefix > len(recs):
        raise SystemExit('prefix must be 1..%d' % len(recs))
    # build the output by explicit concatenation (no in-place slice shifts)
    oldns = re.match(r'^namespace (\S+)$', src[a['ns']]).group(1)
    rename = lambda l: ('namespace ' + args.namespace if l == 'namespace ' + oldns
                        else ('end ' + args.namespace if l == 'end ' + oldns else l))
    reclines = [rec_line(r) for r in recs[:args.prefix]]
    walk, (A0, bend, l0, h0, ue, ve) = mk_walk(recs, args.prefix, args.namespace)
    walklines = walk.split('\n')
    tail = src[a['end_ns']:a['final']]          # `end <ns>` (+ blank)
    name = args.name or ('Task' + args.suffix)
    root = [
        'theorem Conjectures.Cuts.%s : (∀ (x1 : ℝ), (%d : ℝ) ≤ x1 → x1 ≤ (%d : ℝ) → '
        '|Chebyshev.psi x1 - x1| ≤ 0.94 * √x1) := by' % (name, A0, bend),
        '  intro x hlo hhi',
        '  exact %s.rangeA x hlo hhi' % args.namespace,
        '',
    ]
    out = [rename(l) for l in src[:a['r0']]]
    out[3] = 'import ' + args.import_mod
    out += reclines + walklines + [rename(l) for l in tail] + root
    open(args.out, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    meta = dict(range=[A0, bend], records=args.prefix, namespace=args.namespace,
                name=name, out=args.out)
    print(json.dumps(meta))
    print('lines %d bytes %d' % (len(out), len(('\n'.join(out) + '\n').encode())))
    return 0
    open(args.out, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    meta = dict(range=[A0, bend], records=args.prefix, namespace=args.namespace,
                name=name, out=args.out)
    print(json.dumps(meta))
    print('lines %d bytes %d' % (len(out), len(('\n'.join(out) + '\n').encode())))
    return 0


# ---------------------------------------------------------------- plan audit
def tg24(x):
    """floor(2^24 log x); the module's `tg` is within 1/32 of it"""
    return int(math.floor(2 ** 24 * math.log(x)))


def derived(A0, B):
    pCap4 = B // 563
    tCap4 = B // 563 ** 2
    qCap4 = B // 563 ** 3
    K0 = tg24(A0) - 2
    K1 = tg24(B) + 2
    CW = min(K0 // 17, (tg24(563) - 1) // 4)
    KS = 17 * CW
    GK = 261632
    NG = (K1 - KS + GK - 1) // GK
    WN = NG * GK + 16
    TA, TP, TM = 4 * CW, 7 * CW, 9 * CW
    TT, TQ = tg24(tCap4) + 2, tg24(qCap4) + 2
    return dict(A0=A0, B=B, pCap4=pCap4, tCap4=tCap4, qCap4=qCap4, K0=K0,
                K1=K1, CW=CW, KS=KS, NG=NG, WN=WN, TA=TA, TP=TP, TM=TM,
                HP1=5 * CW, HP2=6 * CW, TT=TT, TQ=TQ,
                HQ1=TA + -((-(TQ - TA)) // 3), HQ2=TA + 2 * -((-(TQ - TA)) // 3),
                UQ=KS + WN - 8 * CW)


def grab_module_consts(path):
    txt = open(path, encoding='utf-8').read()
    d = {}
    for m in re.finditer(r'^(?:abbrev|def|noncomputable def) ([A-Za-z0-9_]+) : ℕ := (\d+)$', txt, re.M):
        d.setdefault(m.group(1), int(m.group(2)))
    return d


def plan_audit(args):
    d = derived(args.a0, args.b)
    print(json.dumps(d, indent=1))
    here = os.path.dirname(os.path.abspath(args.template))
    for tpl in ['Task9517ac57ee2129528abaeb93.lean',
                'Task7009fae2c18e45438884b677.lean']:
        path = os.path.join(here, tpl)
        if not os.path.exists(path):
            print('--- missing', tpl); continue
        mod = grab_module_consts(path)
        txt = open(path, encoding='utf-8').read()
        A0, B = mod['A0'], mod['B']
        dd = derived(A0, B)
        print('---', tpl, 'A0=%d B=%d' % (A0, B))
        bad = 0
        for k, v in dd.items():
            if k in ('A0', 'B'):
                continue
            got = mod.get(k)
            if k == 'WN':
                m = re.search(r'^def WN : ℕ := Nat.add \(Nat.mul NG GK\) 16$', txt, re.M)
                ok = bool(m) and v == mod['NG'] * 261632 + 16
                got = 'Nat.add (Nat.mul NG GK) 16' if m else '?'
            elif k in ('TT', 'TQ'):
                m = re.search(r'^(?:noncomputable )?def %s : ℕ := (.*)$' % k, txt, re.M)
                ok = bool(m) and 'tg ' in m.group(1)
                got = '(tg: %s)' % (m.group(1) if m else '?')
            else:
                ok = (got == v)
            if not ok:
                bad += 1
            print('  %-6s derived=%-12d module=%-12s %s' % (k, v, got, 'OK' if ok else 'MISMATCH'))
        print('  mismatches:', bad)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--template', default=TEMPLATE_DEFAULT)
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--prefix', type=int, default=0)
    ap.add_argument('--out', default='')
    ap.add_argument('--import-mod', default='Conjectures.Cuts.W11bEngine')
    ap.add_argument('--namespace', default='Psi14p')
    ap.add_argument('--name', default='')
    ap.add_argument('--suffix', default='000000000000000000000000')
    ap.add_argument('--plan-audit', nargs=2, type=int, metavar=('A0', 'B'))
    ap.add_argument('--plan-check', action='store_true')
    args = ap.parse_args()
    if args.plan_audit:
        args.a0, args.b = args.plan_audit
        return plan_audit(args)
    if args.plan_check:
        return plan_check(args)
    if args.selftest:
        return selftest(args)
    if args.prefix:
        if not args.out:
            raise SystemExit('--out required')
        args.import_mod = args.import_mod
        return emit(args)
    ap.print_help()
    return 2




# ------------------------------------------------------- plan block derivation
def plan_pieces(A0, B, NM=None):
    """derive the whole plan block from (A0,B) (+ one design input NM for pl4)"""
    d = derived(A0, B)
    CW, KS, WN, TA = d['CW'], d['KS'], d['WN'], d['TA']
    TT = d['TT']
    ceilcw = lambda x: ((x + CW - 1) // CW) * CW      # cell boundary >= x
    floorcw = lambda x: (x // CW) * CW               # cell boundary <= x

    def piece(u, v, base):
        a = max(base, floorcw(KS + 1 - v))
        b = KS + WN - u
        return (u, v, a, b)

    pl2 = [piece(c * CW, (c + 1) * CW, TA) for c in range(4, 9)]
    pl3a = [piece(c * CW, (c + 1) * CW, 2 * TA) for c in range(4, 7)]
    pl3b = [piece(c * CW, (c + 1) * CW, 2 * TA) for c in range(7, 9)]
    pl3b.append(piece(9 * CW, TT, 2 * TA))
    UQ = KS + WN - 8 * CW
    if NM is None:
        NM = ((max((v - u) + (b - a) for (u, v, a, b) in pl2 + pl3a + pl3b)
               + 9999) // 10000) * 10000
    v0 = 4 * TA + NM - UQ
    pl4 = [(8 * CW, v0, 8 * CW, KS + WN - 8 * CW),
           (v0, UQ, 8 * CW, KS + WN - v0)]
    gridB = [4 * CW, 5 * CW, 6 * CW, 7 * CW, 8 * CW, 9 * CW, TT, 10 * CW,
             11 * CW, 12 * CW]
    gridQ = [8 * CW, 9 * CW, 10 * CW, 11 * CW, 12 * CW]
    gridQ2 = [8 * CW, v0, UQ]
    return dict(NM=NM, pl2=pl2, pl3a=pl3a, pl3b=pl3b, pl4=pl4,
                gridB=gridB, gridQ=gridQ, gridQ2=gridQ2)


def parse_plan_block(path):
    txt = open(path, encoding='utf-8').read()
    out = {}
    for name in ['NM']:
        out[name] = int(re.search(r'^def %s : \u2115 := (\d+)$' % name, txt, re.M).group(1))
    for name in ['pl2', 'pl3a', 'pl3b', 'pl4', 'gridB', 'gridQ', 'gridQ2']:
        m = re.search(r'^def %s : List [^\n]*:= \[(.*?)\]$' % name, txt, re.M)
        body = m.group(1)
        tup = re.findall(r'\((\d+), (\d+), (\d+), (\d+)\)', body)
        if tup:
            out[name] = [tuple(int(x) for x in t) for t in tup]
        else:
            out[name] = [int(x) for x in re.findall(r'\d+', body)]
    return out


def plan_check(args):
    here = os.path.dirname(os.path.abspath(args.template))
    for tpl in ['Task9517ac57ee2129528abaeb93.lean',
                'Task7009fae2c18e45438884b677.lean']:
        path = os.path.join(here, tpl)
        mod = grab_module_consts(path)
        tab = parse_plan_block(path)
        A0, B = mod['A0'], mod['B']
        d = derived(A0, B)
        der = plan_pieces(A0, B, tab['NM'])
        print('---', tpl)
        bad = 0
        for k in ['pl2', 'pl3a', 'pl3b', 'pl4', 'gridB', 'gridQ', 'gridQ2']:
            ok = der[k] == tab[k]
            bad += (not ok)
            if not ok:
                print('  %-6s MISMATCH\n    derived=%s\n    module =%s' % (k, der[k], tab[k]))
            else:
                print('  %-6s OK  (%d pieces)' % (k, len(tab[k])))
        print('  NM derived(for pl4 v0)=%d module=%d' % (der['NM'], tab['NM']))
        print('  mismatches:', bad)
    return 0


if __name__ == '__main__':
    sys.exit(main())
