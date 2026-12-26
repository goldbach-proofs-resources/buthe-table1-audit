# Checkpoints for ψ in arithmetic progressions

[FixedApBmorPsi](https://github.com/goldbach-proofs-resources/goldbach-proofs/blob/2ba35ceefe4174302cc564c9f3b8bd14ba76667f/research/gaps.json#L26758-L26776)
asks for |ψ(n;q,a) − n/φ(q)| ≤ n/(840 log n) at every integer n ≥ 8 × 10⁹,
for 3 ≤ q ≤ 105 and every reduced class a. The sum includes n. The literature
reference is [Bennett, Martin, O’Bryant and Rechnitzer, Theorem 1.1](https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf#page=5).

**Status.** Lean proves a reduction. The scan supplies external numerical
evidence for the first interval. Two obligations remain in
`target_of_windows_and_tail` — prove the real inequalities in `WindowInputs`
inside Lean and prove `Focused 10000000001` for the infinite tail.
The scan never enters Lean as an axiom. The historical
[blanket assumption](../../batch/lean/Lib/Numerics/ApPsiBmor.lean) is untouched.

## Exact reduction

[ApPsiEndpoints.lean](ApPsiEndpoints.lean) proves `target_iff` for the frozen
statement. For any start T ≥ 3 the two bounding curves are nondecreasing.

* The upper test is needed at T and at every prime power strictly after T
  in the class.
* The lower test is needed at the **integer just before** each such jump.
  The sum is constant between jumps. Dirichlet's theorem supplies a future
  prime in the class, so the lower test has no missing last interval.
* For odd d with 3 ≤ d ≤ 51, the reduced lift modulo 2d is contained in
  the class modulo d, the weights are nonnegative and φ(2d) = φ(d).
  Keep the upper bound for d and the lower bound for 2d. Extend the latter
  to every integer before projecting back, since lifting can remove a power of two.

This removes 542 of 3,372 classes on each side (25 pairs of moduli).
There are 5,660 remaining signed classes instead of 6,744. These counts do
not quantify running time or bound the number of future jumps. The scan
deliberately tests all classes on both sides.

Related approaches in the resources toolkit include
[parity containment](https://github.com/goldbach-proofs-resources/goldbach-grh-circle-toolkit/blob/02169d1a4e8b835aa763f41694bb70f3e819f56d/lean/GoldbachCircleToolkit/DirichletMomentParityReductionKit.lean#L52-L94)
and [finite endpoint bounds](https://github.com/goldbach-proofs-resources/goldbach-grh-circle-toolkit/blob/02169d1a4e8b835aa763f41694bb70f3e819f56d/lean/GoldbachCircleToolkit/ExplicitChebyshevMertensKit.lean#L760-L793).

## Closed windows

For each [l,u] of width 200,000 between 8 × 10⁹ and 10¹⁰ let b = l/20160.
The two sufficient tests are

    ψ(l) + b ≥ u/φ(q)
    l/φ(q) + b ≥ ψ(u).

The Lean lemma `window` uses monotonicity of ψ and log n ≤ 24 on this band.
`first_band` covers the union, including 10¹⁰. The 10,000 windows share endpoints.

[ap_window.cpp](ap_window.cpp) sieves odd primes in blocks and adds 2
separately. Each pᵏ with k ≥ 2 contributes log p once at pᵏ. For each q
the first histogram with size divisible by q recovers the class sum by
adding disjoint bins. The scan counted 455,052,511 primes and 10,084
higher powers. All 67,440,000 signed tests passed. [margins.csv](margins.csv)
keeps the minimum left side minus right side in integer ticks for each q and side.
The smallest was 7,140,169,843,861 ticks (about 212,793.64) at q = 3,
a = 2, upper, [8,367,800,000, 8,368,000,000].

## Rounding and range

One tick is 1/S with S = 2²⁵. Each label W satisfies W ≤ S log p < W + 768.
The following is the arithmetic argument for the implementation.

1. Put e = ⌊log₂ p⌋, G = 2¹⁶ and m = ⌊Gp/2ᵉ⌋. Replacing the normalized
   mantissa by m/G loses less than S/G = 512 ticks by log(1+x) ≤ x.
2. For log(m/G) and log 2 use z = (m−G)/(m+G) ≤ 1/3 and the first 12
   odd terms of 2 atanh z. Set B = 2³⁰, Z = ⌊Bz⌋. The error Bzʲ−t in the
   downward approximation starts below 1. Two successive multiplications by
   Z/B with floors take an error E < 3 to at most E/9 + 2/3 + 1/3 + 1 < 3.
   Each floored division by j thus loses less than 4 B-scaled units.
   The omitted terms contribute at most 2B/(3²⁵ × 25 × (1−1/9)) < 1.
   The total loss per series is below 97 B-scaled units.
3. Since e ≤ 33 and B/S = 32, the combined loss including the final
   floor is below 512 + 34 × 97/32 + 1 < 617 ticks. The upper test adds
   768 × (⌊u/q⌋ + 1) ticks, covering every possible occupied position.
   The scanner rounds b and l/φ down and u/φ up.
4. The histogram sums are at most 10¹⁰ × 24 × S. Even adding the largest
   slack and budget leaves the operands and signed differences below 2⁶³
   in absolute value. The log products fit below 2⁶⁰ and pG below 2⁵⁰.
   Extending the scan requires checking these bounds again.

## Reproduction

Run `python3 verify.py` here with Python 3 and a C++20 g++. It rebuilds in a
temporary directory, tests all classes at 200,000 against a separate direct
sieve in Python, checks sample weights with libm, then replays the entire
integer scan and compares the 206 rows. The CI job covers this computation.

To check the proofs use Lean 4.36.0 and Mathlib
`fc4f59e577feb1a4956671bc04ac18aaaf8cd842` from the
[pinned resources project](https://github.com/goldbach-proofs-resources/goldbach-proofs/tree/2ba35ceefe4174302cc564c9f3b8bd14ba76667f/lean).
With its dependencies built, start in this directory on Linux and run

```sh
project=/absolute/path/to/goldbach-proofs/lean
export LEAN_PATH="$PWD:$(cd "$project" && lake env printenv LEAN_PATH)"
lean +leanprover/lean4:v4.36.0 -j2 -o ApPsiEndpoints.olean ApPsiEndpoints.lean
lean +leanprover/lean4:v4.36.0 -j2 Verify.lean
```

[Verify.lean](Verify.lean) uses definitional equality to compare the target
against the frozen type. The three axiom reports should list only
`propext`, `Classical.choice`, and `Quot.sound`.
