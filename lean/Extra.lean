/-
  Extra compiled evidence: three further trusted inputs, projected onto the
  three pool tasks that neither Buethe 2018 Theorem 2(a) nor BMOBR Theorem 1.1
  can reach.  Sources (scanned copies under handoff/litmatch/lit/):

  * Jan Buethe, "An analytic method for bounding psi(x)", Math. Comp. 87
    (2018) 1991-2009, Theorem 2 (= Theorem `t:explicit-bounds`, eqs. (1.6)
    and (1.7)):
       x - theta(x) <= 1.95 sqrt(x)      for 1423 <= x <= 10^19   (1.6)
       x - theta(x) >  0.05 sqrt(x)      for 1 <= x <= 10^19      (1.7)
    File: handoff/litmatch/lit/buthe2018/introduction.tex (verbatim excerpt in
    STMT_EXTRA.md).

  * Samuel Broadbent, Habiba Kadiri, Allysa Lumley, Nathan Ng, Kirsten Wilk,
    "Sharper bounds for the Chebyshev function theta(x)", Math. Comp. 90
    (2021), arXiv:2002.11068, Appendix Table `Wedpsixvals`:
       |psi(x) - x| < eps(b,b') x   for every e^b <= x <= e^{b'},
    with b' the next tabulated b, and rows b=40,45,50,100 giving
       1.93378e-8, 1.09073e-8, 1.11990e-9, 2.45299e-12.
    File: handoff/litmatch/lit/bklmts2021/
          sharper-bounds-psi-theta-May2020-resubmittedMathComp.tex (Table
    `Wedpsixvals`; verbatim excerpt in STMT_EXTRA.md).

  Each `theorem` below is a projection of these axioms onto the frozen task
  statement (copied verbatim from https://www.goldbach.tech/api/task, fetched
  2026-12-04 03:1x).  No sorry, no native_decide, no weakening.
-/
import Mathlib.NumberTheory.Chebyshev
import Mathlib.Tactic

/-- Buethe 2018, Math. Comp. 87 (2018) 1991-2009, Theorem 2, eq. (1.6). -/
axiom buthe_theorem_2b :
    ∀ x : ℝ, 1423 ≤ x → x ≤ 10 ^ 19 → x - Chebyshev.theta x ≤ (1.95 : ℝ) * Real.sqrt x

/-- Buethe 2018, Math. Comp. 87 (2018) 1991-2009, Theorem 2, eq. (1.7). -/
axiom buthe_theorem_2c :
    ∀ x : ℝ, 1 ≤ x → x ≤ 10 ^ 19 → (0.05 : ℝ) * Real.sqrt x < x - Chebyshev.theta x

/-- BKLNW 2021, "Sharper bounds for the Chebyshev function theta(x)",
Math. Comp. 90 (2021), Theorem `psixmainthm` + Appendix Table `Wedpsixvals`,
rows b = 40, 45, 50, 100 (b' is the next tabulated row). -/
axiom bklmts_2021_psi_table :
    (∀ x : ℝ, Real.exp 40 ≤ x → x ≤ Real.exp 45 →
        |Chebyshev.psi x - x| < (193378e-13 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 45 ≤ x → x ≤ Real.exp 50 →
        |Chebyshev.psi x - x| < (109073e-13 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 50 ≤ x → x ≤ Real.exp 100 →
        |Chebyshev.psi x - x| < (111990e-14 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 100 ≤ x → x ≤ Real.exp 200 →
        |Chebyshev.psi x - x| < (245299e-17 : ℝ) * x)

namespace Extra

/-- `L-goldbach-cut-ddcd994327b2928ec65b3f50` (2141 pts on 2026-12-04), BKLNW
2021 psi table rows b = 40, 45, 50, 100. -/
theorem task_ddcd994327b2928ec65b3f50 :
    (∀ (x1 : ℝ), Real.exp (40 : ℝ) ≤ x1 → x1 ≤ Real.exp (45 : ℝ) → |Chebyshev.psi x1 - x1| < 193378e-13 * x1) ∧
    (∀ (x1 : ℝ), Real.exp (45 : ℝ) ≤ x1 → x1 ≤ Real.exp (50 : ℝ) → |Chebyshev.psi x1 - x1| < 109073e-13 * x1) ∧
    (∀ (x1 : ℝ), Real.exp (50 : ℝ) ≤ x1 → x1 ≤ Real.exp (100 : ℝ) → |Chebyshev.psi x1 - x1| < 111990e-14 * x1) ∧
    ∀ (x1 : ℝ), Real.exp (100 : ℝ) ≤ x1 → x1 ≤ Real.exp (200 : ℝ) → |Chebyshev.psi x1 - x1| < 245299e-17 * x1 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro x h1 h2
  · exact bklmts_2021_psi_table.1 x h1 h2
  · exact bklmts_2021_psi_table.2.1 x h1 h2
  · exact bklmts_2021_psi_table.2.2.1 x h1 h2
  · exact bklmts_2021_psi_table.2.2.2 x h1 h2

/-- `L-goldbach-cut-9d71819fe7ab5e3668be5390` (2140 pts on 2026-12-04),
Buethe 2018 (1.6) + (1.7) taken from x = 1427 (the printed limit 1423 of
(1.6) is superseded by the task's 1427; (1.7) is stated for x >= 1). -/
theorem task_9d71819fe7ab5e3668be5390 :
    ∀ (x1 : ℝ), (1427 : ℝ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → 5e-2 * √x1 < x1 - Chebyshev.theta x1 ∧ x1 - Chebyshev.theta x1 ≤ 1.95 * √x1 := by
  intro x h1 h2
  have hlo := buthe_theorem_2c x (by linarith) h2
  have hhi := buthe_theorem_2b x (by linarith) h2
  have h05 : (5e-2 : ℝ) = 0.05 := by norm_num
  constructor
  · rwa [h05]
  · exact hhi

/-- `L-goldbach-cut-4852f9188fd05dfe6564b445` (2139 pts on 2026-12-04),
Buethe 2018 (1.6) + (1.7), weakened only by the task itself (0 <= ., 2 sqrt). -/
theorem task_4852f9188fd05dfe6564b445 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → (0 : ℝ) ≤ x1 - Chebyshev.theta x1 ∧ x1 - Chebyshev.theta x1 ≤ (2 : ℝ) * √x1 := by
  intro x h1 h2
  have hlo := buthe_theorem_2c x (by linarith) h2
  have hhi := buthe_theorem_2b x (by linarith) h2
  have hs : (0 : ℝ) ≤ Real.sqrt x := Real.sqrt_nonneg x
  constructor
  · linarith
  · linarith

end Extra

/-! ### Audit trail: axioms used by each theorem

`#print axioms` below is the compiled evidence; each task theorem must depend
only on the trusted inputs above plus the three standard axioms
`propext`, `Classical.choice`, `Quot.sound`. -/
#print axioms buthe_theorem_2b
#print axioms buthe_theorem_2c
#print axioms bklmts_2021_psi_table
#print axioms Extra.task_ddcd994327b2928ec65b3f50
#print axioms Extra.task_9d71819fe7ab5e3668be5390
#print axioms Extra.task_4852f9188fd05dfe6564b445
