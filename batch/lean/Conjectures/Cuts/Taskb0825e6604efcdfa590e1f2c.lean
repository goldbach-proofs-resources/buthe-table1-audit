import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Taskb0825e6604efcdfa590e1f2c : (∀ (x1 : ℝ), (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → (10 : ℝ) ^ (12 : ℕ) < x1 → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 ∧ (0 : ℝ) ≤ x1) := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (10 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  constructor
  · exact Lib.Numerics.psi_error_bound_094 x1 h11 h19
  · linarith
