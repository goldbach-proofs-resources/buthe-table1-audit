import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Taskbf99458b63cd7d88a67f5614 : (∀ (x1 : ℝ), (5 : ℝ) * (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (75 : ℝ) * (10 : ℝ) ^ (13 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((5 : ℝ) * (10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((75 : ℝ) * (10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (Lib.Numerics.psi_error_bound_094 x1 h11 h19)).2
