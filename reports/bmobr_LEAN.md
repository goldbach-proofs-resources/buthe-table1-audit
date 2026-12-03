# Lean wiring draft — BMOBR Thm 1.1 blanket ψ(x;q,a) bound

**Status: uncompiled draft.** No `lean`/`lake` was run (the machine is busy with
the square-packing reproduction). Everything here is a signature/proof sketch
against the project's pinned Mathlib (`gb-claim/lean/lakefile.toml`,
`mathlib` rev `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, Lean v4.36.0).

Target module (from the pool task record):
`gb-claim/lean/Conjectures/Goldbach/FixedApBmorPsi.lean`, whose top-level claim
should be named `Conjectures.Goldbach.FixedApBmorPsi`. The axiom and bridge
below live in `namespace FR7022.BmorReduction`, next to the existing `psi` and
`ExplicitAPBound`, so the reduction file can import them.

The existing file `Conjectures/Goldbach/FixedApBmorReduction.lean` already
contains the two objects we need to reuse:

* `FR7022.BmorReduction.psi (q a n : ℕ) : ℝ` — the *Nat, filtered-sum* form
  used by the pool (lines 8–10 of that file);
* `FR7022.BmorReduction.ExplicitAPBound : Prop` — the exact statement needed
  (`∀ q a n, 3 ≤ q → q ≤ 105 → a.Coprime q → 8·10^9 ≤ n → |psi q a n − n/φ(q)| ≤ n/(840 log n)`),
  with the comment *"This is the portion of Bennett–Martin–O'Bryant–Rechnitzer,
  Thm 1.1, needed here. We use ≤ instead of the paper's strict inequality."*

So the end state is: **one axiom in the paper's real-variable vocabulary**, one
**proved** bridge lemma, then `ExplicitAPBound` by a 10-line proof, then one
line per pool task.

---

## 1. The axiom (the trusted entry)

```lean
import Mathlib.NumberTheory.ArithmeticFunction.VonMangoldt
import Mathlib.Data.Nat.Totient
import Mathlib.Algebra.Order.Floor.Defs
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic
import Conjectures.Goldbach.FixedApBmorReduction

open scoped BigOperators
open ArithmeticFunction (vonMangoldt)

namespace FR7022.BmorReduction

/-- `ψ(x;q,a) = ∑_{n ≤ x, n ≡ a (mod q)} Λ(n)`, as a function of real `x`. -/
noncomputable def psiAP (x : ℝ) (q a : ℕ) : ℝ :=
  ∑ n ∈ Finset.range (Nat.floor x + 1),
    if n % q = a % q then vonMangoldt n else 0

/-- BMOBR, *Explicit bounds for primes in arithmetic progressions*,
Illinois J. Math. 62 (2018), Theorem 1.1, eqs. (1.9)–(1.11)
(arXiv:1802.00085v3, Theorem 1), specialised to the blanket small-modulus case:

  `3 ≤ q ≤ 10^4`, `a` coprime to `q`, `x ≥ 8·10^9`
  ⟹ `|ψ(x;q,a) − x/φ(q)| < x/(840·log x)`.

This is the corollary of (1.9) obtained by combining `c_ψ(q) ≤ c_0(q) = 1/840`
(from (1.10)) and `x_ψ(q) ≤ x_0(q) = 8·10^9` (from (1.11)), for `x ≥ 8·10^9`.
The paper's RHS `(1/840)·x/log x` and the form below are the same real number
(they differ only by `(1/840)·(x/log x) = x/(840·log x)`, a field identity). -/
axiom bmobr_thm1_1_blanket (q a : ℕ) (x : ℝ)
    (hq3 : 3 ≤ q) (hq4 : q ≤ 10 ^ 4)
    (ha : a.Coprime q) (hx : (8 * 10 ^ 9 : ℝ) ≤ x) :
    |psiAP x q a - x / (q.totient : ℝ)| < x / (840 * Real.log x)

end FR7022.BmorReduction
```

Why `a % q` rather than `a`: `ψ(x;q,a)` depends only on `a mod q`; the pool
always has `a < q`, so the two agree, and the `%` form means the bridge does
not need an `a < q` side condition. `a = 0` is impossible under
`a.Coprime q` for `q ≥ 3` (`Nat.coprime_zero_left`), matching the paper's
"relatively prime positive integers `a` and `q`" in (1.5).

## 2. The bridge (proved, not axiomatised)

```lean
namespace FR7022.BmorReduction

/-- Real-`x` ψ at an integer agrees with the pool's Nat filtered sum. -/
theorem psiAP_natCast (q a n : ℕ) :
    psiAP (n : ℝ) q a = FR7022.BmorReduction.psi q a n := by
  unfold psiAP FR7022.BmorReduction.psi
  rw [Nat.floor_natCast, Finset.sum_filter]

/-- The named analytic input consumed by the cut tree, derived from the
    real-variable paper statement (axiom). -/
