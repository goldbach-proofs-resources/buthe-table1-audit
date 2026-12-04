import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

/-
  Bounds for `x - θ(x)` on `[10^12, 10^19]`:
  `0 ≤ x - θ(x) ≤ 2√x`.

  The only outside input is the frozen numeric Chebyshev psi error bound
  `psi_error_bound_094`, the prime-power (`Costa–Pereira`) relations
  between `ψ` and `θ` being taken from `Mathlib.NumberTheory.Chebyshev`.
-/

open Lib.Numerics


namespace ThetaBound

/-- For `x ≥ 10^12` and `n ≤ 7`, `11 < x^(1/n)` (the worst case is `x^(1/7) ≥ 10^(12/7) > 11`). -/
lemma eleven_lt_rpow {x : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x) {n : ℕ} (hn : 0 < n)
    (hn7 : n ≤ 7) : (11 : ℝ) < x ^ ((n : ℝ)⁻¹) := by
  have hx0 : (0 : ℝ) < x := lt_of_lt_of_le (by norm_num) hx
  have hx1 : (1 : ℝ) ≤ x := le_trans (by norm_num) hx
  have hpow : (11 : ℝ) ^ 7 < x := by
    have h1 : (11 : ℝ) ^ 7 < (10 : ℝ) ^ (12 : ℕ) := by norm_num
    linarith
  have h7 : (11 : ℝ) < x ^ ((7 : ℝ)⁻¹) := by
    have h7' : (11 : ℝ) ^ 7 < (x ^ ((7 : ℝ)⁻¹)) ^ 7 := by
      have hcube7 : (x ^ ((7 : ℝ)⁻¹)) ^ 7 = x :=
        Real.rpow_inv_natCast_pow (le_of_lt hx0) (by norm_num : (7 : ℕ) ≠ 0)
      rw [hcube7]
      exact hpow
    exact (pow_lt_pow_iff_left₀ (by norm_num : (0 : ℝ) ≤ 11)
      (Real.rpow_nonneg (le_of_lt hx0) _) (by norm_num : (7 : ℕ) ≠ 0)).1 h7'
  have hle : ((7 : ℝ)⁻¹) ≤ ((n : ℝ)⁻¹) := by
    have h := one_div_le_one_div_of_le (a := (n : ℝ)) (b := (7 : ℝ))
      (by exact_mod_cast hn) (by exact_mod_cast hn7)
    simpa [one_div] using h
  exact h7.trans_le (Real.rpow_le_rpow_of_exponent_le hx1 hle)

/-- For `x ≤ 10^19` and `n ≥ 1`, `x^(1/n) ≤ 10^19`. -/
lemma rpow_le_ten_nineteen {x : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x)
    (h19 : x ≤ (10 : ℝ) ^ (19 : ℕ)) {n : ℕ} (hn : 0 < n) :
    x ^ ((n : ℝ)⁻¹) ≤ (10 : ℝ) ^ (19 : ℕ) := by
  have hx1 : (1 : ℝ) ≤ x := le_trans (by norm_num) hx
  have hle : ((n : ℝ)⁻¹) ≤ 1 :=
    inv_le_one_of_one_le₀ (by exact_mod_cast hn : (1 : ℝ) ≤ (n : ℝ))
  calc x ^ ((n : ℝ)⁻¹) ≤ x ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_le hx1 hle
    _ = x := Real.rpow_one x
    _ ≤ (10 : ℝ) ^ (19 : ℕ) := h19

/-- The single numeric crux: `x^(1/3) ≤ √x/100` for `x ≥ 10^12`. -/
lemma rpow_third_le {x : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x) :
    x ^ ((3 : ℝ)⁻¹) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
  have hx0 : (0 : ℝ) < x := lt_of_lt_of_le (by norm_num) hx
  have hsq : (Real.sqrt x) ^ 2 = x := Real.sq_sqrt (le_of_lt hx0)
  have h1e6 : (10 : ℝ) ^ 6 ≤ Real.sqrt x := by
    rw [Real.le_sqrt (by norm_num : (0 : ℝ) ≤ (10 : ℝ) ^ 6) (by positivity)]
    norm_num at hx ⊢
    linarith
  have hcube : (x ^ ((3 : ℝ)⁻¹)) ^ 3 = x :=
    Real.rpow_inv_natCast_pow (le_of_lt hx0) (by norm_num : (3 : ℕ) ≠ 0)
  have hsq3 : (Real.sqrt x) ^ 3 = x * Real.sqrt x := by
    rw [show (3 : ℕ) = 2 + 1 by norm_num, pow_add, pow_one, hsq]
  have hkey : (x ^ ((3 : ℝ)⁻¹)) ^ 3 ≤ ((1 / 100 : ℝ) * Real.sqrt x) ^ 3 := by
    rw [hcube, mul_pow, hsq3]
    have hprod : (0 : ℝ) ≤ x * (Real.sqrt x - (10 : ℝ) ^ 6) := by
      apply mul_nonneg (le_of_lt hx0)
      linarith
    have hc : ((1 / 100 : ℝ)) ^ 3 = 1 / 1000000 := by norm_num
    rw [hc]
    nlinarith [hprod]
  exact (pow_le_pow_iff_left₀ (Real.rpow_nonneg (le_of_lt hx0) _)
    (mul_nonneg (by norm_num) (Real.sqrt_nonneg x)) (by norm_num : (3 : ℕ) ≠ 0)).mp hkey

