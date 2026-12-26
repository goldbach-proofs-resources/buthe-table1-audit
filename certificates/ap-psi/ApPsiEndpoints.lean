import Mathlib.NumberTheory.LSeries.PrimesInAP
import Mathlib.Analysis.SpecialFunctions.Log.Monotone
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# Integer checkpoints for the BMOR progression bound

All sums include their right endpoint. An upper bound needs testing at the
initial point and at positive jumps. A lower bound needs testing just BEFORE
positive jumps. Dirichlet's theorem supplies a future jump for every reduced
class, so the latter statement also works on an unbounded interval.

No numerical estimates are imported. The last theorem states exactly which
inequalities remain. The finite-window lemma uses the same rounding direction
as the companion integer scan.
-/

namespace ApPsiEndpoints

open Finset ArithmeticFunction

noncomputable def psi (q a n : ℕ) : ℝ :=
  ∑ k ∈ (range (n + 1)).filter (fun k => k % q = a % q), vonMangoldt k

noncomputable def budget (n : ℕ) : ℝ := (n : ℝ) / (840 * Real.log n)

def Jump (q a k : ℕ) : Prop := k % q = a % q ∧ IsPrimePow k

theorem step_of_not_jump {q a k : ℕ} (h : ¬ Jump q a (k + 1)) :
    psi q a (k + 1) = psi q a k := by
  simp only [psi, sum_filter]
  rw [sum_range_succ]
  split
  · next he =>
      have hz := vonMangoldt_eq_zero_iff.mpr (fun hp => h ⟨he, hp⟩)
      simp [hz]
  · simp

theorem psi_mono (q a : ℕ) : Monotone (psi q a) := by
  intro m n h
  apply sum_le_sum_of_subset_of_nonneg
  · exact filter_subset_filter _ (range_mono (Nat.succ_le_succ h))
  · exact fun _ _ _ => vonMangoldt_nonneg

private theorem exp_le {m : ℕ} (hm : 3 ≤ m) : Real.exp 1 ≤ (m : ℝ) :=
  le_trans (by linarith [Real.exp_one_lt_d9] : Real.exp 1 ≤ 3) (by exact_mod_cast hm)

