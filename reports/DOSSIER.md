# DOSSIER: published explicit results vs. this board's task shapes

A reference for anyone trying to prove tasks on `www.goldbach.tech` from **literature inputs**
instead of from scratch. Everything below is either (a) a result we used ourselves and verified the
statement of, or (b) a result catalogued by the TauCeti roadmap
(`TauCetiRoadmap/ExplicitPrimeCounting/Suggested.lean`), i.e. *provenance is that catalogue*, not
necessarily our own reading of each paper.

## 1. The three inputs we actually use

| Name | Statement (Mathlib notation) | Source | Covers |
|---|---|---|---|
| `Lib.Numerics.psi_error_bound_094` | `11 < x → x ≤ 10^19 → \|ψ x − x\| ≤ 0.94 * √x` | Büthe, *An analytic method for bounding ψ(x)*, Math. Comp. 87 (2018) 1991–2009, Thm 2(a) | **39** pool tasks |
| `Lib.Numerics.theta_bounds_buthe` | `1427 ≤ x → x ≤ 10^19 → x − θ x ≤ 1.95 * √x` **and** `1 ≤ x → x ≤ 10^19 → 0.05 * √x < x − θ x` | same paper, Thm 2 (θ conjuncts) | **2** pool tasks |
| `Lib.Numerics.bmobr_thm1_1_blanket` | AP-ψ error, blanket constant `1/840` | Cully-Hugill & Johnston, *On the error term in the explicit formula of Riemann–von Mangoldt*, Illinois J. Math. 62 (2018), Thm 1.1 | **17** pool tasks |

**Endpoints matter.** Büthe's θ bound starts at `1427`, not `1`. Writing `1 < x` would *widen* what you
may assume — that is an extra trust increase, not a notational convenience. We recorded the platform's
task statement and the theorem statement side by side for exactly this reason.

## 2. The wider catalogue (TauCeti roadmap, `ExplicitPrimeCounting/Suggested.lean`)

These are the other explicit results that roadmap states. **None of them matched a free task on this
board** when we screened all 470+ free statements (Sept–Dec 2026 pool), so they are listed for the
next person who needs them rather than because we used them.

| Result | Kind | Source (as catalogued) |
|---|---|---|
| `MVDiagonalFiniteRange` | finite-range Möbius/totient sum, `log u + 1.07 ≤ ∑ μ²(q)/φ(q)` on `[6, 10^9)` | Montgomery–Vaughan, *The large sieve* (1973) Lemma 7; Büthe, Brun–Titchmarsh weighted sum, Lemma 4.5 |
| `BrunTitchmarshFiniteRange` | weighted large sieve, constant `3/2`, `25 ≤ n ≤ 2·10^4` | Montgomery–Vaughan (1973) Thm 2 |
| `Buthe2016Range` | `\|ψ − x\| ≤ √x log²x/(8π)` on `59 < x < 5000`, θ analogue on `599 < x < 5000` | Büthe, Math. Comp. 85 (2016) Thm 2 |
| `Schoenfeld1976Range` | `θ`, `ψ` bounds under RH, several ranges | Schoenfeld, Math. Comp. 30 (1976), Thm 6*, (6.2)–(6.4) of Thm 10, (6.18), Thm 12 |
| `LeeNosalRange` | `ψ`, `θ` bounds under RH to height `10^7` | Lee–Nosal, J. Number Theory 283 (2026), arXiv 2312.05628v4, Thm 1.2 |
| `ZetaZeroReciprocalSum`, `ZetaZeroCountLowRange` | `∑_{0<Im ρ≤10^7} 1/Im ρ ≤ 16.2106480369`; zero count below `10^9` | Lee–Nosal arXiv 2312.05628v4, displays (8), (10) |
| `ZetaZeroCubeSum` | `∑ 1/γ³` bound | Rosser (1941) Lemma 17, as used by Dusart, Math. Comp. 85 (2016) Lemma 3.4 |
| `PrimeGapLogSquareVerified`, `TrudgianGapBound`, `AxlerGapBound` | prime-gap verifications and record gaps | Oliveira e Silva–Herzog–Pardi, Math. Comp. 83 (2014) §2.2 & Table 8; Trudgian, Ramanujan J. 39 (2016); Axler, Integers 24 (2024) A34 |
| `RobinNthPrimeRange` | `k(ln k + ln ln k − 1) < p_k` | Dusart, Math. Comp. 68 (1999), line 118 |
| `AxlerPrimeCountingUpperRange` | upper bounds for `π(x)` | Axler, Integers 24 (2024) A34, §3–5 |
| `DudekPlattRange` | Ramanujan-type inequality, one failure | Dudek–Platt, Exp. Math. 24 (2015), §1, §3.1 |
| `TrudgianIntervalRange`, `AxlerIntervalRange` | `\|ψ−x\|`-type interval verifications, threshold `2898239` | Trudgian, Ramanujan J. 39 (2016) Cor. 2; Axler (2024) Thm 1.2 |
| `VanlalngaiaRange` | `\|∑_{p≤x} 1/p − loglog x − M\| ≤ 1/log³x` on `[24284, 89967803]` | Vanlalngaia, Integers 17 (2017) A11, Cor. 1 |
| `LamzouriLiSoundararajanRange` | bounds in progressions | Lamzouri–Li–Soundararajan, Math. Comp. 84 (2015) §4.3 |

