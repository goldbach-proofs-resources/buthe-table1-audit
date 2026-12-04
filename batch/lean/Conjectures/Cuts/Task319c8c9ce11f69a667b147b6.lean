import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task319c8c9ce11f69a667b147b6 : (∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1) := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ (19 : ℕ) := by
    have hB : ((10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ (19 : ℕ) := by norm_num
    linarith
  have hmain := (abs_le.mp (Lib.Numerics.psi_error_bound_094 x1 h11 h19)).2
  linarith
