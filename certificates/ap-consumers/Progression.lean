import Coarse

/-!
Lift any row bound to all small moduli. The only loss for small odd moduli
is the missing weight at powers of two. The row witnesses, the bound at
10^16 and the odd lift come from FixedApThetaHalfBudget.
-/
namespace FixedApAudit
open Finset ArithmeticFunction FR7022NextRows FR7022ProgressionTail ThetaScalar
open SmallModulusSteps FR7022OddModuli

set_option maxRecDepth 4096 in
private theorem covered : (List.range 106).all (fun q =>
    !(decide (1≤q ∧ (q % 2=0 ∨ 51<q))) || FR7022NextRows.rows.any (fun r => r.q==q)) = true :=
  by decide +kernel

private theorem lift_rows {n : ℕ} (hn : 1 ≤ n) {b : ℝ}
    (bound : ∀ r ∈ FR7022NextRows.rows, Evidence r → ∀ a : ℕ, 0 < r.q → a.Coprime r.q →
      |FR7022OddModuli.psi r.q a n - (n:ℝ)/r.q.totient| ≤ b)
    (q a : ℕ) (hq : 1 ≤ q) (hu : q ≤ 105) (ha : a.Coprime q) :
    |FR7022OddModuli.psi q a n - (n:ℝ)/q.totient| ≤ b + Real.log n := by
  have active (d c : ℕ) (hd : 1 ≤ d) (hd' : d ≤ 105) (hc : c.Coprime d)
      (hr : Even d ∨ 51 < d) : |FR7022OddModuli.psi d c n - (n:ℝ)/d.totient| ≤ b := by
    have h := List.all_eq_true.mp covered d (List.mem_range.mpr (by omega))
    have hm := hr.imp (fun h => Nat.even_iff.mp h) id
    have hit : FR7022NextRows.rows.any (fun r => r.q == d) = true := by simpa [hd, hm] using h
    obtain ⟨r, mem, he⟩ := List.any_eq_true.mp hit
    obtain rfl := beq_iff_eq.mp he
    have ev : Evidence r := at_row data_ready mem ThetaKernelPinned.baseWord
      ThetaKernelPinned.extraWord ThetaKernelPinned.baseWord_spec
      ThetaKernelPinned.extraWord_spec mem (row_checked r mem)
    exact bound r mem ev c hd hc
  by_cases h : Even q ∨ 51 < q
  · exact le_add_of_le_of_nonneg (active q a hq hu ha h)
      (Real.log_nonneg (by exact_mod_cast hn))
  have ho : Odd q := (Nat.even_or_odd q).resolve_left (fun e => h (.inl e))
  have hs : q ≤ 51 := le_of_not_gt (fun e => h (.inr e))
  have hl := active (2*q) (oddLift q a) (by omega) (by omega) (lift_data ho ha).2.2
    (.inl ⟨q, by omega⟩)
  rw [Nat.totient_two_mul_of_odd ho] at hl
  have hz := odd_lift_error q a n ho ha (by omega)
  exact (abs_sub_le _ (FR7022OddModuli.psi (2*q) (oddLift q a) n) _).trans (by linarith)

private theorem log_cap {n : ℕ} (hn : 1 ≤ n) (hu : (n:ℝ) < Real.exp (Real.exp (19/5))) :
    Real.log n ≤ 81 := by
  have hp : (0:ℝ) < n := by exact_mod_cast hn
  apply ((Real.log_lt_iff_lt_exp hp).mpr hu).le.trans
  calc
    Real.exp (19/5) ≤ Real.exp ((4:ℕ)*1) := Real.exp_le_exp.mpr (by norm_num)
    _ = Real.exp 1 ^ 4 := Real.exp_nat_mul 1 4
    _ ≤ (3:ℝ)^4 := pow_le_pow_left₀ (Real.exp_pos _).le (by linarith [Real.exp_one_lt_d9]) _
    _ = 81 := by norm_num

theorem Early.coarse (q a n : ℕ) (hq : 1 ≤ q) (hu : q ≤ 105) (ha : a.Coprime q)
    (hn : 1700000000000000 ≤ n) (hx : (n:ℝ) < Real.exp (Real.exp (19/5))) :
    |FR7022OddModuli.psi q a n - (n:ℝ)/q.totient| ≤ (3/100:ℝ)*n := by
  have hb := lift_rows (n := n) (b := (294/10000:ℝ)*n) (by omega)
    (fun r hr e c hp hc => Early.coarse_row r hr e n c hp hc hn hx) q a hq hu ha
  have hl : (1700000000000000:ℝ) ≤ n := by exact_mod_cast hn
  linarith only [hb, hl, log_cap (by omega) hx]

theorem tighter (q a n : ℕ) (hq : 1 ≤ q) (hu : q ≤ 105) (ha : a.Coprime q)
    (hn : 10^16 ≤ n) (hx : (n:ℝ) < Real.exp (Real.exp (19/5))) :
    |(∑ k ∈ (range (n+1)).filter (fun k => k % q = a % q), vonMangoldt k) -
      (n:ℝ)/q.totient| ≤ 4901*(n:ℝ)/10^6 := by
  have hb := lift_rows (n := n) (b := (49/10000:ℝ)*n) (by omega)
    (fun r hr e c hp hc => SmallModulusSteps.psi_of_evidence r hr e n c hp hc hn hx)
    q a hq hu ha
  have hl : (10:ℝ)^16 ≤ n := by exact_mod_cast hn
  apply hb.trans
  linarith only [hl, log_cap (by omega) hx]

end FixedApAudit
#print axioms FixedApAudit.Early.coarse
#print axioms FixedApAudit.tighter