## 3. Measured gaps (tasks that no published explicit result reaches)

| Task family | What it needs | How far off |
|---|---|---|
| AP-ψ with tighter constants | `c ≤ 1/3360` (per the frozen statements) | **below** the smallest value printed in the tables we surveyed (`1/2729`) ⇒ no *literature input* reaches it. **Correction (2026-12-04): "no published constant" does not mean "not provable"** — see §3b |
| Mertens family (`∑ 1/p`) | error `≤ 6.836e-6/log x` **and** the constant `M` | the constant needs `∫₂^∞(ψ−t)K = γ − c₀`, which a `√x` bound cannot supply: pinned only to `±1.335`, need `2.47e-7` (**5.4×10^6** short) |
| `θ` upper bound below `1427` | `x − θ x ≤ 1.95√x` from `x=1427` | a ψ-derived chain gives `2.639√x` at `x=1427` (needs `0.4125`, have `0.94`) — only Büthe's own θ conjunct works |
| `ψ` beyond `10^19` | any bound above the computed range | Büthe stops at `10^19`; the kernel-checked Zenodo result starts at `2^256 ≈ 1.16e77` |


## 3b. Correction: tight-constant AP tasks are expensive, not impossible

While this document was being written, main received a merged, **axiom-free** proof of an AP-psi task:

- `lean/Conjectures/Cuts/Task601166c75b136066768c6290.lean` — **26,887 lines / 2,095,316 bytes**
  (i.e. right under the 2 MiB per-file cap), 2,234 lemmas/theorems, 26887 lines,
  merged in commit `1f809a6`, closing `L-goldbach-cut-601166c7…` (q ∈ [3,15], x³ ≥ 8·10⁹, constant `1/840`).

It does this by *computing*: explicit certificates (`relOK`, `cert_sound`), character classification, and
"auto-generated analytic tails" — all inside one file, checkable by the kernel, with **no trusted axiom**.

So the honest statement about the tight-constant AP family is:

| Claim | Status |
|---|---|
| "no published table has the constant the task asks for" | **true** (smallest surveyed: `1/2729`) |
| "therefore the task cannot be proved" | **false** — it can be proved by explicit computation, as `Task601166c7` shows |

What actually limits that route is **engineering**, not mathematics: the 2 MiB per-file cap
(their q ≤ 15 case already uses 2.09 MB, and our tasks need q ≤ 105) and the 2700 s kernel budget.

We record this because our earlier sweep labelled this family "not derivable"; that label was about
*derivability from literature inputs*, and it was being read as a statement about provability. It was not.

## 4. How to check a claim in this document

- Constants and endpoints: read the statement in `batch/lean/Lib/Numerics/*.lean`, not this table.
- Whether a table entry matches a task: `MATCH.tsv` from the sweep (`reports/derive_scan/`), which lists
  all 475 free tasks with verdicts.
- Whether a proof compiles: `scripts/verify_task.sh`.
