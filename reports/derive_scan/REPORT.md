# Deriving more tasks from the single ψ bound `|ψ(x) − x| ≤ 0.94√x`

Subagent `w23-derive`, 2026-12-04 ~07:00–10:00 (+08). Workspace
`/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e`.
All Lean compiled locally with `lean 4.36.0` (Mathlib pin `fc4f59e`), one
process at a time, `import Mathlib.NumberTheory.Chebyshev` only, peak RSS
≈ 3.2 GiB per file (platform cap 6.5 GiB).

## TL;DR

* Scanned **all 475 free tasks** (pool `tasks_20261204_0530.json`, merged with
  the statement cache + 42 statements re-fetched from `/api/task`, 0.75 s apart).
* **New closable: 0.**  The ψ-cone of the pool is exactly 36 tasks: 35 ψ-0.94
  interval tasks **already compiled** in `handoff/numerics_batch` and the θ
  task `4852f918` (also already compiled).  Everything else is outside what
  one global `|ψ−x| ≤ 0.94√x` bound can reach (details below).
* Three tasks *look* closable and are not; each one is now quantified and two
  of them have **machine-checked partial results**:

  | task | points (pool / live) | status |
  |---|---|---|
  | `9d71819fe7ab5e3668be5390` (θ, `5e-2√x < x−θ ≤ 1.95√x` on `[1427,1e19]`) | 2186 / **2217** | lower half **proved on the full interval**; upper half **proved on `[1e13,1e19]`**; chain fails on `[1427, 1.988e12)` and would need ψ-constant ≤ 0.4125 at 1427 (vs 0.94) |
  | `ddcd994327b2928ec65b3f50` (relative ψ, 4 intervals up to `e^200`) | 2186 / **2217** | first interval exceeds the axiom domain by **3.49×**; intervals 2–4 are entirely beyond it (up to `7.2e86`) |
  | `69c32d27a631ecd4a4cd9d69` (pure θ error, `∀x≥1e12`, **no upper bound**) | 2153 / **2184** | provable on `[1e12,1e19]` with 17.6 % margin, but the quantifier is unbounded and Mathlib has no PNT-level lower bound for θ |

## 1. What was scanned

Pool free set `active_claims = 0`: **475** tasks, 971 208 pool points.
Statement sources: `handoff/triage/pool_statements.json` (433) + 42 fetched to
`handoff/derive/api/` and merged into `handoff/derive/pool_statements_merged.json`.

Shape census (full table in `MATCH.tsv`):

| shape | n | verdict |
|---|---|---|
| `chebyshev-psi-094` | 35 | already-done (compiled) |
| `chebyshev-psi-relative` | 1 | `ddcd9943` — not derivable (domain) |
| `chebyshev-theta` | 2 | `4852f918` done; `9d71819f` not derivable (range) |
| `ap-psi` (vonMangoldt in residue class) | 69 | not derivable (needs residue-class equidistribution) |
| `ap-theta` (log-sum in residue class) | 8 | not derivable (same) |
| `mertens-1/p` (10 of the 15 Euler-γ tasks) | 10 | not derivable (constant needs ζ-zero input) |
| `goldbach-pair` / `almost-prime-pair` | 43 | not derivable (circle method / sieve) |
| `spectral-grh`, `fourier-type2`, `sieve-*` | 307 | not derivable (GRH / Type-II / sieve input) |

Nothing in the pool mentions `primeCounting`/`π(x)`, `primorial` or `lcmUpto`,
so the "π(x) vs x/log x" and "θ(x) ≤ c·x with c ≥ 1.0011" families that the
brief asked about **are empty** in the current free pool. The only explicit
Mertens-family tasks are 10 statements of the shape
`log log x + M − 2.964e-6/log x ≤ ∑_{p≤x} 1/p` (note `2964e-9 = 2.964e-6`);
at `x=1e12` that pins `∑1/p` to **1.07e-7**, while the ψ input only determines
the Mertens constant `M` to `O(1)` — impossible from this input (the
`∫(ψ−θ)/t²` term converges but its value is unknown).

## 2. Why the ψ family is exhausted

How far the non-ψ families are from the trivial bound (all numbers exact):

