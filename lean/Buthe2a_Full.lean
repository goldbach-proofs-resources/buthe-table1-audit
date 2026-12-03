/-
  Full compiled evidence: one trusted axiom, all 37 pool statements covered by
  Buethe 2018 Theorem 2(a).

  Trusted input (the ONLY axiom declared in this file):
    Buethe 2018, "An analytic method for bounding psi(x)", Math. Comp. 87 (2018),
    1991-2009, Theorem 2(a):  11 < x <= 10^19  ->  |psi(x) - x| <= 0.94 * sqrt(x).

  Every `theorem` below is a projection of that axiom.  Each type is the frozen
  task statement copied verbatim from the platform API snapshot
  handoff/triage/tasks_api/<task-id>.json (field `statement`, frozen
  2026-12-03 16:34 fetch); `verify_stmts.py` re-checks the types against those snapshots.
  No `sorry`, no `native_decide`, no second axiom.
-/
import Mathlib.NumberTheory.Chebyshev

/-- Buethe 2018, Math. Comp. 87 (2018) 1991-2009, Theorem 2(a), as a trusted
input.  Range and constant are the paper's: `11 < x <= 10^19`, `0.94 * sqrt x`.
This is the single axiom of the file. -/
axiom buthe_theorem_2a :
    ∀ x : ℝ, 11 < x → x ≤ 10 ^ 19 → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x

namespace Buthe2aFull