/-- Every power `x^a` with `a ≤ 1/3` is at most `√x/100` for `x ≥ 10^12`. -/
lemma rpow_le_hundredth_sqrt {x a : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x)
    (ha : a ≤ (3 : ℝ)⁻¹) : x ^ a ≤ (1 / 100 : ℝ) * Real.sqrt x := by
  have hx1 : (1 : ℝ) ≤ x := le_trans (by norm_num) hx
  calc x ^ a ≤ x ^ ((3 : ℝ)⁻¹) := Real.rpow_le_rpow_of_exponent_le hx1 ha
    _ ≤ (1 / 100 : ℝ) * Real.sqrt x := rpow_third_le hx

lemma sqrt_rpow_two_inv {x : ℝ} (hx : 0 ≤ x) :
    Real.sqrt (x ^ ((2 : ℝ)⁻¹)) = x ^ ((4 : ℝ)⁻¹) := by
  rw [Real.sqrt_eq_rpow, ← Real.rpow_mul hx]
  congr 1
  norm_num

lemma sqrt_rpow_three_inv {x : ℝ} (hx : 0 ≤ x) :
    Real.sqrt (x ^ ((3 : ℝ)⁻¹)) = x ^ ((6 : ℝ)⁻¹) := by
  rw [Real.sqrt_eq_rpow, ← Real.rpow_mul hx]
  congr 1
  norm_num

lemma sqrt_rpow_five_inv {x : ℝ} (hx : 0 ≤ x) :
    Real.sqrt (x ^ ((5 : ℝ)⁻¹)) = x ^ ((10 : ℝ)⁻¹) := by
  rw [Real.sqrt_eq_rpow, ← Real.rpow_mul hx]
  congr 1
  norm_num

/-- Upper-bound arithmetic: the three correction terms fit into `0.06 √x`. -/
lemma key_upper {x : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x) :
    x ^ ((3 : ℝ)⁻¹) + x ^ ((5 : ℝ)⁻¹) +
        0.94 * (Real.sqrt (x ^ ((2 : ℝ)⁻¹)) + Real.sqrt (x ^ ((3 : ℝ)⁻¹)) +
          Real.sqrt (x ^ ((5 : ℝ)⁻¹))) ≤
      0.06 * Real.sqrt x := by
  have hx0 : (0 : ℝ) ≤ x := le_trans (by norm_num) hx
  have h3 : x ^ ((3 : ℝ)⁻¹) ≤ (1 / 100 : ℝ) * Real.sqrt x :=
    rpow_le_hundredth_sqrt hx (le_refl _)
  have h5 : x ^ ((5 : ℝ)⁻¹) ≤ (1 / 100 : ℝ) * Real.sqrt x :=
    rpow_le_hundredth_sqrt hx (by norm_num : ((5 : ℝ)⁻¹) ≤ ((3 : ℝ)⁻¹))
  have hb2 : Real.sqrt (x ^ ((2 : ℝ)⁻¹)) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
    rw [sqrt_rpow_two_inv hx0]
    exact rpow_le_hundredth_sqrt hx (by norm_num)
  have hb3 : Real.sqrt (x ^ ((3 : ℝ)⁻¹)) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
    rw [sqrt_rpow_three_inv hx0]
    exact rpow_le_hundredth_sqrt hx (by norm_num)
  have hb5 : Real.sqrt (x ^ ((5 : ℝ)⁻¹)) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
    rw [sqrt_rpow_five_inv hx0]
    exact rpow_le_hundredth_sqrt hx (by norm_num)
  linarith [Real.sqrt_nonneg x]

/-- Lower-bound arithmetic: `0.94 (√(√x) + √(x^(1/3))) ≤ 0.06 √x`. -/
lemma key_lower {x : ℝ} (hx : (10 : ℝ) ^ (12 : ℕ) ≤ x) :
    0.94 * (Real.sqrt (x ^ ((2 : ℝ)⁻¹)) + Real.sqrt (x ^ ((3 : ℝ)⁻¹))) ≤
      0.06 * Real.sqrt x := by
  have hx0 : (0 : ℝ) ≤ x := le_trans (by norm_num) hx
  have hb2 : Real.sqrt (x ^ ((2 : ℝ)⁻¹)) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
    rw [sqrt_rpow_two_inv hx0]
    exact rpow_le_hundredth_sqrt hx (by norm_num)
  have hb3 : Real.sqrt (x ^ ((3 : ℝ)⁻¹)) ≤ (1 / 100 : ℝ) * Real.sqrt x := by
    rw [sqrt_rpow_three_inv hx0]
    exact rpow_le_hundredth_sqrt hx (by norm_num)
  linarith [Real.sqrt_nonneg x]

