/-
  Minimal compiled evidence: one trusted axiom, five frozen pool statements.

  Trusted input (the ONLY axiom declared in this file):
    Büthe 2018, "An analytic method for bounding psi(x)", Math. Comp. 87 (2018),
    1991-2009, Theorem 2(a):  11 < x ≤ 10^19  →  |psi(x) - x| ≤ 0.94 * sqrt(x).

  Everything else below is a projection of that axiom.  No `sorry`, no
  `native_decide`, no other `axiom`.

  Each `theorem` type is the frozen task statement copied verbatim from the
  platform API snapshot in handoff/triage/tasks_api/<task-id>.json (the
  `statement` field); see handoff/leanproof/verify_stmts.py, which re-checks
  this file against those snapshots after the fact.
-/
import Mathlib.NumberTheory.Chebyshev

/-- Büthe 2018, Math. Comp. 87 (2018) 1991-2009, Theorem 2(a), as a trusted
input.  Range and constant are the paper's: `11 < x ≤ 10^19`, `0.94 * sqrt x`.
This is the single axiom of the file. -/
axiom buthe_theorem_2a :
    ∀ x : ℝ, 11 < x → x ≤ 10 ^ 19 → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x

namespace Buthe2a

/-! ### Two-sided statements (`|psi x - x| ≤ 0.94 sqrt x`) -/

/-- `L-goldbach-cut-cc06f2117ef76f499077bcc3` (2011 pts), frozen statement. -/
theorem task_cc06f2117ef76f499077bcc3 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (13 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) →
      |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h13 h14
  have h11 : (11 : ℝ) < x1 := by
    have hpow : (11 : ℝ) < (10 : ℝ) ^ (13 : ℕ) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ (19 : ℕ) := by
    have hpow : (10 : ℝ) ^ (14 : ℕ) ≤ (10 : ℝ) ^ (19 : ℕ) := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-dc020fe256f426af9c414594` (1999 pts), frozen statement. -/
theorem task_dc020fe256f426af9c414594 :
    ∀ (x1 : ℝ), (0 : ℝ) < x1 → (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) →
      |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h0 h12 h14
  have h11 : (11 : ℝ) < x1 := by
    have hpow : (11 : ℝ) < (10 : ℝ) ^ (12 : ℕ) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ (19 : ℕ) := by
    have hpow : (10 : ℝ) ^ (14 : ℕ) ≤ (10 : ℝ) ^ (19 : ℕ) := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-8ad20b50f23b0177733da610` (1992 pts), frozen statement. -/
theorem task_8ad20b50f23b0177733da610 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (15 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (17 : ℕ) →
      |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h15 h17
  have h11 : (11 : ℝ) < x1 := by
    have hpow : (11 : ℝ) < (10 : ℝ) ^ (15 : ℕ) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ (19 : ℕ) := by
    have hpow : (10 : ℝ) ^ (17 : ℕ) ≤ (10 : ℝ) ^ (19 : ℕ) := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-! ### One-sided statements -/

/-- `L-goldbach-cut-e2fa1784786a076297930b27` (1996 pts), frozen statement:
the upper side `psi x - x ≤ 0.94 sqrt x`, i.e. `(abs_le.mp _).2`. -/
theorem task_e2fa1784786a076297930b27 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (16 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (17 : ℕ) →
      Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h16 h17
  have h11 : (11 : ℝ) < x1 := by
    have hpow : (11 : ℝ) < (10 : ℝ) ^ (16 : ℕ) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ (19 : ℕ) := by
    have hpow : (10 : ℝ) ^ (17 : ℕ) ≤ (10 : ℝ) ^ (19 : ℕ) := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-8c8d4336aafe8cf26e14733f` (1982 pts), frozen statement:
the lower side `-(0.94 sqrt x) ≤ psi x - x`, i.e. `(abs_le.mp _).1`. -/
theorem task_8c8d4336aafe8cf26e14733f :
    ∀ (x1 : ℝ), (9999999999 : ℝ) < x1 → (10 : ℝ) ^ (10 : ℕ) ≤ x1 →
      x1 ≤ (10 : ℝ) ^ (19 : ℕ) → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1 := by
  intro x1 hbig h10 h19
  have h11 : (11 : ℝ) < x1 := by linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1

end Buthe2a

/-! ### Audit trail: axioms used by each theorem

Expected output (each line): the axiom `buthe_theorem_2a` plus Lean's three
standard axioms `propext`, `Classical.choice`, `Quot.sound`. -/

#print axioms buthe_theorem_2a
#print axioms Buthe2a.task_cc06f2117ef76f499077bcc3
#print axioms Buthe2a.task_dc020fe256f426af9c414594
#print axioms Buthe2a.task_8ad20b50f23b0177733da610
#print axioms Buthe2a.task_e2fa1784786a076297930b27
#print axioms Buthe2a.task_8c8d4336aafe8cf26e14733f
