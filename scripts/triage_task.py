#!/usr/bin/env python3
"""5 分钟判一条 goldbach 任务值不值得动手。

用法:  python3 triage_task.py <task-id-或-sha>
规则来自本会话实测（见 PROGRESS.md §83-§84 与 pub/.../reports/DOSSIER.md）。
"""
import sys, json, re, urllib.request

def fetch(tid):
    if not tid.startswith('L-'): tid='L-goldbach-cut-'+tid
    with urllib.request.urlopen(f'https://www.goldbach.tech/api/task?lemma={tid}', timeout=30) as r:
        return json.loads(r.read())

def verdict(st):
    n=re.sub(r'\s+',' ',st)
    if 'Chebyshev.psi' in n and '0.94' in n and not re.search(r'(0\.[0-8]\d*)\s*\*\s*√', n):
        return 'CLOSABLE', 'psi 0.94 族 —— 用 Lib.Numerics.psi_error_bound_094（若有区间上界 ≤1e19）'
    if 'Chebyshev.theta' in n and re.search(r'0\s*≤\s*x\d+\s*-\s*Chebyshev\.theta', n):
        return 'CLOSABLE', 'θ ≤ x 型 —— 由 Lib.Numerics.psi_error_bound_094 推导（见 Task4852f918 文件）'
    if 'Chebyshev.theta' in n and '1.95' in n and '5e-2' in n:
        return 'CLOSABLE', 'Büthe Thm 2 的 θ 合取项 —— Lib.Numerics.theta_bounds_buthe'
    if 'Chebyshev.theta' in n and re.search(r'x\d+\s*-\s*Chebyshev\.theta|Chebyshev\.theta\s+x\d+\s*-', n):
        return 'CLOSABLE', 'θ 的界（如 0 ≤ x−θ 或 x−θ ≤ 2√x）—— 由 Lib.Numerics.psi_error_bound_094 推导'
    if 'vonMangoldt' in n and '840' in n:
        return 'CLOSABLE', 'AP-ψ 1/840 族 —— Lib.Numerics.bmobr_thm1_1_blanket'
    if 'vonMangoldt' in n and re.search(r'(\(\s*\d+\s*:\s*ℝ\s*\)|\d+)\s*\*\s*√', n):
        return 'NO', 'AP-ψ 要 4√x 型界 = GRH 强度；无条件只有 O(x/log x)，差约 5 个数量级'
    if 'with Nat.Prime' in n and re.search(r'\(1\s*:\s*ℝ\)\s*/\s*↑|1\s*/\s*\(x', n):
        return 'NO', 'Mertens 族：需要常数项 ∫(ψ−t)K = γ−c₀，ψ 公理只钉到 ±1.335（差 5.4e6×）—— 信息不足'
    if 'Chebyshev.psi' in n and re.search(r'0\.[0-8]\d*\s*\*\s*√', n):
        return 'NO', '要求比 0.94 更紧的 ψ 常数；现有文献最小 0.66–0.73，够不到'
    if re.search(r'∃ \(?x\d+ : ℕ\)?.*∀', n) and 'Nat.Prime' in n:
        return 'NO', 'Goldbach/Chen 强度（奇偶性壁垒）'
    return 'MANUAL', '形状不在已知三类内 —— 需要人工判断'

def main():
    tid=sys.argv[1]
    d=fetch(tid)
    st=d.get('statement') or ''
    v,why=verdict(st)
    print(f"task      : {d.get('id')}")
    print(f"points    : {d.get('points')}  active_claims={d.get('active_claims')} proved={d.get('proved')}")
    print(f"verdict   : {v}")
    print(f"reason    : {why}")
    print(f"statement : {st[:200]}")

if __name__=='__main__':
    main()
