import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Taskfb2c441af1c9e20115063e05 : (∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ (5 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1) := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact Lib.Numerics.psi_error_bound_094 x1 h11 h19
