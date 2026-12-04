import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task6c1a5c776f4e091c4b7fdfe2 : (∀ (x1 : ℝ), (10 : ℝ) ^ (16 : ℕ) ≤ x1 → x1 ≤ √((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ)) → x1 - Chebyshev.psi x1 ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (16 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hs : (√((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ))) ≤ (10 : ℝ) ^ 19 := by
      rw [Real.sqrt_le_iff]
      constructor <;> norm_num
    linarith
  have hmain := (abs_le.mp (Lib.Numerics.psi_error_bound_094 x1 h11 h19)).1
  linarith
