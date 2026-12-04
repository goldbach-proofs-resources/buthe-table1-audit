import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.ApPsiBmor

theorem Conjectures.Cuts.Taskebd65971772cd0960bdbc27c : (∀ (x1 x2 x3 : ℕ), (31 : ℕ) ≤ x1 → x1 ≤ (105 : ℕ) → x2 < x1 → x2.Coprime x1 → (8000000000 : ℕ) ≤ x3 → (10000000000 : ℕ) < x3 → |∑ x10 ∈ Finset.range (x3 + (1 : ℕ)) with x10 % x1 = x2 % x1, ArithmeticFunction.vonMangoldt x10 - ↑x3 / ↑x1.totient| ≤ ↑x3 / ((840 : ℝ) * Real.log ↑x3)) := by
  intro x1 x2 x3 h1 h2 h3 h4 h5 h6
  have h3' : (3 : ℕ) ≤ x1 := by omega
  have hq4 : x1 ≤ 10 ^ 4 := by omega
  have hx' : (8 * 10 ^ 9 : ℝ) ≤ (x3 : ℝ) := by exact_mod_cast h5
  have h := Lib.Numerics.bmobr_thm1_1_blanket x1 x2 (x3 : ℝ) h3' hq4 h4 hx'
  rw [Lib.Numerics.psiAP_nat] at h
  exact le_of_lt h
