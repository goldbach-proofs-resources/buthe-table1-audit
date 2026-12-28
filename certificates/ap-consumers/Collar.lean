import CollarPhase

namespace FixedApAudit.Tail
open Finset ArithmeticFunction

abbrev CollarStart : ℕ := 23000000000000000

theorem collar_phase
    (h : ∀ q a m : ℕ, 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q →
      CollarStart ≤ m → |D q a m| ≤ (m:ℝ)/(840*Real.log (m:ℝ))) :
    let E := fun x : ℝ => Complex.exp (((2*Real.pi*x:ℝ):ℂ)*Complex.I)
    ∀ (q a n : ℕ) (β : ℝ), 3≤q → q≤105 → a<q → Nat.Coprime a q → N ≤ n →
    ‖∑ k ∈ Icc 1 n, (((if k%q=a then vonMangoldt k else 0)
      - 1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤
       (n:ℝ)/35280 + Real.pi * |β| * (5/6)*(n:ℝ)^2/(840*34) := by
  intro E q a n β hq hu ha hc hn
  have hp : 0 < q := by omega
  have hs : (∑ m ∈ Ico 0 n, |D q a m|) ≤ (5/6)*(n:ℝ)^2/(2*(840*34)) := by
    apply (collar_sum hq hu hc (by decide) (by decide) hn (h q a · hq hu ha hc ·)).trans
    have hn' : (4000000000000000000:ℝ)^2 ≤ (n:ℝ)^2 := by
      gcongr
      exact_mod_cast hn
    norm_num [U, CollarStart]
    linarith only [hn']
  have last : |D q a n| ≤ (n:ℝ)/35280 := by
    have hlog : 42 ≤ Real.log (n:ℝ) :=
      log_N.trans (Real.log_le_log (by norm_num [N]) (by exact_mod_cast hn))
    exact (h q a n hq hu ha hc ((show CollarStart ≤ N by decide).trans hn)).trans
      (div_le_div_of_nonneg_left (by positivity) (by norm_num) (by linarith))
  have ht := Conjectures.Goldbach.FinitePhaseAbelTwoRanges q a n 0 β hp (Nat.zero_le n)
  change ‖∑ k ∈ Icc 1 n, (((if k%q=a%q then vonMangoldt k else 0)
      - 1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤
      |D q a n| + 2*Real.pi*|β| * (∑ m ∈ Ico 0 0, |D q a m|)
      + 2*Real.pi*|β| * (∑ m ∈ Ico 0 n, |D q a m|) at ht
  rw [Ico_self, sum_empty, mul_zero, add_zero, Nat.mod_eq_of_lt ha] at ht
  apply ht.trans
  refine add_le_add last ?_
  exact (mul_le_mul_of_nonneg_left hs (show 0 ≤ 2*Real.pi*|β| by positivity)).trans_eq (by ring)

end FixedApAudit.Tail
#print axioms FixedApAudit.Tail.collar_phase
