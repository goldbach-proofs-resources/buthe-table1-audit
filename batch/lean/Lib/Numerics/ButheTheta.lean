import Mathlib.NumberTheory.Chebyshev
/-
Trusted input: the theta-function part of Buethe's Theorem 2.

Source: J. Buethe, An analytic method for bounding psi(x),
Math. Comp. 87 (2018) 1991-2009, Theorem 2.  The psi part of that theorem is
already recorded in Lib.Numerics.PsiBethe; this module records the two theta
conjuncts, which are a separate numerical computation over the same zero data.
The constants and the endpoint 1427 are the paper's.

Scope note: this is a literature input, not a kernel proof, exactly like
Lib.Numerics.PsiBethe.  It is kept in a separate module so that the two grants can
be reviewed independently.
-/

namespace Lib.Numerics

/-- Buethe 2018, Theorem 2, theta part: on `1427 <= x <= 10^19` the gap `x - theta x`
is at most `1.95 * sqrt x`, and it is larger than `0.05 * sqrt x` for every `1 <= x <= 10^19`. -/
axiom theta_bounds_buthe :
    (∀ x : ℝ, (1427 : ℝ) ≤ x → x ≤ (10 : ℝ) ^ (19 : ℕ) → x - Chebyshev.theta x ≤ 1.95 * Real.sqrt x) ∧
    (∀ x : ℝ, (1 : ℝ) ≤ x → x ≤ (10 : ℝ) ^ (19 : ℕ) → 0.05 * Real.sqrt x < x - Chebyshev.theta x)

end Lib.Numerics
