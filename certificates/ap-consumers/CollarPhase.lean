import Progression
import MirrorCutoffs

/-!
The early estimate comes from the same pinned rows as FixedApThetaHalfBudget,
priced for a smaller cutoff. The middle range reuses FixedApAudit.tighter.
Keep both endpoints in the last two sums to avoid paying for their prefixes.
-/
namespace FixedApAudit.Tail
open Finset ArithmeticFunction

private abbrev EARLY : ℕ := 1700000000000000
private abbrev LATE : ℕ := 2000000000000000000

lemma under_theta {m : ℕ} (hm : m ≤ U) : (m:ℝ) < Real.exp (Real.exp (19/5)) := by
  have hb : Real.log 42 < 19/5 := by
    apply lt_of_le_of_lt (b := Real.log (2^3*3^3/5)) (Real.log_le_log (by norm_num) (by norm_num))
    rw [Real.log_div (by norm_num) (by norm_num), Real.log_mul (by norm_num) (by norm_num),
      Real.log_pow, Real.log_pow]
    norm_num
    linarith [Real.log_two_lt_d9, Real.log_three_lt_d9, Real.log_five_gt_d9]
  apply lt_of_le_of_lt (show (m:ℝ) ≤ U by exact_mod_cast hm)
  apply (Real.log_lt_iff_lt_exp (by norm_num [U] : 0 < (U:ℝ))).mp
  apply lt_trans _ ((Real.log_lt_iff_lt_exp (by norm_num : (0:ℝ)<42)).mp hb)
  rw [show (U:ℝ) = 3*10^17 by norm_num [U], Real.log_mul (by norm_num) (by norm_num),
    Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_lt_d9, Real.log_three_lt_d9, Real.log_five_lt_d9]

lemma log_late : 42 ≤ Real.log (LATE:ℝ) := by
  rw [show (LATE:ℝ) = 2*10^18 by norm_num [LATE], Real.log_mul (by norm_num) (by norm_num),
    Real.log_pow, Real.log_ten_eq]
  norm_num
  linarith [Real.log_two_gt_d9, Real.log_five_gt_d9]

private lemma reflected {q a : ℕ} (hq : 3 ≤ q) (hu : q ≤ 105) (hc : a.Coprime q) :
    2 * (∑ m ∈ Ico 0 EARLY, |D q a m|) ≤ 57/100 * (EARLY:ℝ)^2 := by
  let g (m : ℕ) := ∑ i ∈ (range (m+1)).filter (fun i => i%q = a%q), vonMangoldt i
  have hg : Monotone g := by
    intro i j h
    exact sum_le_sum_of_subset_of_nonneg
      (filter_subset_filter _ (range_mono (Nat.succ_le_succ h))) (fun _ _ _ => vonMangoldt_nonneg)
  have h0 (m : ℕ) : 0 ≤ g m := sum_nonneg (fun _ _ => vonMangoldt_nonneg)
  have hφ : 1/(q.totient:ℝ) ≤ 1/2 := by
    have hp := Nat.totient_pos.mpr (show 0 < q by omega)
    have hd : q.totient ≠ 1 := fun he => by have := Nat.totient_eq_one_iff.mp he; omega
    exact one_div_le_one_div_of_le (by norm_num) (by exact_mod_cast (show 2 ≤ q.totient by omega))
  have h := FixedApAudit.Early.coarse q a EARLY (by omega) hu hc le_rfl (under_theta (by decide))
  have he : g EARLY ≤ (EARLY:ℝ)*(1/(q.totient:ℝ))+3/100*EARLY := by
    rw [mul_one_div, add_comm]
    exact sub_le_iff_le_add.mp (abs_le.mp h).2
  have x := mirror_prefix hg h0 (by positivity) (by positivity) he
  simp only [mul_one_div] at x
  rw [← range_eq_Ico]
  apply x.trans
  have hv := mul_le_mul_of_nonneg_left hφ (show 0 ≤ (EARLY:ℝ)+1 by positivity)
  rw [mul_one_div] at hv
  norm_num [EARLY] at hv ⊢
  linarith only [hv]

