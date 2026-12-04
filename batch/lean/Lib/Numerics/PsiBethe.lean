import Mathlib.NumberTheory.Chebyshev
/-
Trusted numerical input for the Chebyshev psi error family.

Primary source: J. Buethe, An analytic method for bounding psi(x),
Math. Comp. 87 (2018) 1991-2009, Theorem 2(a).

The statement below is the paper statement: for every real x with
11 < x <= 10^19 one has |psi(x) - x| <= 0.94 * sqrt(x).

Physics of trust: this is a literature input, not a kernel proof. The paper
obtains it from an explicit computation over the first zeros of zeta; that
computation is reported at about 1450 CPU-hours and cannot be replayed inside
the platform netroom. Nothing in this file re-derives it.

Scope note: this module exists so that task files which only need the
Theorem 2(a) bound can cite it once, in one place, instead of restating
constants in every task file.
-/

namespace Lib.Numerics

/-- Buethe 2018, Math. Comp. 87 (2018) 1991-2009, Theorem 2(a).

Trusted input: 11 < x and x <= 10^19 together imply
|Chebyshev.psi x - x| <= 0.94 * Real.sqrt x.
The constants are the ones printed in the paper, cross-checked against the
authors public computation log and audited in the repository notes. -/
axiom psi_error_bound_094 :
    ∀ x : ℝ, 11 < x → x ≤ (10 : ℝ) ^ (19 : ℕ) → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x

end Lib.Numerics
