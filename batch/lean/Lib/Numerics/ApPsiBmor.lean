/-
  Lib.Numerics.ApPsiBmor -- trusted BMOBR input for the arithmetic-progression
  prime-distribution family (the pool's psi(x;q,a) cut tasks).

  Trusted input (the ONLY axiom declared in this module):
    Bennett-Martin-O'Bryant-Rechnitzer, Explicit bounds for primes in
    arithmetic progressions, Illinois J. Math. 62 (2018) 427-532,
    Theorem 1.1, eqs. (1.9)-(1.11) (arXiv:1802.00085v3, Theorem 1),
    in its small-modulus corollary form
      3 <= q <= 10^4, gcd(a,q) = 1, x >= 8*10^9
        ->  |psi(x;q,a) - x/phi(q)| < x/(840 log x).
    This is the printed inequality (1.9) with c_psi(q) <= c_0(q) = 1/840
    (1.10) and x_psi(q) <= x_0(q) = 8*10^9 (1.11) substituted.

  The Nat<->Real bridge psiAP_nat below is PROVED, not axiomatised. Each
  trusted entry lives in its own module, so this BMOBR entry stays separate
  from the Buethe psi-error entry (Lib.Numerics.PsiBethe).
-/
import Mathlib.NumberTheory.Chebyshev
import Mathlib.Tactic

open scoped BigOperators

namespace Lib.Numerics

/-- `psi(x;q,a) = sum_{n <= x, n = a (mod q)} Lambda(n)`, as a function of the
real variable `x` (paper's vocabulary, eq. (1.5) of BMOBR). -/
noncomputable def psiAP (x : ℝ) (q a : ℕ) : ℝ :=
  ∑ n ∈ Finset.range (Nat.floor x + 1),
    if n % q = a % q then ArithmeticFunction.vonMangoldt n else 0

/-- BMOBR Theorem 1.1 (Illinois J. Math. 62 (2018)), small-modulus corollary
`3 <= q <= 10^4`, `x >= 8*10^9`, `gcd(a,q) = 1`.  This is the single trusted
input of this module. -/
axiom bmobr_thm1_1_blanket (q a : ℕ) (x : ℝ)
    (hq3 : 3 ≤ q) (hq4 : q ≤ 10 ^ 4) (ha : a.Coprime q)
    (hx : (8 * 10 ^ 9 : ℝ) ≤ x) :
    |psiAP x q a - x / (q.totient : ℝ)| < x / (840 * Real.log x)

/-- Bridge (PROVED): at a natural argument the real-variable `psiAP` is exactly
the pool's filtered sum `sum x in range (n+1) with x % q = a % q, Lambda x`. -/
theorem psiAP_nat (q a n : ℕ) :
    psiAP (n : ℝ) q a
      = ∑ k ∈ Finset.range (n + (1 : ℕ)) with k % q = a % q,
          ArithmeticFunction.vonMangoldt k := by
  simp only [psiAP, Nat.floor_natCast]
  rw [Finset.sum_filter]

end Lib.Numerics
