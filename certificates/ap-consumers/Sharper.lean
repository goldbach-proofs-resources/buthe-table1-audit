import CollarPhase

/-!
Use the six intervals of collar_sum with separate cutoffs for the major phase
and the tail integral. Both conclusions are unchanged.
-/
namespace FixedApAudit.Tail
open Finset ArithmeticFunction

abbrev PA : ℕ := 138000000000000000
abbrev RB : ℕ := 269000000000000000

lemma sum_PA {q a n : ℕ} (hq : 3 ≤ q) (hu : q ≤ 105) (hc : a.Coprime q) (hn : N ≤ n)
    (h : ∀ m : ℕ, PA ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    (∑ m ∈ Ico 0 n, |D q a m|) ≤ (n:ℝ)^2/2/(840*34) := by
  apply (collar_sum hq hu hc (by decide) (by decide) hn h).trans
  have hn' : (4000000000000000000:ℝ)^2 ≤ (n:ℝ)^2 := by
    gcongr
    exact_mod_cast hn
  norm_num [PA,U]
  linarith

lemma sum_RB {q a n : ℕ} (hq : 3 ≤ q) (hu : q ≤ 105) (hc : a.Coprime q) (hn : N ≤ n)
    (h : ∀ m : ℕ, RB ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    (∑ m ∈ Ico T n, |D q a m|) ≤ (n:ℝ)^2/2/(840*Real.log (T:ℝ)) := by
  have hlog := Real.log_pos (show (1:ℝ) < T by norm_num [T])
  apply le_trans (b := (n:ℝ)^2/2/(840*23)) _ (div_le_div_of_nonneg_left (by positivity)
    (by positivity) (mul_le_mul_of_nonneg_left log_T (by norm_num)))
  apply le_trans _ ((collar_sum hq hu hc (by decide) (by decide) hn h).trans (c := (n:ℝ)^2/2/(840*23)) ?_)
  · exact sum_le_sum_of_subset_of_nonneg
      (fun _ hx => mem_Ico.mpr ⟨Nat.zero_le _, (mem_Ico.mp hx).2⟩) (fun _ _ _ => abs_nonneg _)
  · have hn' : (4000000000000000000:ℝ)^2 ≤ (n:ℝ)^2 := by
      gcongr
      exact_mod_cast hn
    norm_num [RB,U]
    linarith

/-- Stronger major-phase inequality with arbitrary frequency. -/
theorem sharp_phase
    (h : ∀ q a m : ℕ, 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q →
      PA ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    let E := fun x : ℝ => Complex.exp (((2*Real.pi*x:ℝ):ℂ)*Complex.I)
    ∀ (q a n : ℕ) (β : ℝ), 3≤q → q≤105 → a<q → Nat.Coprime a q → N ≤ n →
    ‖∑ k ∈ Finset.Icc 1 n, (((if k%q=a then ArithmeticFunction.vonMangoldt k else 0)
      - 1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤
       (n:ℝ)/35280 + Real.pi * |β| * (n:ℝ)^2/(840*34) := by
  intro E q a n β hq hu ha hc hn
  have hp : 0 < q := by omega
  have hs := sum_PA hq hu hc hn (h q a · hq hu ha hc ·)
  have last : |D q a n| ≤ (n:ℝ)/35280 := by
    have hlog : 42 ≤ Real.log (n:ℝ) :=
      log_N.trans (Real.log_le_log (by norm_num [N]) (by exact_mod_cast hn))
    exact (h q a n hq hu ha hc ((show PA ≤ N by decide).trans hn)).trans
      (div_le_div_of_nonneg_left (by positivity) (by norm_num) (by linarith))
  have h := Conjectures.Goldbach.FinitePhaseAbelTwoRanges q a n 0 β hp (Nat.zero_le n)
  change ‖∑ k ∈ Icc 1 n, (((if k%q=a%q then vonMangoldt k else 0)
      - 1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤
      |D q a n| + 2*Real.pi*|β| * (∑ m ∈ Ico 0 0, |D q a m|)
      + 2*Real.pi*|β| * (∑ m ∈ Ico 0 n, |D q a m|) at h
  rw [Ico_self, sum_empty, mul_zero, add_zero, Nat.mod_eq_of_lt ha] at h
  apply h.trans
  refine add_le_add last ?_
  exact (mul_le_mul_of_nonneg_left hs (show 0 ≤ 2*Real.pi*|β| by positivity)).trans_eq (by ring)


theorem sharp_three_ranges
    (h : ∀ q a m : ℕ, 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q →
      138000000000000000 ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    let E := fun x : ℝ => Complex.exp (((2*Real.pi*x:ℝ):ℂ)*Complex.I);
    ∀ (q a n : ℕ) (β : ℝ), 3≤q → q≤105 → a<q → Nat.Coprime a q → 4000000000000000000≤n → |β|≤105/(n:ℝ) → ‖∑ k ∈ Finset.Icc 1 n, (((if k%q=a then ArithmeticFunction.vonMangoldt k else 0) - 1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤ (n:ℝ)*(1/(10^9:ℝ)+1/(840*42)) + Real.pi * |β| * (n:ℝ)^2/(840*34) := by
  intro E q a n β hq hu ha hc hn _
  exact (sharp_phase h q a n β hq hu ha hc hn).trans
    (add_le_add (by linarith [Nat.cast_nonneg (α := ℝ) n]) le_rfl)

theorem sharp_tail_cost
    (h : ∀ q a m : ℕ, 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q →
      269000000000000000 ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    let D := fun (q a n : ℕ) => (∑ k ∈ (Finset.range (n+1)).filter (fun k => k%q=a%q), ArithmeticFunction.vonMangoldt k) - (n:ℝ)/(Nat.totient q:ℝ);
    let J := fun (q a l u : ℕ) (β : ℝ) => 2 * Real.pi * |β| * (∑ m ∈ Finset.Ico l u, |D q a m|);
    let T : ℕ := 8000000000;
    ∀ (q a n : ℕ) (β : ℝ), 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q → 4000000000000000000 ≤ n → |β| ≤ 105/((q:ℝ)*n) → |D q a n| + J q a T n β ≤ (n:ℝ)/(840*Real.log n) + 105*Real.pi*n/(840*(q:ℝ)*Real.log T) := by
  intro d j t q a n β hq hq' ha hc hn hβ
  apply add_le_add (h q a n hq hq' ha hc ((show RB ≤ N by decide).trans hn))
  have hq'0 : (0:ℝ) < q := by exact_mod_cast (show 0 < q by omega)
  have hn'0 : (0:ℝ) < n := by exact_mod_cast (show 0 < n by omega)
  have hsum := sum_RB hq hq' hc hn (h q a · hq hq' ha hc ·)
  have hlog := Real.log_pos (show (1:ℝ) < T by norm_num [T])
  change 2 * Real.pi * |β| * (∑ m ∈ Ico T n, |D q a m|) ≤ 105*Real.pi*n/(840*(q:ℝ)*Real.log T)
  calc
    _ ≤ 2 * Real.pi * (105/((q:ℝ)*n)) * ((n:ℝ)^2/2/(840*Real.log T)) :=
      mul_le_mul (mul_le_mul_of_nonneg_left hβ (by positivity)) hsum
        (sum_nonneg fun _ _ => abs_nonneg _) (by positivity)
    _ = _ := by field_simp

end FixedApAudit.Tail

#print axioms FixedApAudit.Tail.sharp_phase
#print axioms FixedApAudit.Tail.sharp_three_ranges
#print axioms FixedApAudit.Tail.sharp_tail_cost