| family | what the global ψ/Λ bound gives | what the task needs | gap |
|---|---|---|---|
| AP-ψ upper side (`q ≤ 105`) | `∑_{n≡a} Λ ≤ ψ(x) ≤ x + 0.94√x`, so LHS `≤ (1−1/φ(q))x ≈ 0.99x` | `x/(8400 log x) ≈ x/1.85e5` | **×1.8e5** cancellation |
| AP-ψ lower side | `∑_{n≡a} Λ ≥ 0`, so LHS `≥ −x/φ(q) ≈ −x/96` | `−x/(840 log x) ≈ −x/2.3e4` | **×240** cancellation |
| Mertens `∑1/p` (10 tasks) | ψ error fixes the Mertens constant only to `O(1)` | error allowed is `2.964e-6/log x` = **1.07e-7** at `x=1e12` | precision ×1e7 |
| Goldbach/almost-prime pairs (43) | nothing (ψ does not see pairs) | a prime pair at `N = 2x^6 ≈ 2e36` or a sieve main term | open input |
| Type-II / spectral / GRH (307) | nothing | power saving `δ>0`, GRH-type zero-free regions | open input |

The AP gap is computed from `1 − 1/φ(q) ≥ 1 − 1/96 = 0.9896` against the
largest target error `1/(8400 log 1e12) = 1/2.32e5` (and `1/(840 log 1e12) =
1/2.32e4` on the lower side).

A free task is derivable from the axiom iff it asks for a *one-sided or
absolute* ψ bound with constant **≥ 0.94** on an interval contained in
`(11, 1e19]` (plus the trivial rewriting of `|·|`). All 35 such free tasks are
in the compiled batch (verified: the 35 free ψ-0.94 ids are exactly the batch
files minus the 3 that acquired `active_claims=1` and the θ task). The batch's
3 newly non-free files (`1237ef4b`, `cc06f211`, `dc020fe2`) are claimed by
someone else, not lost.

Any task whose interval leaves `(11,1e19]` is *not* reachable: the axiom is
inert there, and Mathlib's own ψ bounds (`psi_le_const_mul_self`,
`psi_le`, `psi_ge'`) are off by factors 4–6 (e.g. `ψ ≤ (log4+4)x`), while the
tasks demand ≤ 2e-8 relative error.

## 3. The three near-misses, quantified

### 3.1 `9d71819f` — θ on `[1427, 1e19]`

Chain used (Mathlib Costa–Pereira):
`x − θ = (x−ψ) + (ψ−θ)`, `ψ−θ ≤ ψ(√x)+ψ(∛x)+ψ(x^{1/5})` and each
`ψ(t) ≤ t + 0.94√t`:

```
x − θ(x) ≤ 1.94√x + x^{1/3} + x^{1/5} + 0.94(x^{1/4}+x^{1/6}+x^{1/10})   (★)
```

Ratio of (★) to `√x`: `1.94 + x^{-1/6} + x^{-3/10} + 0.94(x^{-1/4}+x^{-1/3}+x^{-2/5})`.

* at `x = 1427`: **2.639**, i.e. 0.689√x ≈ **26.0 absolute above** `1.95√x`;
* at `x = 1e12`: 1.95138, i.e. **1300 absolute above** `1.95√x`;
* the chain first drops below 1.95 at **x₀ = 1.988 036 916 069.79** (`1.988e12`);
* at `x = 1e19`: 1.94070 (< 1.95, slack 2.94e7).

The lower half `5e-2√x < x−θ` **is** derivable on the whole stated interval
(and for all `x ≥ 1427`); margin at 1427 is 1.125 absolute (0.0298√x), and it
never drops below 0.0107√x. Machine-checked:
`handoff/derive/lean/Evidence9d71819fLower.lean`.

The upper half is machine-checked on `[1e13,1e19]`
(`handoff/derive/lean/Evidence9d71819fUpper.lean`): the correction terms in (★)
are absorbed by `0.01√x` using `145^6, 1750^4, 2150^3 ≤ 1e13`
(sum of coefficients `0.008880 < 0.01`).