theorem budget_mono {m n : ℕ} (hm : 3 ≤ m) (hmn : m ≤ n) : budget m ≤ budget n := by
  have hx : (1 : ℝ) < m := by exact_mod_cast (by omega : 1 < m)
  have hy : (1 : ℝ) < n := by exact_mod_cast (by omega : 1 < n)
  have h := Real.log_div_self_antitoneOn (exp_le hm) (exp_le (hm.trans hmn))
    (by exact_mod_cast hmn)
  have hx' := Real.log_pos hx
  have hy' := Real.log_pos hy
  have hm' : (0 : ℝ) < m := by linarith
  have hn' : (0 : ℝ) < n := by linarith
  have h' := (div_le_div_iff₀ hn' hm').mp h
  unfold budget
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  linarith only [h']

theorem lower_mono {q m n : ℕ} (hq : 0 < q) (hφ : q.totient ≤ 840)
    (hm : 3 ≤ m) (hmn : m ≤ n) :
    (m : ℝ) / q.totient - budget m ≤ (n : ℝ) / q.totient - budget n := by
  have hp : (0 : ℝ) < q.totient := by exact_mod_cast Nat.totient_pos.mpr hq
  have hx : (0 : ℝ) < m := by exact_mod_cast (by omega : 0 < m)
  have hl : 1 ≤ Real.log m := (Real.le_log_iff_exp_le hx).mpr (exp_le hm)
  have hφ' : (q.totient : ℝ) ≤ 840 := by exact_mod_cast hφ
  have hmn' : (m : ℝ) ≤ n := by exact_mod_cast hmn
  have hd : (q.totient : ℝ) ≤ 840 * Real.log m := by linarith
  have slope := div_le_div_of_nonneg_left (sub_nonneg.mpr hmn') hp hd
  have hb : budget n ≤ (n : ℝ) / (840 * Real.log m) :=
    div_le_div_of_nonneg_left (by positivity) (hp.trans_le hd)
      (mul_le_mul_of_nonneg_left (Real.log_le_log hx hmn') (by norm_num))
  rw [sub_div, sub_div] at slope
  unfold budget at *
  linarith only [slope, hb]

/-- Independent lower/upper checkpoint rules for any nondecreasing envelopes. -/
theorem checkpoints_iff {q a T : ℕ} (hq : 0 < q) (ha : a.Coprime q)
    {lo hi : ℕ → ℝ}
    (hlo : ∀ m n, T ≤ m → m ≤ n → lo m ≤ lo n)
    (hhi : ∀ m n, T ≤ m → m ≤ n → hi m ≤ hi n) :
    (∀ n, T ≤ n → lo n ≤ psi q a n ∧ psi q a n ≤ hi n) ↔
    (psi q a T ≤ hi T ∧
     (∀ n, T < n → Jump q a n → psi q a n ≤ hi n) ∧
     (∀ n, T ≤ n → Jump q a (n+1) → lo n ≤ psi q a n)) := by
  constructor
  · intro h
    exact ⟨(h T le_rfl).2, fun n hn _ => (h n hn.le).2, fun n hn _ => (h n hn).1⟩
  rintro ⟨base, above, below⟩ n hn
  constructor
  · obtain ⟨p, hpn, hp, hpa⟩ := Nat.forall_exists_prime_gt_and_modEq n hq.ne' ha
    have endpt : lo (p-1) ≤ psi q a (p-1) := by
      apply below _ (by omega)
      rw [Nat.sub_add_cancel (by omega : 1 ≤ p)]
      exact ⟨hpa, hp.isPrimePow⟩
    refine Nat.decreasingInduction' (motive := fun k => lo k ≤ psi q a k) ?_
      (by omega : n ≤ p-1) endpt
    intro k _ hnk ih
    have hk := hn.trans hnk
    by_cases hit : Jump q a (k+1)
    · exact below k hk hit
    · rw [← step_of_not_jump hit]
      exact (hlo k _ hk (Nat.le_succ _)).trans ih
  · induction n, hn using Nat.le_induction with
    | base => exact base
    | succ k hk ih =>
      by_cases hit : Jump q a (k+1)
      · exact above _ (by omega) hit
      · rw [step_of_not_jump hit]
        exact ih.trans (hhi k _ hk (Nat.le_succ _))

/-- A window can be certified by bounding just its two inclusive endpoint sums.
The choice 24 is a rational upper bound on log n for n ≤ 10^10. -/
theorem window {q a l u n : ℕ} (hl : 8000000000 ≤ l) (hu : u ≤ 10^10)
    (hln : l ≤ n) (hnu : n ≤ u)
    (below : (u : ℝ) / q.totient ≤ psi q a l + (l : ℝ) / 20160)
    (above : psi q a u ≤ (l : ℝ) / q.totient + (l : ℝ) / 20160) :
    |psi q a n - (n : ℝ) / q.totient| ≤ budget n := by
  have hn : (1 : ℝ) < n := by exact_mod_cast (by omega : 1 < n)
  have hlog : Real.log n ≤ 24 := by
    have h : (n : ℝ) ≤ (10 : ℝ)^10 := by exact_mod_cast hnu.trans hu
    apply (Real.log_le_log (by linarith) h).trans
    rw [Real.log_pow, Real.log_ten_eq]
    norm_num
    linarith [Real.log_two_lt_d9, Real.log_five_lt_d9]
  have hln' : (l : ℝ) ≤ n := by exact_mod_cast hln
  have hnu' : (n : ℝ) ≤ u := by exact_mod_cast hnu
  have hb : (l : ℝ) / 20160 ≤ budget n := by
    have := Real.log_pos hn
    exact (div_le_div_of_nonneg_right hln' (by norm_num)).trans
      (div_le_div_of_nonneg_left (by positivity) (by positivity) (by linarith))
  have hleft := div_le_div_of_nonneg_right hln' (Nat.cast_nonneg (α := ℝ) q.totient)
  have hright := div_le_div_of_nonneg_right hnu' (Nat.cast_nonneg (α := ℝ) q.totient)
  rw [abs_le]
  constructor
  · linarith only [below, hb, hright, psi_mono q a hln]
  · linarith only [above, hb, hleft, psi_mono q a hnu]

/-- Upper tests at twice an odd modulus follow from tests at its odd divisor. -/
def UpperSource (q : ℕ) : Prop := ¬ ∃ d : ℕ, Odd d ∧ q = 2*d

/-- Lower tests at a small odd modulus follow from its unique reduced odd lift. -/
def LowerSource (q : ℕ) : Prop := Odd q → 105 < 2*q

def Focused (T : ℕ) : Prop :=
  ∀ q a : ℕ, 3 ≤ q → q ≤ 105 → a < q → a.Coprime q →
    (UpperSource q →
      psi q a T ≤ (T : ℝ) / q.totient + budget T ∧
      ∀ n : ℕ, T < n → Jump q a n → psi q a n ≤ (n : ℝ) / q.totient + budget n) ∧
    (LowerSource q →
      ∀ n : ℕ, T ≤ n → Jump q a (n+1) → (n : ℝ) / q.totient - budget n ≤ psi q a n)

private theorem doubled_le {q a b : ℕ} (h : b % q = a % q) (n : ℕ) :
    psi (2*q) b n ≤ psi q a n := by
  apply sum_le_sum_of_subset_of_nonneg
  · intro k hk
    obtain ⟨hr,he⟩ := mem_filter.mp hk
    refine mem_filter.mpr ⟨hr, ?_⟩
    rw [← Nat.mod_mod_of_dvd k (dvd_mul_left q 2), he, Nat.mod_mod_of_dvd _ (dvd_mul_left q 2), h]
  · exact fun _ _ _ => vonMangoldt_nonneg

private theorem odd_lift {q a : ℕ} (ho : Odd q) (ha : a < q) (hc : a.Coprime q) :
    ∃ b, b < 2*q ∧ b.Coprime (2*q) ∧ b % q = a % q := by
  by_cases h : Odd a
  · exact ⟨a, by omega, (Nat.coprime_two_right.mpr h).mul_right hc, rfl⟩
  · have he : Odd (a + q) := by
      rw [Nat.odd_iff] at *
      omega
    refine ⟨a + q, by omega, (Nat.coprime_two_right.mpr he).mul_right
      (Nat.coprime_add_self_left.mpr hc), ?_⟩
    simp

private theorem basic {T q a : ℕ} (ht : 3 ≤ T) (hq : 3 ≤ q) (hq' : q ≤ 105)
    (hc : a.Coprime q) :
    (∀ n : ℕ, T ≤ n → |psi q a n - (n : ℝ) / q.totient| ≤ budget n) ↔
    (psi q a T ≤ (T : ℝ) / q.totient + budget T ∧
      (∀ n : ℕ, T < n → Jump q a n → psi q a n ≤ (n : ℝ) / q.totient + budget n) ∧
      (∀ n : ℕ, T ≤ n → Jump q a (n+1) → (n : ℝ) / q.totient - budget n ≤ psi q a n)) := by
  have hφ := (Nat.totient_le q).trans (show q ≤ 840 by omega)
  have hlo := fun (m n : ℕ) (hm : T ≤ m) (hmn : m ≤ n) =>
    lower_mono (by omega : 0 < q) hφ (ht.trans hm) hmn
  have hhi : ∀ m n : ℕ, T ≤ m → m ≤ n →
      (m : ℝ)/q.totient + budget m ≤ (n : ℝ)/q.totient + budget n := by
    intro m n hm hmn
    exact add_le_add (div_le_div_of_nonneg_right (by exact_mod_cast hmn) (by positivity))
      (budget_mono (ht.trans hm) hmn)
  rw [← checkpoints_iff (T := T) (lo := fun n => (n : ℝ)/q.totient - budget n)
    (hi := fun n => (n : ℝ)/q.totient + budget n) (by omega : 0 < q) hc hlo hhi]
  refine forall_congr' fun n => imp_congr_right fun _ => ?_
  rw [abs_le]
  constructor <;> rintro ⟨h₁,h₂⟩ <;> constructor <;> linarith only [h₁,h₂]

/-- Exact equivalence with no loss in the constant, including the initial endpoint.
For an odd q with 2q ≤ 105 we keep only the upper side for q and the lower
side for 2q. The two discarded sides follow from nonnegative weights. -/
theorem focused_iff {T : ℕ} (ht : 3 ≤ T) :
    Focused T ↔ ∀ q a n : ℕ, 3 ≤ q → q ≤ 105 → a < q → a.Coprime q → T ≤ n →
      |psi q a n - (n : ℝ)/q.totient| ≤ budget n := by
  constructor
  · intro H q a n hq hq' ha hc hn
    apply (basic ht hq hq' hc).mpr _ n hn
    have upper : psi q a T ≤ (T : ℝ)/q.totient + budget T ∧
        ∀ m : ℕ, T < m → Jump q a m → psi q a m ≤ (m : ℝ)/q.totient + budget m := by
      by_cases src : UpperSource q
      · exact (H q a hq hq' ha hc).1 src
      unfold UpperSource at src
      obtain ⟨d,hd,rfl⟩ := not_not.mp src
      have hd3 : 3 ≤ d := by have := Nat.odd_iff.mp hd; omega
      have cd : a.Coprime d := hc.of_dvd_right (dvd_mul_left d 2)
      have rd : (a % d).Coprime d := (Nat.mod_modEq a d).gcd_eq.trans cd
      have srcd : UpperSource d := by
        rintro ⟨k,_,e⟩
        have := Nat.odd_iff.mp hd
        omega
      obtain ⟨first, rest⟩ := (H d (a%d) hd3 (by omega) (Nat.mod_lt _ (by omega)) rd).1 srcd
      have sub := doubled_le (q := d) (b := a) (a := a%d) (Nat.mod_mod a d).symm
      rw [Nat.totient_two_mul_of_odd hd]
      refine ⟨(sub T).trans first, fun m hm hit => (sub m).trans (rest m hm ⟨?_, hit.2⟩)⟩
      rw [Nat.mod_mod, ← Nat.mod_mod_of_dvd m (dvd_mul_left d 2), hit.1,
        Nat.mod_mod_of_dvd _ (dvd_mul_left d 2)]
    refine ⟨upper.1, upper.2, ?_⟩
    by_cases src : LowerSource q
    · exact (H q a hq hq' ha hc).2 src
    unfold LowerSource at src
    push Not at src
    obtain ⟨ho,hle⟩ := src
    obtain ⟨b,hb,cb,hba⟩ := odd_lift ho ha hc
    have twice : LowerSource (2*q) := by
      intro h
      have := Nat.odd_iff.mp h
      omega
    have side := (H (2*q) b (by omega) hle hb cb).2 twice
    -- A jump at an even prime power can disappear after lifting. Extend the
    -- lifted lower bound to every integer before projecting to q.
    intro m hm _
    have hφ := (Nat.totient_le (2*q)).trans (show 2*q ≤ 840 by omega)
    have hull := (checkpoints_iff (T := T)
      (lo := fun j => (j : ℝ)/(2*q).totient - budget j)
      (hi := psi (2*q) b) (by omega : 0 < 2*q) cb
      (fun _ _ hj hjk => lower_mono (by omega) hφ (ht.trans hj) hjk)
      (fun _ _ _ hjk => psi_mono _ _ hjk)).mpr
      ⟨le_rfl, fun _ _ _ => le_rfl, side⟩ m hm
    have h := hull.1.trans (doubled_le hba m)
    rwa [Nat.totient_two_mul_of_odd ho] at h
  · intro H q a hq hq' ha hc
    obtain ⟨f,u,l⟩ := (basic ht hq hq' hc).mp (fun n => H q a n hq hq' ha hc)
    exact ⟨fun _ => ⟨f,u⟩, fun _ => l⟩

/-- The exact type of the small-modulus target, with the endpoint included. -/
def Target : Prop :=
  ∀ (q a n : ℕ), 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q → 8000000000 ≤ n →
    |(∑ k ∈ (Finset.range (n+1)).filter (fun k => k % q = a % q),
      ArithmeticFunction.vonMangoldt k) - (n:ℝ)/Nat.totient q| ≤ (n:ℝ)/(840 * Real.log (n:ℝ))

theorem target_iff : Target ↔ Focused 8000000000 :=
  (focused_iff (by norm_num : 3 ≤ 8000000000)).symm

/-- Exact boundaries of the 10,000 overlapping closed windows in the scan. -/
def edge (j : ℕ) : ℕ := 8000000000 + 200000*j

/-- These are the two real inequalities at each pair of consecutive endpoints.
The external scan is evidence for them. This file does not import its output. -/
def WindowInputs : Prop :=
  ∀ q a : ℕ, 3 ≤ q → q ≤ 105 → a < q → a.Coprime q → ∀ j : ℕ, j < 10000 →
    (edge (j+1) : ℝ) / q.totient ≤ psi q a (edge j) + (edge j : ℝ) / 20160 ∧
    psi q a (edge (j+1)) ≤ (edge j : ℝ) / q.totient + (edge j : ℝ) / 20160

theorem first_band (inputs : WindowInputs) (q a n : ℕ) (hq : 3 ≤ q) (hq' : q ≤ 105)
    (ha : a < q) (hc : a.Coprime q) (hn : 8000000000 ≤ n) (hn' : n ≤ 10^10) :
    |psi q a n - (n : ℝ) / q.totient| ≤ budget n := by
  rcases hn'.eq_or_lt with rfl | hlt
  · obtain ⟨l, u⟩ := inputs q a hq hq' ha hc 9999 (by decide)
    exact window (by decide) (by decide) (by decide) (by decide) l u
  let d := n - 8000000000
  let j := d / 200000
  have hj : j < 10000 :=
    (Nat.div_lt_iff_lt_mul (by decide : 0 < 200000)).mpr (by unfold d; omega)
  have h₁ : 200000 * j ≤ d := Nat.mul_div_le d 200000
  have hdv : 200000 * j + d % 200000 = d := Nat.div_add_mod d 200000
  have hrem := Nat.mod_lt d (by decide : 0 < 200000)
  have hd : d + 8000000000 = n := Nat.sub_add_cancel hn
  have h₂ : d < 200000 * (j+1) := by
    rw [Nat.mul_succ]
    exact hdv.symm.trans_lt (by gcongr)
  clear hrem hdv
  clear_value j d
  obtain ⟨l, u⟩ := inputs q a hq hq' ha hc j hj
  refine window (l := edge j) (u := edge (j+1)) (Nat.le_add_right _ _) ?_ ?_ ?_ l u
  · have bound := Nat.add_le_add (le_refl 8000000000) (Nat.mul_le_mul_left 200000
      (show j + 1 ≤ 10000 from hj))
    exact bound.trans (by decide)
  · rw [edge, Nat.add_comm, ← hd]
    exact Nat.add_le_add h₁ le_rfl
  · rw [edge, Nat.add_comm, ← hd]
    exact Nat.add_le_add h₂.le le_rfl

/-- Isolate the two outstanding inputs without importing a literature axiom. -/
theorem target_of_windows_and_tail (inputs : WindowInputs) (tail : Focused 10000000001) :
    Target := by
  intro q a n hq hq' ha hc hn
  by_cases h : n ≤ 10^10
  · exact first_band inputs q a n hq hq' ha hc hn h
  · exact (focused_iff (by norm_num : 3 ≤ 10000000001)).mp tail q a n hq hq' ha hc (by omega)

end ApPsiEndpoints
