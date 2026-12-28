import Mathlib.NumberTheory.Chebyshev
import Mathlib.Data.Nat.Totient
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic

import Conjectures.Goldbach.FinitePhaseAbelTwoRanges

namespace FixedApAudit.Tail

open Finset ArithmeticFunction

noncomputable def D (q a n : ℕ) : ℝ :=
  (∑ k ∈ (range (n+1)).filter (fun k => k % q = a % q), vonMangoldt k)
    - (n:ℝ)/q.totient

abbrev T : ℕ := 8000000000
abbrev N : ℕ := 4000000000000000000

lemma log_T : Real.log (T:ℝ) ≤ 23 := by
  rw [show (T:ℝ) = 2^3 * 10^9 by norm_num [T], Real.log_mul (by norm_num) (by norm_num),
    Real.log_pow, Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_lt_d9, Real.log_five_lt_d9]

abbrev M : ℕ := 4500000000000000

abbrev U : ℕ := 300000000000000000

lemma log_U : 40 ≤ Real.log (U:ℝ) := by
  rw [show (U:ℝ) = 3*10^17 by norm_num [U],
    Real.log_mul (by norm_num) (by norm_num), Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_gt_d9, Real.log_three_gt_d9, Real.log_five_gt_d9]

lemma log_M : 36 ≤ Real.log (M:ℝ) := by
  rw [show (M:ℝ) = (3^2*5)*10^14 by norm_num [M],
    Real.log_mul (by norm_num) (by norm_num), Real.log_mul (by norm_num) (by norm_num),
    Real.log_pow, Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_gt_d9, Real.log_three_gt_d9, Real.log_five_gt_d9]

lemma log_N : 42 ≤ Real.log (N:ℝ) := by
  rw [show (N:ℝ) = 2^2*10^18 by norm_num [N],
    Real.log_mul (by norm_num) (by norm_num), Real.log_pow, Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_gt_d9, Real.log_five_gt_d9]

lemma segment {f : ℕ → ℝ} {l u : ℕ} {c : ℝ} (hc : 0 ≤ c)
    (hf : ∀ m ∈ Ico l u, f m ≤ c*m) :
    (∑ m ∈ Ico l u, f m) ≤ c*((u:ℝ)^2/2) := by
  have hsum (n : ℕ) : (∑ m ∈ range n, (m:ℝ)) ≤ (n:ℝ)^2/2 := by
    induction n with
    | zero => simp
    | succ n ih => rw [sum_range_succ, Nat.cast_succ]; linarith
  refine (sum_le_sum hf).trans ?_
  rw [← mul_sum]
  apply mul_le_mul_of_nonneg_left _ hc
  apply le_trans _ (hsum u)
  exact sum_le_sum_of_subset_of_nonneg (fun _ h => mem_range.mpr (mem_Ico.mp h).2)
    (fun _ _ _ => by positivity)

lemma paired {x y u v e : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) (hu : 0 ≤ u)
    (huv : u ≤ v) (he : 0 ≤ e) (hy : y ≤ u+v+e) :
    |x-u| + |y-v| ≤ u+v+2*e := by
  rcases le_total x u with h | h <;> rcases le_total y v with j | j
  · rw [abs_of_nonpos (sub_nonpos.mpr h), abs_of_nonpos (sub_nonpos.mpr j)]
    linarith
  · rw [abs_of_nonpos (sub_nonpos.mpr h), abs_of_nonneg (sub_nonneg.mpr j)]
    linarith
  · rw [abs_of_nonneg (sub_nonneg.mpr h), abs_of_nonpos (sub_nonpos.mpr j)]
    linarith
  · rw [abs_of_nonneg (sub_nonneg.mpr h), abs_of_nonneg (sub_nonneg.mpr j)]
    linarith

/-- Reflect the prefix at k−1. Only an upper bound at k is needed. -/
theorem mirror_prefix {k : ℕ} {g : ℕ → ℝ} {c δ : ℝ} (hg : Monotone g)
    (h0 : ∀ m, 0 ≤ g m) (hc : 0 ≤ c) (hδ : 0 ≤ δ) (hk : g k ≤ k*c+δ) :
    2 * (∑ m ∈ range k, |g m - m*c|) ≤ k*(((k:ℝ)+1)*c + 2*δ) := by
  let f (i : ℕ) := |g i - i*c|
  have step (i j : ℕ) (hij : i ≤ j) (he : i + j + 1 = k) :
      f i + f j ≤ ((k:ℝ)+1)*c + 2*δ := by
    have hcast : (i:ℝ)+j+1 = k := by exact_mod_cast he
    have heq : (k:ℝ)*c = i*c+j*c+c := by rw [← hcast]; ring
    have hp := paired (h0 i) (hg hij) (by positivity : 0 ≤ (i:ℝ)*c)
      (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr hij) hc)
      (add_nonneg hc hδ) (by linarith [hg (show j ≤ k by omega)])
    exact hp.trans_eq (by linarith)
  calc
    _ = ∑ i ∈ range k, (f i + f (k-1-i)) := by
      rw [sum_add_distrib, sum_range_reflect f k, two_mul]
    _ ≤ ∑ _ ∈ range k, (((k:ℝ)+1)*c + 2*δ) := by
      apply sum_le_sum
      intro i hi
      have hi' := mem_range.mp hi
      rcases le_total i (k-1-i) with h | h
      · exact step i _ h (by omega)
      · rw [add_comm]; exact step _ _ h (by omega)
    _ = _ := by rw [sum_const, card_range, nsmul_eq_mul]

end FixedApAudit.Tail
#print axioms FixedApAudit.Tail.mirror_prefix