end ThetaBound

theorem Conjectures.Cuts.Task4852f9188fd05dfe6564b445 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) →
      (0 : ℝ) ≤ x1 - Chebyshev.theta x1 ∧ x1 - Chebyshev.theta x1 ≤ (2 : ℝ) * √x1 := by
  intro x1 h12 h19
  have hx0 : (0 : ℝ) < x1 := lt_of_lt_of_le (by norm_num) h12
  have hx11 : (11 : ℝ) < x1 := by
    have h1 : (11 : ℝ) < (10 : ℝ) ^ (12 : ℕ) := by norm_num
    linarith
  have hψx := psi_error_bound_094 x1 hx11 h19
  have hψxu : Chebyshev.psi x1 ≤ x1 + 0.94 * Real.sqrt x1 := by
    linarith [(abs_le.mp hψx).2]
  have hψ2 := psi_error_bound_094 (x1 ^ ((2 : ℝ)⁻¹))
    (ThetaBound.eleven_lt_rpow h12 (n := 2) (by norm_num) (by norm_num))
    (ThetaBound.rpow_le_ten_nineteen h12 h19 (n := 2) (by norm_num))
  have hψ3 := psi_error_bound_094 (x1 ^ ((3 : ℝ)⁻¹))
    (ThetaBound.eleven_lt_rpow h12 (n := 3) (by norm_num) (by norm_num))
    (ThetaBound.rpow_le_ten_nineteen h12 h19 (n := 3) (by norm_num))
  have hψ5 := psi_error_bound_094 (x1 ^ ((5 : ℝ)⁻¹))
    (ThetaBound.eleven_lt_rpow h12 (n := 5) (by norm_num) (by norm_num))
    (ThetaBound.rpow_le_ten_nineteen h12 h19 (n := 5) (by norm_num))
  have ha2 : x1 ^ ((2 : ℝ)⁻¹) = Real.sqrt x1 := by
    rw [Real.sqrt_eq_rpow]
    norm_num
  constructor
  · -- `0 ≤ x - θ`
    have hcp := Chebyshev.psi_sub_theta_ge_psi_add_psi_add_psi (le_of_lt hx0)
    have hψ2l : x1 ^ ((2 : ℝ)⁻¹) - 0.94 * Real.sqrt (x1 ^ ((2 : ℝ)⁻¹)) ≤
        Chebyshev.psi (x1 ^ ((2 : ℝ)⁻¹)) := by
      linarith [(abs_le.mp hψ2).1]
    have hψ3l : x1 ^ ((3 : ℝ)⁻¹) - 0.94 * Real.sqrt (x1 ^ ((3 : ℝ)⁻¹)) ≤
        Chebyshev.psi (x1 ^ ((3 : ℝ)⁻¹)) := by
      linarith [(abs_le.mp hψ3).1]
    have h7 : (0 : ℝ) ≤ Chebyshev.psi (x1 ^ ((7 : ℝ)⁻¹)) := Chebyshev.psi_nonneg _
    have h3nn : (0 : ℝ) ≤ x1 ^ ((3 : ℝ)⁻¹) := Real.rpow_nonneg (le_of_lt hx0) _
    have hkey := ThetaBound.key_lower h12
    linarith [hcp, hψxu, hψ2l, hψ3l, h7, h3nn, hkey, ha2]
  · -- `x - θ ≤ 2√x`
    have hψxl : x1 - 0.94 * Real.sqrt x1 ≤ Chebyshev.psi x1 := by
      linarith [(abs_le.mp hψx).1]
    have hcp := Chebyshev.psi_sub_theta_le_psi_add_psi_add_psi x1
    have hψ2u : Chebyshev.psi (x1 ^ ((2 : ℝ)⁻¹)) ≤
        x1 ^ ((2 : ℝ)⁻¹) + 0.94 * Real.sqrt (x1 ^ ((2 : ℝ)⁻¹)) := by
      linarith [(abs_le.mp hψ2).2]
    have hψ3u : Chebyshev.psi (x1 ^ ((3 : ℝ)⁻¹)) ≤
        x1 ^ ((3 : ℝ)⁻¹) + 0.94 * Real.sqrt (x1 ^ ((3 : ℝ)⁻¹)) := by
      linarith [(abs_le.mp hψ3).2]
    have hψ5u : Chebyshev.psi (x1 ^ ((5 : ℝ)⁻¹)) ≤
        x1 ^ ((5 : ℝ)⁻¹) + 0.94 * Real.sqrt (x1 ^ ((5 : ℝ)⁻¹)) := by
      linarith [(abs_le.mp hψ5).2]
    have hkey := ThetaBound.key_upper h12
    linarith [hcp, hψxl, hψ2u, hψ3u, hψ5u, hkey, ha2]
