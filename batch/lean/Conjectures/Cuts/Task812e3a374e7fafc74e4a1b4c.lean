import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task812e3a374e7fafc74e4a1b4c : (∀ (x1 : ℝ), (25 : ℝ) * (10 : ℝ) ^ (11 : ℕ) < x1 → x1 ≤ (5 : ℝ) * (10 : ℝ) ^ (12 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((25 : ℝ) * (10 : ℝ) ^ (11 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((5 : ℝ) * (10 : ℝ) ^ (12 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact Lib.Numerics.psi_error_bound_094 x1 h11 h19
