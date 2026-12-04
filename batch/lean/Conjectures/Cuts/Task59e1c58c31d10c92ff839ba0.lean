import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task59e1c58c31d10c92ff839ba0 : (∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) ≤ x1 → x1 ≤ √((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ)) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hs : (√((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ))) ≤ (10 : ℝ) ^ 19 := by
      rw [Real.sqrt_le_iff]
      constructor <;> norm_num
    linarith
  exact Lib.Numerics.psi_error_bound_094 x1 h11 h19
