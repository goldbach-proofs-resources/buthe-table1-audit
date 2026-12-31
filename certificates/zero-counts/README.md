# Independent zero counts for Büthe Table 1

The [v1 receipts](../../receipts/index.json) record `Nzeros = N(T1max)`.
Here `N(T)` counts zeta zeros with multiplicity for `0 < Im(s) ≤ T`.
[FLINT](https://flintlib.org/doc/acb_dirichlet/index.html) computes this integer
at each cutoff via [`arb.zeta_nzeros()`](https://python-flint.readthedocs.io/en/stable/arb.html#flint.arb.zeta_nzeros).
The verifier accepts only exact integer outputs. It runs on one thread and reuses
counts at shared endpoints.

The distinction matters. For `u = T/(2π)`, rounding the smooth term
`u(log u − 1) + 7/8` to the nearest integer misses seven of the 31 rows.
At row 4, `T = 52,800,000` gives 125,581,342 by rounding and **125,581,343**
by counting. The tests reproduce the comparison using 128-bit ball arithmetic.

## Reproduce from the repository root

Use a Python virtual environment. The recorded run used Python 3.13,
python-flint 0.9.0 and FLINT 3.6.0.

```sh
python -m pip install python-flint==0.9.0
python -m unittest discover -s certificates/zero-counts -v
python certificates/zero-counts/verify.py
```

The offline check compares all 31 rows at 29 distinct cutoffs. It verifies
the indexed SHA-256 hashes of the table and receipts using LF line endings
and cross-checks the row index, x, height, piece count and zero count.

For the full replay, download [Büthe's dissertation deposit](https://d-nb.info/1080561056/34).
The verifier accepts the outer download or the inner `3973-data.zip`.
It checks the raw SHA-256 of the inner archive and all four `.psb` files
against the receipt pins. No archive member is extracted to disk.

```sh
curl -fL https://d-nb.info/1080561056/34 -o dnb.zip
python certificates/zero-counts/verify.py --zip dnb.zip
```

## Full replay result

All **147 interpolation rounds** across **173 pieces** agree with the counts
at **55 distinct heights** including zero. Each round ends at
`executing trigs_interpol...`. Its pieces must share one band `(T0, T1]`,
and their logged counts must sum to `N(T1) − N(T0)`. Consecutive bands must
cover `(0, T1max]` without gaps or overlaps. Rows 29 and 30 each have 13
rounds of two pieces. For their first band the two counts sum to
`12,500,000,000 + 7,748,875,963 = N(6,442,450,944)`.

All 31 logged x intervals contain the full closed cells `[x, 2x]`.
Reading decimal strings as exact rationals gives
`mLo/100 < fmin < fmax < mHi/100` on every row.

This checks cardinalities and printed metadata. In a split band, the log
only permits an independent count for the whole band. The replay cannot
identify the zeros used by the original program or certify their precision,
weights, sums or error estimates. The bounds on ψ, including the 0.94√x
claim, still need separate justification. No Lean proof is asserted here.