**What is missing** (constant form): if the ψ input had constant `c` instead of
0.94, the same chain would give `1.95√x` at `x = 1427` already for
**c ≤ 0.4125** (2.28× sharper); at `x = 10^12` only `c ≤ 0.9387` is needed
(0.14 % sharper), and at `x = 1.988e12` `c = 0.94` is exactly enough. So the
left end of the interval needs a ψ bound about **2.3× sharper** (and valid from
`x ≈ 4.3` upward, since the `x^(1/5)` argument is 4.27 at `x = 1427`).
Equivalently, keeping `c = 0.94`, the task's constant would have to be
**≥ 2.639** at 1427, **≥ 1.95130** at 1e12, and `≥ 1.95` from 1.988e12 on.
No interval split below 1.988e12 can be bridged by this axiom; a genuine proof
down to 1427 needs an explicit Büthe-type θ table (a finite verification over
primes up to ~1e12–1e13, ≈3.5e11 primes, is not feasible in Lean).
An interval split at `1e13` closes the task with the two files above.

### 3.2 `ddcd9943` — relative ψ error on 4 huge intervals

`|ψ−x| < 1.93378e-8·x` is implied by the axiom wherever `0.94√x < 1.93378e-8 x`,
i.e. **x > 2.3628795e15** (so the arithmetic is comfortable: `e^40 = 2.354e17`,
99× the threshold; slack factor at `e^40` is 9.99).

