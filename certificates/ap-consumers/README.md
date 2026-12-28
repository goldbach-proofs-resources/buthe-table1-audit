# How much of BMOR do the five consumers need?

The [pinned resources catalogue](https://github.com/goldbach-proofs-resources/goldbach-proofs/blob/2ba35ceefe4174302cc564c9f3b8bd14ba76667f/research/gaps.json)
contains five statements with the same leading hypothesis. It requires the
error in ψ(m;q,a) to be at most m/(840 log m) for every m ≥ 8 × 10⁹
and every reduced class with 3 ≤ q ≤ 105.

The following table gives sufficient hypotheses for the **unchanged conclusions**.
The last four remain conditional at every integer from the indicated cutoff onward.

| Consumer | Required BMOR range | What was checked |
|---|---|---|
| FixedApBmorReduction | None | Both the BMOR and non-unit hypotheses disappear. The error is at most 0.004901 n in place of 0.01 n. |
| FiniteCollarSignedBudget | m ≥ 2.3 × 10¹⁶ | All three clauses, including the signed integral and off-arc implication |
| FiniteMajorPhaseBmorThreeRanges | m ≥ 1.38 × 10¹⁷ | Same phase inequality. The intermediate bound allows every real frequency. |
| FiniteMajorBmorConditionalEnergy | m ≥ 1.38 × 10¹⁷ | Original integrated energy inequality and numerical bound |
| FinitePhaseBmorTailCost | m ≥ 2.69 × 10¹⁷ | The sum in the conclusion still starts at 8 × 10⁹. |

A single estimate from 2.3 × 10¹⁶ onward therefore suffices for all four conditional
consumers. This does **not** establish that estimate, relax the standalone
FixedApBmorPsi target or show the cutoffs are optimal. No numerical scan,
literature axiom or external verdict enters these proofs.

## Proof outline

1. [Progression.lean](Progression.lean) uses the ψ estimate internal to the
   existing theta certificate. For active rows its cost is 0.0049 n. Lifting
   a small odd modulus to twice the modulus costs at most log n. For
   10¹⁶ ≤ n < exp(exp(19/5)), log n ≤ 81 absorbs into the extra 0.000001 n.
   This works for every 1 ≤ q ≤ 105 and coprime a, with no a < q restriction.
   The challenge-only FiniteFixedProgressionUnitError already gives the
   original 0.01 n conclusion. The build below uses the ordinary theta file.
2. [coarse.py](coarse.py) specializes the same row evidence starting at
   A = 1.7 × 10¹⁵. The global ψ(x) ≤ 6x and the smaller denominator in the
   coefficient allowance each cost at most a factor of six. This gives
   0.0294 m on active rows and 0.03 m after lifting.
3. Write g(m) = ψ(m;q,a), c = 1/φ(q), D(m) = g(m) − cm.
   [MirrorCutoffs.lean](MirrorCutoffs.lean) pairs i and A−1−i.
   Monotonicity, nonnegativity and g(A) ≤ Ac + δ give
   2 Σ_{m<A} |D(m)| ≤ A((A+1)c + 2δ). This step needs only the upper bound at A.
4. [CollarPhase.lean](CollarPhase.lean) bounds twice the sum of |D| up to n.
   With cutoff K, U = 3 × 10¹⁷, V = 2 × 10¹⁸ and n ≥ 4 × 10¹⁸,
   its six contributions are bounded above as follows.

| Half-open interval | Upper bound on twice the sum |
|---|---|
| [0, A) | 0.57 A² |
| [A, 10¹⁶) | 0.03 (10¹⁶)² |
| [10¹⁶, K) | 0.004901 K² |
| [K, U) | U² / (840 × 36) |
| [U, V) | (V² − U²) / (840 × 40) |
| [V, n) | (n² − V²) / (840 × 42) |

The first three pieces require no BMOR. The last three apply the premise
with lower bounds for log m. [Sharper.lean](Sharper.lean) and
[Collar.lean](Collar.lean) apply the existing Abel identity with different
budgets. The collar requires the additional factor 5/6. [core.py](core.py)
factors the pinned collar proof through that phase estimate. [energy.py](energy.py)
substitutes the new major phase estimate into the energy proof.

## Reproduce

Use a trusted checkout of [goldbach-proofs at 2ba35ceef](https://github.com/goldbach-proofs-resources/goldbach-proofs/tree/2ba35ceefe4174302cc564c9f3b8bd14ba76667f)
with Lean 4.36.0 and the locked Mathlib revision
`fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. From this directory on Linux,
with dependencies already built, run

```sh
repo=/absolute/path/to/goldbach-proofs
python3 -B replay.py --repo "$repo" --sources-only
export LEAN_PATH="$(cd "$repo/lean" && lake env printenv LEAN_PATH)"
python3 -B replay.py --repo "$repo" --lean "$(cd "$repo/lean" && elan which lean)"
```

The first command is the CI check. It verifies pinned inputs, generates
the adapted proofs in a temporary directory and compares all eleven Lean
source hashes with [sources.json](sources.json). The second Python command
also compiles all sources in order and checks the axiom reports. Allow
time and memory for the original large theta and collar proofs. Warnings
in the pinned originals are expected.

[replay.py](replay.py) derives type checks from the catalogue. It tests the
unconditional fixed AP conclusion, changes only the leading cutoff for the
other four and derives the original types again. It also checks the related
FiniteMajorPhaseBmorTailCutoff variant with its original 3 × 10¹² start.
It accepts only propext, Classical.choice and Quot.sound in the printed
axiom lists. This is a research replay without a task submission.

## Source credits

All upstream inputs are read locally. The generators keep the original
files intact and the PR contains no copy of the large certificates.

* [123zdq, FixedApThetaHalfBudget](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/060ed3055)
  supplied the row evidence, the original ψ budget and the odd lift.
* [SuJiangSheng, FinitePhaseAbelTwoRanges](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/958df9ccf6c296f29b5f5dae6c8c2091478a06d5)
  supplied the phase identity.
* The adapted proofs are [runfengtsui's collar estimate](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/5691bb5c0766f19bc8993603d0c9666155a4e152)
  and [Xinchen Lee's energy estimate](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/4b25f0639238e6a2c15de94b712c42f01ea790bc).
* Earlier results include [李炎培's fixed AP bound](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/f91579eb0),
  [Liang Chengyuan's reduction](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/67854f215),
  [Hou Muyang's three ranges](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/fe9c11af3b8af62004a52e40f337301a2b80d8b3),
  [rachovsky's later cutoff](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/ebc2f0d63448dfdbc777abd3c39cfd7ab0b4c9c7)
  and [XBribo's tail cost](https://github.com/goldbach-proofs-resources/goldbach-proofs/commit/cab4ce979).
