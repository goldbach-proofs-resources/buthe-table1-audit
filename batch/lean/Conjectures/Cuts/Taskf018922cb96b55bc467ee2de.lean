import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.ApPsiBmor

theorem Conjectures.Cuts.Taskf018922cb96b55bc467ee2de : (∀ (x1 x2 x3 : ℕ), (3 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → (30 : ℕ) < x1 → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (10000000000 : ℕ) < x3 → |∑ x11 ∈ Finset.range (x3 + (1 : ℕ)) with x11 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x11 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3)) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6 h7
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h6
  have h := Lib.Numerics.bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h1 hq4 h5 hx'
  rw [Lib.Numerics.psiAP_nat] at h
  exact le_of_lt h
