/-
  Compiled BMOBR evidence: one trusted axiom + proved Nat<->Real bridge +
  17 pool statements psi(x;q,a), each copied verbatim from the frozen platform
  snapshot handoff/triage/tasks_api/<task-id>.json (2026-12-03 16:34 fetch;
  see handoff/bmobr/{STMT,LEAN}.md for the paper audit).

  Trusted input (the ONLY axiom declared in this file):
    Bennett-Martin-O'Bryant-Rechnitzer, "Explicit bounds for primes in
    arithmetic progressions", Illinois J. Math. 62 (2018) 427-532,
    Theorem 1.1, eqs. (1.9)-(1.11) (arXiv:1802.00085v3, Theorem 1),
    in its small-modulus corollary form
      3 <= q <= 10^4, gcd(a,q) = 1, x >= 8*10^9
        ->  |psi(x;q,a) - x/phi(q)| < x/(840 log x).
    This is the printed inequality (1.9) with c_psi(q) <= c_0(q) = 1/840
    (1.10) and x_psi(q) <= x_0(q) = 8*10^9 (1.11) substituted; it is the
    `ExplicitAPBound` consumed by the pool's cut tree.

  The bridge `psiAP_nat` below is PROVED, not axiomatised: it relates the
  real-variable psiAP to the pool's `sum over range (n+1) with n % q = a % q`.
  Stage A (BMOBR's 17 tasks) lives in Buthe2a_Full.lean; the two trusted
  inputs are deliberately kept in two separate files and are never merged.
-/
import Mathlib.NumberTheory.Chebyshev
import Mathlib.Tactic

open scoped BigOperators

/-- `psi(x;q,a) = sum_{n <= x, n = a (mod q)} Lambda(n)`, as a function of the
real variable `x` (paper's vocabulary, eq. (1.5) of BMOBR). -/
noncomputable def psiAP (x : ℝ) (q a : ℕ) : ℝ :=
  ∑ n ∈ Finset.range (Nat.floor x + 1),
    if n % q = a % q then ArithmeticFunction.vonMangoldt n else 0

/-- BMOBR Theorem 1.1 (Illinois J. Math. 62 (2018)), small-modulus corollary
`3 <= q <= 10^4`, `x >= 8*10^9`, `gcd(a,q) = 1`.  This is the single trusted
input of this file. -/
axiom bmobr_thm1_1_blanket (q a : ℕ) (x : ℝ)
    (hq3 : 3 ≤ q) (hq4 : q ≤ 10 ^ 4) (ha : a.Coprime q)
    (hx : (8 * 10 ^ 9 : ℝ) ≤ x) :
    |psiAP x q a - x / (q.totient : ℝ)| < x / (840 * Real.log x)

/-- Bridge (PROVED): at a natural argument the real-variable `psiAP` is exactly
the pool's filtered sum `sum x in range (n+1) with x % q = a % q, Lambda x`. -/
theorem psiAP_nat (q a n : ℕ) :
    psiAP (n : ℝ) q a
      = ∑ k ∈ Finset.range (n + (1 : ℕ)) with k % q = a % q,
          ArithmeticFunction.vonMangoldt k := by
  simp only [psiAP, Nat.floor_natCast]
  rw [Finset.sum_filter]

namespace Bmobr

/-- `L-goldbach-cut-ac21cbfc6b3ea0da898faa58` (2179 pts, MATCH.tsv), frozen statement. -/
theorem task_ac21cbfc6b3ea0da898faa58 :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → Odd x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h7
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h6 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-10797a62cd6af1a82d2f6e56` (2177 pts, MATCH.tsv), frozen statement. -/
theorem task_10797a62cd6af1a82d2f6e56 :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → (67 : ℕ) < x1 → (30 : ℕ) < x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h7
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h6 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-6f45adaf7a957b962a2f766b` (2177 pts, MATCH.tsv), frozen statement. -/
theorem task_6f45adaf7a957b962a2f766b :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (67 : ℕ) → (30 : ℕ) < x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h7
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h6 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-67e91b9225d5ec6de3e5ee0a` (2173 pts, MATCH.tsv), frozen statement. -/
theorem task_67e91b9225d5ec6de3e5ee0a :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x3 ≤ (10 : ℕ) ^ (12 : ℕ) → ∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h5 hx'
  rw [psiAP_nat] at h
  exact (abs_le.mp (le_of_lt h)).2

/-- `L-goldbach-cut-85ed6f8b6e2169f99c82f19b` (2167 pts, MATCH.tsv), frozen statement. -/
theorem task_85ed6f8b6e2169f99c82f19b :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x3 ≤ (10 : ℕ) ^ (12 : ℕ) → -(↑x3 / ((840 : ℝ) * Real.log ↑x3)) ≤ ∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h5 hx'
  rw [psiAP_nat] at h
  exact (abs_le.mp (le_of_lt h)).1

/-- `L-goldbach-cut-d0a8995041e206fe36cb9c8a` (2166 pts, MATCH.tsv), frozen statement. -/
theorem task_d0a8995041e206fe36cb9c8a :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → Even x1 → (10 : ℕ) < x1 → (20 : ℕ) < x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → |∑ x13 ∈ Finset.range (x3 + (1 : ℕ)) with x13 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x13 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7 h8 h9
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h9
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h8 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-8db46434cc03d5f1c40587a3` (2153 pts, MATCH.tsv), frozen statement. -/
theorem task_8db46434cc03d5f1c40587a3 :
    ∀ (x1 x2 x3 : ℕ), (15 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x3 ≤ (1000000000000 : ℕ) → ∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h5 hx'
  rw [psiAP_nat] at h
  exact (abs_le.mp (le_of_lt h)).2

/-- `L-goldbach-cut-f018922cb96b55bc467ee2de` (2146 pts, MATCH.tsv), frozen statement. -/
theorem task_f018922cb96b55bc467ee2de :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → (30 : ℕ) < x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (10000000000 : ℕ) < x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h5 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-ebd65971772cd0960bdbc27c` (2145 pts, MATCH.tsv), frozen statement. -/
theorem task_ebd65971772cd0960bdbc27c :
    ∀ (x1 x2 x3 : ℕ), (31 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (10000000000 : ℕ) < x3 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-efffdf1e2a405c12cc38a31b` (2145 pts, MATCH.tsv), frozen statement. -/
theorem task_efffdf1e2a405c12cc38a31b :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (10000000000 : ℕ) < x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h5 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-6d87ee809bbf383799992c4c` (2123 pts, MATCH.tsv), frozen statement. -/
theorem task_6d87ee809bbf383799992c4c :
    ∀ (x1 x2 x3 : ℕ), (11 : ℕ) ≤ x1 → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x1 ≤ (2 : ℕ) * x2 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-8f9df0999f9efb43c5202775` (2123 pts, MATCH.tsv), frozen statement. -/
theorem task_8f9df0999f9efb43c5202775 :
    ∀ (x1 x2 x3 : ℕ), (11 : ℕ) ≤ x1 → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (2 : ℕ) * x2 < x1 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-cd1f9bf54c9d1b43dfffad84` (2104 pts, MATCH.tsv), frozen statement. -/
theorem task_cd1f9bf54c9d1b43dfffad84 :
    ∀ (x1 x2 x3 : ℕ), (11 : ℕ) ≤ x1 → x1 ≤ (30 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x1 ≤ x2 + x2 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-763ccc578a7c17c4ef193875` (2092 pts, MATCH.tsv), frozen statement. -/
theorem task_763ccc578a7c17c4ef193875 :
    ∀ (x1 x2 x3 : ℕ), (31 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x2 * x2 < x1 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-b90b40306b82c88bfc92f078` (2092 pts, MATCH.tsv), frozen statement. -/
theorem task_b90b40306b82c88bfc92f078 :
    ∀ (x1 x2 x3 : ℕ), (31 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → x1 ≤ x2 * x2 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [psiAP_nat] at h
  exact le_of_lt h

/-- `L-goldbach-cut-04053f397f27a918475d3cf7` (2083 pts, MATCH.tsv), frozen statement. -/
theorem task_04053f397f27a918475d3cf7 :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → Odd x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → ∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h7
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h6 hx'
  rw [psiAP_nat] at h
  exact (abs_le.mp (le_of_lt h)).2

/-- `L-goldbach-cut-b0ff81cb33d2ffeff9994238` (2083 pts, MATCH.tsv), frozen statement. -/
theorem task_b0ff81cb33d2ffeff9994238 :
    ∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x1 ≤ (30 : ℕ) → Odd x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → -(↑x3 / ((840 : ℝ) * Real.log ↑x3)) ≤ ∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h7
  have h := bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h6 hx'
  rw [psiAP_nat] at h
  exact (abs_le.mp (le_of_lt h)).1

end Bmobr

/-! ### Audit trail: axioms used by each theorem

Expected on every line: `bmobr_thm1_1_blanket` plus Lean's three
standard axioms `propext`, `Classical.choice`, `Quot.sound`. -/

#print axioms bmobr_thm1_1_blanket
#print axioms psiAP_nat
#print axioms Bmobr.task_ac21cbfc6b3ea0da898faa58
#print axioms Bmobr.task_10797a62cd6af1a82d2f6e56
#print axioms Bmobr.task_6f45adaf7a957b962a2f766b
#print axioms Bmobr.task_67e91b9225d5ec6de3e5ee0a
#print axioms Bmobr.task_85ed6f8b6e2169f99c82f19b
#print axioms Bmobr.task_d0a8995041e206fe36cb9c8a
#print axioms Bmobr.task_8db46434cc03d5f1c40587a3
#print axioms Bmobr.task_f018922cb96b55bc467ee2de
#print axioms Bmobr.task_ebd65971772cd0960bdbc27c
#print axioms Bmobr.task_efffdf1e2a405c12cc38a31b
#print axioms Bmobr.task_6d87ee809bbf383799992c4c
#print axioms Bmobr.task_8f9df0999f9efb43c5202775
#print axioms Bmobr.task_cd1f9bf54c9d1b43dfffad84
#print axioms Bmobr.task_763ccc578a7c17c4ef193875
#print axioms Bmobr.task_b90b40306b82c88bfc92f078
#print axioms Bmobr.task_04053f397f27a918475d3cf7
#print axioms Bmobr.task_b0ff81cb33d2ffeff9994238