private lemma slice {q a l u : ℕ} (hlu : l ≤ u) (t : ℝ) (ht : 0 < t)
    (hl : 0 < l) (hlog : t ≤ Real.log (l:ℝ))
    (h : ∀ m : ℕ, l ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    (∑ m ∈ Ico l u, |D q a m|) ≤ ((u:ℝ)^2-(l:ℝ)^2)/(840*t)/2 := by
  have value (n : ℕ) : (∑ m ∈ range n, (m:ℝ)) = (n:ℝ)*((n:ℝ)-1)/2 := by
    induction n with
    | zero => simp
    | succ n ih => rw [sum_range_succ,ih,Nat.cast_succ]; ring
  have hh := sum_range_add_sum_Ico (fun m : ℕ => (m:ℝ)) hlu
  rw [value,value] at hh
  calc
    _ ≤ ∑ m ∈ Ico l u, (m:ℝ)/(840*t) := by
      apply sum_le_sum
      intro m hm
      have hlm := (mem_Ico.mp hm).1
      have ht' := hlog.trans (Real.log_le_log (by exact_mod_cast hl) (by exact_mod_cast hlm : (l:ℝ) ≤ m))
      exact (h m hlm).trans (div_le_div_of_nonneg_left (by positivity) (by positivity)
        (mul_le_mul_of_nonneg_left ht' (by norm_num)))
    _ = (∑ m ∈ Ico l u, (m:ℝ))/(840*t) := by rw [sum_div]
    _ ≤ (((u:ℝ)^2-(l:ℝ)^2)/2)/(840*t) :=
      div_le_div_of_nonneg_right (by linarith only [hh,(Nat.cast_le.mpr hlu : (l:ℝ) ≤ u)]) (by positivity)
    _ = _ := by ring

lemma collar_sum {q a k n : ℕ} (hq : 3 ≤ q) (hu : q ≤ 105) (hc : a.Coprime q)
    (hk : 10^16 ≤ k) (hku : k ≤ U) (hn : N ≤ n)
    (h : ∀ m : ℕ, k ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    (∑ m ∈ Ico 0 n, |D q a m|) ≤
      (57/100*(1700000000000000:ℝ)^2 + 3/100*((10:ℝ)^16)^2 + 4901/1000000*(k:ℝ)^2 +
       (U:ℝ)^2/(840*36) + ((2000000000000000000:ℝ)^2-(U:ℝ)^2)/(840*40) +
       ((n:ℝ)^2-(2000000000000000000:ℝ)^2)/(840*42))/2 := by
  have hln := (show LATE ≤ N by decide).trans hn
  have hul : U ≤ LATE := by decide
  have hun := hul.trans hln
  have hkn := hku.trans hun
  have hten := hk.trans hkn
  have h₁ := reflected hq hu hc
  have h₂ : (∑ m ∈ Ico EARLY (10^16), |D q a m|) ≤ 3/100*(((10^16:ℕ):ℝ)^2/2) := by
    apply segment (by norm_num)
    intro m hm
    exact FixedApAudit.Early.coarse q a m (by omega) hu hc (mem_Ico.mp hm).1
      (under_theta ((mem_Ico.mp hm).2.le.trans (hk.trans hku)))
  have h₃ : (∑ m ∈ Ico (10^16) k, |D q a m|) ≤ 4901/1000000*((k:ℝ)^2/2) := by
    apply segment (by norm_num)
    intro m hm
    exact (FixedApAudit.tighter q a m (by omega) hu hc (mem_Ico.mp hm).1
      (under_theta ((mem_Ico.mp hm).2.le.trans hku))).trans_eq (by ring)
  have h₄ := slice hku 36 (by norm_num) (by omega)
    (log_M.trans (Real.log_le_log (by norm_num [M]) (by exact_mod_cast (show M ≤ 10^16 by decide).trans hk))) h
  have h₅ := slice hul 40 (by norm_num) (by decide) log_U (fun m hm => h m (hku.trans hm))
  have h₆ := slice hln 42 (by norm_num) (by decide) log_late (fun m hm => h m ((hku.trans hul).trans hm))
  rw [← sum_Ico_consecutive _ (Nat.zero_le EARLY) ((show EARLY ≤ 10^16 by decide).trans hten),
      ← sum_Ico_consecutive _ (show EARLY ≤ 10^16 by decide) hten,
      ← sum_Ico_consecutive _ hk hkn, ← sum_Ico_consecutive _ hku hun, ← sum_Ico_consecutive _ hul hln]
  norm_num only [EARLY,LATE,Nat.cast_ofNat,Nat.cast_pow] at h₁ h₂ h₅ h₆
  linarith only [h₁,h₂,h₃,h₄,h₅,h₆,sq_nonneg (k:ℝ)]

end FixedApAudit.Tail
#print axioms FixedApAudit.Tail.collar_sum