/-- `L-goldbach-cut-cc06f2117ef76f499077bcc3` (2011 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_cc06f2117ef76f499077bcc3 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (13 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (13 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-dc020fe256f426af9c414594` (1999 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_dc020fe256f426af9c414594 :
    ∀ (x1 : ℝ), (0 : ℝ) < x1 → (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-1244051226c122061f4b3ec3` (1996 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_1244051226c122061f4b3ec3 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (15 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (16 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (15 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (16 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-6dd9c5671c5150dd94a2badd` (1995 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_6dd9c5671c5150dd94a2badd :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (17 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → x1 ≤ (10 : ℝ) ^ (18 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (17 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-e2fa1784786a076297930b27` (1996 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_e2fa1784786a076297930b27 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (16 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (17 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (16 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (17 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-c445b93e5ccf44f59a402485` (1995 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_c445b93e5ccf44f59a402485 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (13 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (13 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-8ad20b50f23b0177733da610` (1992 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_8ad20b50f23b0177733da610 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (15 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (17 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (15 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (17 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-8c8d4336aafe8cf26e14733f` (1982 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_8c8d4336aafe8cf26e14733f :
    ∀ (x1 : ℝ), (9999999999 : ℝ) < x1 → (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((9999999999 : ℝ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1

/-- `L-goldbach-cut-af6b70c951568623abfc80d0` (1978 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_af6b70c951568623abfc80d0 :
    ∀ (x1 : ℝ), (75 : ℝ) * (10 : ℝ) ^ (13 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((75 : ℝ) * (10 : ℝ) ^ (13 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-bf99458b63cd7d88a67f5614` (1978 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_bf99458b63cd7d88a67f5614 :
    ∀ (x1 : ℝ), (5 : ℝ) * (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (75 : ℝ) * (10 : ℝ) ^ (13 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((5 : ℝ) * (10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((75 : ℝ) * (10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-498840293f696e4e9bc7dcd0` (1976 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_498840293f696e4e9bc7dcd0 :
    ∀ (x1 : ℝ), (75 : ℝ) * (10 : ℝ) ^ (11 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((75 : ℝ) * (10 : ℝ) ^ (11 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-55cbc7703cb275ccd2356327` (1976 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_55cbc7703cb275ccd2356327 :
    ∀ (x1 : ℝ), (5 : ℝ) * (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (75 : ℝ) * (10 : ℝ) ^ (11 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((5 : ℝ) * (10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((75 : ℝ) * (10 : ℝ) ^ (11 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-812e3a374e7fafc74e4a1b4c` (1976 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_812e3a374e7fafc74e4a1b4c :
    ∀ (x1 : ℝ), (25 : ℝ) * (10 : ℝ) ^ (11 : ℕ) < x1 → x1 ≤ (5 : ℝ) * (10 : ℝ) ^ (12 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((25 : ℝ) * (10 : ℝ) ^ (11 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((5 : ℝ) * (10 : ℝ) ^ (12 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-ed01bc2110840266d34f0ce9` (1964 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_ed01bc2110840266d34f0ce9 :
    ∀ (x1 : ℝ), (99999999999999 : ℝ) < x1 → (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → x1 - Chebyshev.psi x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((99999999999999 : ℝ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  have hmain := (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1
  linarith

/-- `L-goldbach-cut-71df45848647d9192117ae93` (1950 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_71df45848647d9192117ae93 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ √(10 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-825b27be4b7289aa20ded7b7` (1950 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_825b27be4b7289aa20ded7b7 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → √(10 : ℝ) * (10 : ℝ) ^ (14 : ℕ) ≤ x1 → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-18aa7d21e1283178e76f1209` (1941 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_18aa7d21e1283178e76f1209 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (17 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → (10 : ℝ) ^ (18 : ℕ) < x1 → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (17 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-8b8d13cc21972c8e848bf860` (1941 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_8b8d13cc21972c8e848bf860 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (17 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → x1 ≤ (10 : ℝ) ^ (18 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (17 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-b0825e6604efcdfa590e1f2c` (1940 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_b0825e6604efcdfa590e1f2c :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → (10 : ℝ) ^ (12 : ℕ) < x1 → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 ∧ (0 : ℝ) ≤ x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (10 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  constructor
  · exact buthe_theorem_2a x1 h11 h19
  · linarith

/-- `L-goldbach-cut-5f14d658274c7588198982f5` (1919 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_5f14d658274c7588198982f5 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → (10 : ℝ) ^ (13 : ℕ) ≤ x1 → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-80a670279a79c97fd257ca60` (1919 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_80a670279a79c97fd257ca60 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-500ad90de54cd094869c6a59` (1910 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_500ad90de54cd094869c6a59 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ √(10 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → x1 ≤ (5 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3 h4
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-e66717d13b445cc78d43d3b5` (1903 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_e66717d13b445cc78d43d3b5 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (17 : ℕ) ≤ x1 → x1 ≤ ((10 : ℝ) ^ (17 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ) → x1 ≤ (10 : ℝ) ^ (18 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (17 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : (((10 : ℝ) ^ (17 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-08437a2fe7b06764506b7704` (1902 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_08437a2fe7b06764506b7704 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (17 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → (0 : ℝ) < Chebyshev.psi x1 - x1 → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (17 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-50704961094d2c982424f4c5` (1902 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_50704961094d2c982424f4c5 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ ((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ) → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (10 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : (((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1

/-- `L-goldbach-cut-ed413d7558e2a025ed8c5443` (1902 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_ed413d7558e2a025ed8c5443 :
    ∀ (x1 : ℝ), ((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < (((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1

/-- `L-goldbach-cut-fb2c441af1c9e20115063e05` (1898 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_fb2c441af1c9e20115063e05 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ (5 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-4cf4b6462039d74d1b38c388` (1897 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_4cf4b6462039d74d1b38c388 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) * ((1 : ℝ) + √(10 : ℝ)) / (2 : ℝ) ≤ x1 → (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ √(10 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3 h4
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-9e35162ccd3a887fd15c4f7e` (1897 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_9e35162ccd3a887fd15c4f7e :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (14 : ℕ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) * ((1 : ℝ) + √(10 : ℝ)) / (2 : ℝ) → x1 ≤ (10 : ℝ) ^ (15 : ℕ) → x1 ≤ √(10 : ℝ) * (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2 h3 h4
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (14 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (15 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-cae381bd0714d9cb12994231` (1891 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_cae381bd0714d9cb12994231 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) * √(10 : ℝ) ≤ x1 → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → Chebyshev.psi x1 - x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hone : (1 : ℝ) ≤ Real.sqrt 10 := by rw [Real.one_le_sqrt]; norm_num
    nlinarith [h1]
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2

/-- `L-goldbach-cut-59e1c58c31d10c92ff839ba0` (1890 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_59e1c58c31d10c92ff839ba0 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) ≤ x1 → x1 ≤ √((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ)) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hs : (√((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ))) ≤ (10 : ℝ) ^ 19 := by
      rw [Real.sqrt_le_iff]
      constructor <;> norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-b731fc55779d7b5571ba52a2` (1890 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_b731fc55779d7b5571ba52a2 :
    ∀ (x1 : ℝ), √((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ)) ≤ x1 → x1 ≤ (10 : ℝ) ^ (13 : ℕ) → |Chebyshev.psi x1 - x1| ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hs : (11 : ℝ) < (√((10 : ℝ) ^ (12 : ℕ) * (10 : ℝ) ^ (13 : ℕ))) := by
      rw [Real.lt_sqrt (by positivity)]
      norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (13 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact buthe_theorem_2a x1 h11 h19

/-- `L-goldbach-cut-1237ef4b01e4e1d51b71f01b` (1887 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_1237ef4b01e4e1d51b71f01b :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → Chebyshev.psi x1 ≤ x1 + 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  have hmain := (abs_le.mp (buthe_theorem_2a x1 h11 h19)).2
  linarith

/-- `L-goldbach-cut-49562f55ceaf3164fb89b51a` (1888 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_49562f55ceaf3164fb89b51a :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (12 : ℕ) < x1 → x1 ≤ (10 : ℝ) ^ (14 : ℕ) → x1 - 0.94 * √x1 ≤ Chebyshev.psi x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (12 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (14 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  have hmain := (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1
  linarith

/-- `L-goldbach-cut-6c1a5c776f4e091c4b7fdfe2` (1884 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_6c1a5c776f4e091c4b7fdfe2 :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (16 : ℕ) ≤ x1 → x1 ≤ √((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ)) → x1 - Chebyshev.psi x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (16 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hs : (√((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ))) ≤ (10 : ℝ) ^ 19 := by
      rw [Real.sqrt_le_iff]
      constructor <;> norm_num
    linarith
  have hmain := (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1
  linarith

/-- `L-goldbach-cut-cf3025c3b3283fe1fd97786a` (1884 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_cf3025c3b3283fe1fd97786a :
    ∀ (x1 : ℝ), √((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ)) ≤ x1 → x1 ≤ (10 : ℝ) ^ (19 : ℕ) → x1 - Chebyshev.psi x1 ≤ 0.94 * √x1 := by
  intro x1 h1 h2
  have h11 : (11 : ℝ) < x1 := by
    have hs : (11 : ℝ) < (√((10 : ℝ) ^ (16 : ℕ) * (10 : ℝ) ^ (19 : ℕ))) := by
      rw [Real.lt_sqrt (by positivity)]
      norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : ((10 : ℝ) ^ (19 : ℕ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  have hmain := (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1
  linarith

/-- `L-goldbach-cut-ff33afb52859eb3c3f708d6b` (1880 pts at the 2026-12-03 16:34 snapshot), frozen statement. -/
theorem task_ff33afb52859eb3c3f708d6b :
    ∀ (x1 : ℝ), (10 : ℝ) ^ (10 : ℕ) ≤ x1 → x1 ≤ ((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ) → (10 : ℝ) ^ (15 : ℕ) < x1 → -(0.94 * √x1) ≤ Chebyshev.psi x1 - x1 := by
  intro x1 h1 h2 h3
  have h11 : (11 : ℝ) < x1 := by
    have hA : (11 : ℝ) < ((10 : ℝ) ^ (10 : ℕ)) := by norm_num
    linarith
  have h19 : x1 ≤ (10 : ℝ) ^ 19 := by
    have hB : (((10 : ℝ) ^ (10 : ℕ) + (10 : ℝ) ^ (19 : ℕ)) / (2 : ℝ)) ≤ (10 : ℝ) ^ 19 := by norm_num
    linarith
  exact (abs_le.mp (buthe_theorem_2a x1 h11 h19)).1

end Buthe2aFull

/-! ### Audit trail: axioms used by each theorem

Expected on every line: `buthe_theorem_2a` plus Lean's three
standard axioms `propext`, `Classical.choice`, `Quot.sound`. -/

#print axioms buthe_theorem_2a
#print axioms Buthe2aFull.task_cc06f2117ef76f499077bcc3
#print axioms Buthe2aFull.task_dc020fe256f426af9c414594
#print axioms Buthe2aFull.task_1244051226c122061f4b3ec3
#print axioms Buthe2aFull.task_6dd9c5671c5150dd94a2badd
#print axioms Buthe2aFull.task_e2fa1784786a076297930b27
#print axioms Buthe2aFull.task_c445b93e5ccf44f59a402485
#print axioms Buthe2aFull.task_8ad20b50f23b0177733da610
#print axioms Buthe2aFull.task_8c8d4336aafe8cf26e14733f
#print axioms Buthe2aFull.task_af6b70c951568623abfc80d0
#print axioms Buthe2aFull.task_bf99458b63cd7d88a67f5614
#print axioms Buthe2aFull.task_498840293f696e4e9bc7dcd0
#print axioms Buthe2aFull.task_55cbc7703cb275ccd2356327
#print axioms Buthe2aFull.task_812e3a374e7fafc74e4a1b4c
#print axioms Buthe2aFull.task_ed01bc2110840266d34f0ce9
#print axioms Buthe2aFull.task_71df45848647d9192117ae93
#print axioms Buthe2aFull.task_825b27be4b7289aa20ded7b7
#print axioms Buthe2aFull.task_18aa7d21e1283178e76f1209
#print axioms Buthe2aFull.task_8b8d13cc21972c8e848bf860
#print axioms Buthe2aFull.task_b0825e6604efcdfa590e1f2c
#print axioms Buthe2aFull.task_5f14d658274c7588198982f5
#print axioms Buthe2aFull.task_80a670279a79c97fd257ca60
#print axioms Buthe2aFull.task_500ad90de54cd094869c6a59
#print axioms Buthe2aFull.task_e66717d13b445cc78d43d3b5
#print axioms Buthe2aFull.task_08437a2fe7b06764506b7704
#print axioms Buthe2aFull.task_50704961094d2c982424f4c5
#print axioms Buthe2aFull.task_ed413d7558e2a025ed8c5443
#print axioms Buthe2aFull.task_fb2c441af1c9e20115063e05
#print axioms Buthe2aFull.task_4cf4b6462039d74d1b38c388
#print axioms Buthe2aFull.task_9e35162ccd3a887fd15c4f7e
#print axioms Buthe2aFull.task_cae381bd0714d9cb12994231
#print axioms Buthe2aFull.task_59e1c58c31d10c92ff839ba0
#print axioms Buthe2aFull.task_b731fc55779d7b5571ba52a2
#print axioms Buthe2aFull.task_1237ef4b01e4e1d51b71f01b
#print axioms Buthe2aFull.task_49562f55ceaf3164fb89b51a
#print axioms Buthe2aFull.task_6c1a5c776f4e091c4b7fdfe2
#print axioms Buthe2aFull.task_cf3025c3b3283fe1fd97786a
#print axioms Buthe2aFull.task_ff33afb52859eb3c3f708d6b