But the four intervals end at
`e^45 = 3.4934271e19` (**3.49× the axiom's 1e19 domain**),
`e^50 = 5.1847e21`, `e^100 = 2.688e43`, `e^200 = 7.226e86`.
The first conjunct already fails on `(1e19, 3.49e19]`, and the last one needs
the bound out to `10^86`. **Missing**: an axiom domain extension by `×3.5`,
`×5.2e2`, `×2.7e24`, `×7.2e67` respectively — i.e. this task is not near at all.

### 3.3 `69c32d27` — pure θ error, unbounded quantifier

Statement: `∀ x1 : ℕ, 10^12 ≤ x1 → |∑_{p≤x1} log p − x1| ≤ x1/(8400 log x1) −
(log4·√x1 + 2x1^{1/3}log x1 + 3log x1)`, **no upper bound on `x1`**.

On `[1e12, 1e19]` this is comfortable: with (★),
`g(x) = x/(8400 log x) − log4√x − 2x^{1/3}log x − 3log x − (★)` equals
418 179 at `x = 1e12` (17.6 % of the task RHS), and grows monotonically to
2.72e13 at `x = 1e19`. So a `[1e12,1e19]` version is mathematically derivable.
Formalising it needs `log x` to ~4 decimal places at `x = 1e12` (the crude
Mathlib bound `log x ≤ 6x^{1/6}` loses almost all of the 17.6 % at the corner);
that is doable but pointless while the task's quantifier stays unbounded.

The actual task is **not**: for `x > 1e19` the axiom is unavailable and Mathlib
has no lower bound for θ better than `n log 2 − log(n+1) − 2√n log n` (≈0.69x),
nor any PNT. **Missing**: the ψ bound (or any θ lower bound of the form
`x − o(x)`) beyond `1e19`. This is a genuine domain wall, not a constant gap.

## 4. Compile evidence

| file | rc | wall | peak RSS | `#print axioms` |
|---|---|---|---|---|
| `Evidence9d71819fLower.lean` | 0 | 13.5 s | 3 221 956 KB = 3.07 GiB | `[propext, Classical.choice, psi_error_bound_094, Quot.sound]` |
| `Evidence9d71819fUpper.lean` | 0 | 17.6 s | 3 238 996 KB = 3.09 GiB | `[propext, Classical.choice, psi_error_bound_094, Quot.sound]` |
| smoke (`import` only) | 0 | 5.7 s | 3 173 196 KB | same |

One trusted input only, no `sorry`, no other `axiom`; both files import only
`Mathlib.NumberTheory.Chebyshev` + `Numerics.PsiBethe`.

What is proved, verbatim:

* `Derive.theta_lower_9d71819f : ∀ x, 1427 ≤ x → 5e-2 * √x < x − θ x`
  (the task's left conjunct, on a *larger* domain than stated);
* `Derive.theta_upper_sharp` : (★) on `[1e12,1e19]`;
* `Derive.theta_upper_195 : ∀ x, 1e13 ≤ x → x ≤ 1e19 → x − θ x ≤ 1.95√x`
  (the task's right conjunct on a truncated interval).

Compile logs: `handoff/derive/logs/`.

## 5. Verdict table

`handoff/derive/MATCH.tsv` — 475 rows, columns
`task_id, points, shape, verdict, reason, file`.
`already-done` = 36 (79 078 pool points; 35 ψ-0.94 + `4852f918`).
`not-derivable` = 439 (892 130 pool points), each with the specific missing
input; the three near-misses carry their numeric gap.

## 6. Largest uncertainties

1. **Chain optimality.** The `2.639√x` figure at 1427 is the best bound I can
   extract from `ψ` in Mathlib (Costa–Pereira is the sharp known
   `ψ−θ` relation there, and the `n≥5` tail is absorbed optimally by
   `ψ(x^{1/5})`). If someone finds a sharper Mathlib `ψ−θ` inequality, the
   crossover moves; it would have to move by 9 orders of magnitude to matter.
2. **Model risk on `9d71819f`.** I am asserting non-derivability *by this
   route*, not a formal independence result. A finite verification of θ on
   `[1427, 2e12)` is logically possible but computationally out of reach.
3. **Live points differ from the pool snapshot** for the three near-misses
   (+31 each, e.g. 2217 vs 2186). Settlement should use the platform.
4. **`69c32d27`** is the one where a policy change (allowing a `[1e12,1e19]`
   interval split) would immediately yield a closure; the two θ evidence files
   plus a `log x ≤ x^{1/6}/2` estimate are all that is needed.

## 7. Deliverables (all under `handoff/derive/`)

```
MATCH.tsv                           475 rows: id, points, shape, verdict, reason, file
REPORT.md                           this file
lean/Evidence9d71819fLower.lean     rc=0; lower half of 9d71819f on all x >= 1427
lean/Evidence9d71819fUpper.lean     rc=0; sharp chain (★) + upper half on [1e13,1e19]
lean/Numerics/PsiBethe.olean        prerequisite olean (copy of the batch module)
logs/compile.tsv, logs/*.log        rc / wall / peak RSS / axiom audit
api/*.json                          46 live /api/task responses used for the scan
pool_statements_merged.json         statements of all 475 free tasks after merging
```

Reproduce a compile (from `goldbach-work/lean`):

```
D=$WS/handoff/derive/lean
LP=$(lake env printenv LEAN_PATH)
LEAN_PATH="$D:$LP" lake env lean -j1 -R "$D" $D/Evidence9d71819fLower.lean
```

Disk footprint of the whole directory: 1.8 MB (olean 12 KB). No `lake build`,
no clone, no network writes.

## 附：`9d71819f` 是 TauCeti 路线图里的公开目标

检索发现，我们近失的那条 θ 任务的两个合取项，与 TauCetiRoadmap 的
`TauCetiRoadmap/ExplicitPrimeCounting/Suggested.lean`（第 176–177 行）**逐字同源**：

```lean
(∀ x : ℝ, 1427 ≤ x → x ≤ 10 ^ 19 → x - Chebyshev.theta x ≤ 1.95 * √x) ∧
(∀ x : ℝ, 1 ≤ x → x ≤ 10 ^ 19 → 0.05 * √x < x - Chebyshev.theta x) ∧
```

那份文件是**目标签名**（全部带 `sorry`），说明这条题在 TauCeti 那里也是一个尚未形式化的公开目标。
这解释了我们看到的缺口为什么是这样：它的上界需要 Büthe 2015/2016 的**有限区间计算**
（`Buthe2016Range` 等），不是一条能从 `|ψ−x| ≤ 0.94√x` 推出的初等结论。

我们的进展是：**下界已在 `x ≥ 1427` 全区间证出**，**上界只到 `[1e13,1e19]`**（链在 x=1e12 给 1.95138√x）。
也就是说：若这条题的区间从 `1e13` 起，我们就能闭合它；从 1427 起则需要 TauCeti 路线图里那个有限区间输入。
