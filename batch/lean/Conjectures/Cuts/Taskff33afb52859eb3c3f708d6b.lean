import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Taskff33afb52859eb3c3f708d6b : (∀ (x1 : ℝ), (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ ((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ) → (10 : ℝ) ^ (15 : ℕ) < x1 → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1) := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (10 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : (((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (Lib.Numerics.psi_error_bound_094 x1 h11 h19)).1
