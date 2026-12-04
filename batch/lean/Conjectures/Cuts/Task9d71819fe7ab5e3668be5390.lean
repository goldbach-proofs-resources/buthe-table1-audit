import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.ButheTheta

theorem Conjectures.Cuts.Task9d71819fe7ab5e3668be5390 : (∀ (x1 : ℝ), (1427 : ℝ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → 5e-2 * √x1 < x1 - Chebyshev.theta x1 ∧ x1 - Chebyshev.theta x1 ≤ 1.95 * √x1) := by
  intro x1 h1 h2
  exact ⟨(Lib.Numerics.theta_bounds_buthe).2 x1 (by linarith) h2, (Lib.Numerics.theta_bounds_buthe).1 x1 h1 h2⟩