theorem bmobr_explicit_ap_bound : ExplicitAPBound := by
  intro q a n hq3 hq105 ha hn
  have hq4 : q ≤ 10 ^ 4 := by omega
  have hn' : (8 * 10 ^ 9 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn
  have h := bmobr_thm1_1_blanket q a (n : ℝ) hq3 hq4 ha hn'
  rw [psiAP_natCast] at h
  exact le_of_lt h

end FR7022.BmorReduction
```

That is the whole bridge: **12–18 lines**, of which the load-bearing steps are

| step | why it is needed | status |
|---|---|---|
| `psiAP` definition | the paper's ψ is over real `x`, the pool's is `ℕ` | new def |
| `Nat.floor_natCast` | `Nat.floor (n:ℝ) = n` | present in pinned Mathlib (`Mathlib/NumberTheory/Chebyshev.lean` uses it; also `PlancherelMellinPrimeKit.lean` in this repo) |
| `Finset.sum_filter` | `∑ k ∈ s.filter p, f k = ∑ k ∈ s, if p k then f k else 0` | used by the existing `FixedApBmorReduction.lean` (`rw [psi, Finset.sum_filter]`) |
| `le_of_lt` | tasks ask `≤`, paper prints `<` | one line |
| `x/(840 log x)` vs `(1/840)·x/log x` | purely cosmetic; the axiom is stated in the former shape | avoided |
| `Nat.cast` of `q.totient` | `q.totient` is the same term on both sides | definitional |
| `8·10^9` Nat→Real | `exact_mod_cast hn` | one line |

**What is *not* needed:** monotonicity in `x`, a separate `x ≥ x_ψ(q)` check, a
per-modulus case split, `a < q`, or a `Real.log ≠ 0` side goal (the axiom
already carries the final `1/840` form; the positivity of `x/log x` is used
only in the *mathematical* derivation from (1.9), not in Lean).

**Honest caveat.** The draft above is not compiled; `Finset.sum_filter` may
need `simp only [Finset.sum_filter]` depending on its orientation in this
Mathlib, and `exact_mod_cast hn` may need `norm_num` help on `10^9`. These are
one-tactic fixes, not statement changes.

## 3. How the 17 tasks consume it

After `bmobr_explicit_ap_bound` is in scope, each of the 17 frozen statements is
a one-line proof body. The three shapes:

```lean
-- 12 two-sided tasks
intro x1 x2 x3 h3 h105 h30 hlt hcop hx
exact bmobr_explicit_ap_bound x1 x2 x3 h3 (by omega) hcop hx

-- 3 upper-only tasks
intro x1 x2 x3 h3 h105 h30 hlt hcop hx hx12
exact (abs_le.mp (bmobr_explicit_ap_bound x1 x2 x3 h3 (by omega) hcop hx)).2

-- 2 lower-only tasks
intro x1 x2 x3 h3 h105 h30 hodd hlt hcop hx
exact (abs_le.mp (bmobr_explicit_ap_bound x1 x2 x3 h3 (by omega) hcop hx)).1
```

`h3 : 3 ≤ x1`, `h105 : x1 ≤ 105`, `hcop : x2.Coprime x1`, `hx : 8000000000 ≤ x3`;
`h30`, `hlt`, `hx12`, `hodd` are the tasks' extra hypotheses and are simply
unused (they only *weaken* the statement). `(by omega)` discharges
`x1 ≤ 10^4` from `x1 ≤ 105`.

The same one-liner closes the parent task `L-goldbach-fixed-ap-bmor-psi`
(3,437 pts, `q ≤ 105`, `a < q`), which is not part of the 17.

## 4. Do not axiomatise the Nat form directly

The tempting shortcut is

```lean
axiom bmobr_explicit_ap_bound : FR7022.BmorReduction.ExplicitAPBound
```

— one line, zero bridge. It is **not recommended**: the trusted statement then
no longer matches any printed theorem (it silently bundles `x : ℝ → n : ℕ`,
`< → ≤`, `c_ψ(q) → 1/840`, and the `Λ(0)=Λ(1)=0` endpoint convention). Keep the
axiom in the paper's vocabulary and let the 12–18 line bridge carry those steps,
so the receipt's `lean.axiom` field points at a statement a reader can compare
with (1.9)–(1.11).

## 5. Residual risks (for the wiring wave)

1. **Uncompiled.** Names `Nat.floor_natCast`, `Finset.sum_filter`,
   `ArithmeticFunction.vonMangoldt`, `Nat.totient` are all present in the
   pinned checkout, but the exact `rw`/`simp` incantations may need one pass.
2. **`psiAP` junk value at negative `x`.** `Nat.floor x = 0` for `x < 0`; the
   axiom is only used at `x = n ≥ 8·10^9`, so harmless.
3. **`a` positivity.** The paper's (1.5) says positive `a`; the pool's
   `a < q`, `Coprime a q`, `q ≥ 3` implies `a ≥ 1`. No formal gap, but worth a
   comment in the final file.
4. **`n = 0` / `n = 1` endpoint.** `Finset.range (n+1)` includes `0,1`; both
   `Λ 0 = Λ 1 = 0` (S1 (1.5) sums over prime powers only). The axiom already
   uses the same `0..n` range, so the bridge never cases on this.
