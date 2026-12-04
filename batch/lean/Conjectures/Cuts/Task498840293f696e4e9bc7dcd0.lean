import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task498840293f696e4e9bc7dcd0 : (∀ (x1 : ℝ), (75 : ℝ) * (10 : ℝ) ^ (11 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((75 : ℝ) * (10 : ℝ) ^ (11 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact Lib.Numerics.psi_error_bound_094 x1 h11 h19
