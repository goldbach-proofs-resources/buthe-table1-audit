# Büthe Table 1 — transcription, provenance audit, and a composable Lean interface proposal

This repository collects, for the [`goldbach.tech`](https://www.goldbach.tech/) formalization project:

1. a **machine-readable transcription** of Table 1 from Büthe's *An analytic method for bounding ψ(x)* (`table1.tsv`),
   cross-checked against three further sources, including the author's **original computation log**;
2. a **provenance audit** script (`tools/buthe_audit.py`, exit 0) and its output (`audit.json`);
3. a **design proposal** for turning the table into a Lean-checkable *trusted numerics* package with
   **composable, pointwise** row statements (`DESIGN.md`), plus a sample per-row receipt (`receipts/row30.json`).

Written to answer discussion
[`#7876`](https://github.com/CGandGameEngineLearner/goldbach-proofs/discussions/7876)
(reduction of `L-goldbach-cut-592a088bd055a12a970a181b` to a tail table).

## 1. What the table says

Each row is `(x, M⁻, M⁺)` and asserts, **on the closed interval** `t ∈ [x, 2x]`,

```
M⁻ ≤ (t − ψ(t)) / √t ≤ M⁺ ,
```

with `M` given to **two decimals** (i.e. integer hundredths), `x ∈ {10¹⁰·2ⁱ (i≤6), 10¹²·2ⁱ (i≤6),
10¹⁴·2ⁱ (i≤6), 10¹⁶·2ⁱ (i≤9)}` — 31 rows in total, the last one reaching `2x = 1.024·10¹⁹`.

Two easy transcription errors, both avoided here:

* the normalisation is **`(t − ψ(t))/√t`**, not `(ψ(t) − t)/√t`; flipping the sign swaps upper and lower bounds;
* the **24-row tail** is `rows.filter (x ≥ 10¹²)` (equivalently `drop 7`), **not** `drop 6`
  (`drop 6` leaves 25 rows starting at `6.4·10¹¹`).

## 2. Provenance

| Source | Reference | Role |
|---|---|---|
| Paper | J. Büthe, *An analytic method for bounding ψ(x)*, **Math. Comp. 87 (2018) 1991–2009**, DOI [10.1090/mcom/3264](https://doi.org/10.1090/mcom/3264); arXiv:[1511.02032v2](https://arxiv.org/abs/1511.02032) §6 Table 1 | row semantics, printed values, cost statement |
| Dissertation | URN [urn:nbn:de:hbz:5n-39732](https://nbn-resolving.org/urn:nbn:de:hbz:5n-39732), Tabelle 4.1; **Anhang B** = computation log | same author, same data (not independent) |
| Original log | DNB deposit `3973-data.zip` (public) | per-row `T1`, zero counts, CPU, `f` extrema, `E1..E5` |
| Independent transcription | [`PrimeNumberTheoremAnd`](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd) `IEANTN/Buthe.lean` (`table_1`, `eq_6_2`, `theorem_2a`) | third-party cross-check |

All 31 numeric rows agree across these sources.

## 3. Rounding (resolved) and what this repository still does **not** claim

**Update 2026-12-04:** the two-decimal rounding question is now settled — see [`ROUNDING.md`](ROUNDING.md).

* The paper, the dissertation (§4.4, Tabelle 4.1, Anhang A/B) and the author's log README do **not** state a
  rounding rule in words.
* From the author's original log it can be reconstructed: the printed values are rounded **outwards**.
  31/31 upper bounds satisfy `M⁺ ≥ ⌈fmax·100⌉/100` and 31/31 lower bounds satisfy `M⁻ ≤ ⌊fmin·100⌋/100`;
  a nearest-rounding rule is excluded (13/31 upper and 15/31 lower entries would then fall *inside* the computed bound).
  The empirical rule is `M⁻ = ⌊fmin·100⌋/100 − 0.01` (31/31) and `M⁺ = ⌈fmax·100⌉/100 + 0.01` (29/31).
* The apparent contradiction between the 0.0044–0.0195 margin and the printed `E1..E5` of 0.07–0.5 is resolved:
  the log field `f` is already the **final** bound and already contains `ΣE`; the 0.0044–0.0195 gap is the
  rounding margin, not an error budget.
* The four rows that touch a downstream constant are all **strictly inside** it
  (`idx 30`: 0.94 vs 0.920769; `idx 4`: −0.88 vs −0.864114; `idx 5`: −0.88 vs −0.864913; `idx 6`: −0.66 vs −0.643169).
* Two upper-bound rows (`idx 6`, `idx 12`) carry no extra hundredth but still lie strictly outside
  (`+0.004436`, `+0.004642`), so do **not** claim the table equals `ceil(f)+0.01` uniformly.

What is still **not** claimed:

* **The table is not recomputed here.** Reported total: ≈ **1450 CPU-hours**, **340 GB** peak memory,
  zeros up to height **8.158·10¹⁰** (largest single row: 2.8937·10¹¹ zeros; **1.651·10¹²** summation terms;
  2.3–4.6 TB of zero data). Public zero data (LMFDB, 1.038·10¹¹ zeros, ≈ height 3.06·10¹⁰) covers 19 of the
  24 tail rows and only **19 %** of the CPU time; the five most expensive rows (81 %) lie beyond public coverage.
* Therefore the table can only serve as a **literature-level (L1) trusted input**: the remaining trust is in
  Büthe's theorem and its program, not in the two decimals.

## 4. The cheapest route is not the 24 rows

Büthe's **Theorem 2(a)** already states `11 < x ≤ 10¹⁹ ⇒ |ψ(x) − x| ≤ 0.94√x`.
A single trusted axiom of that theorem closes `cut-592a088b` — and every other task whose
constant is `0.94` and whose range lies inside `(11, 10¹⁹]` — by one `abs_le` projection.
The 24 rows are needed only for constants **below** `0.94`, or when a per-row auditable numeric
asset is wanted. See `DESIGN.md` §3.2.

## 5. Interface proposal (why pointwise matters)

The project's own experience (discussion #7341) is that **composable pointwise statements** cut well,
while statements carrying exact internal state force every block onto one chain. So each row should be

```lean
structure Row (x : ℕ) (mLo mHi : ℤ) where
  upper : ∀ t ∈ Set.Icc (x : ℝ) (2 * x : ℝ),
            (t - Chebyshev.psi t) / Real.sqrt t ≤ (mHi : ℝ) / 100
  lower : ∀ t ∈ Set.Icc (x : ℝ) (2 * x : ℝ),
            (mLo : ℝ) / 100 ≤ (t - Chebyshev.psi t) / Real.sqrt t
```

with one axiom + one receipt per row. `receipts/row30.json` is a sample receipt format
(`sha256`, source, recomputation command, coverage interval).

## 6. Reproduce the audit

```bash
python3 tools/buthe_audit.py        # exit 0 = all 31 rows mutually consistent across sources
```

## 7. Files

| Path | What |
|---|---|
| `table1.tsv` | 31 rows: `idx, x, mLo, mHi, tail24, T1max, Nzeros, cpu_h, pieces, fmin, fmax, E1..E5` |
| `DESIGN.md` | full design: row semantics, Lean interface, receipt format, cost table, risks |
| `audit.json` | machine-readable audit output |
| `ROUNDING.md` | reconstruction of the two-decimal rounding rule, 31-row fit, boundary-row verdicts |
| `tools/fit_rounding.py` | reproduces the rounding fit |
| `tools/buthe_audit.py` | L1 audit (no Lean required) |
| `receipts/row30.json` | sample per-row receipt |

## 8. Attribution

Table data: J. Büthe (paper and DNB computation log), cited above. Transcription, audit tooling,
interface design and receipts: this repository, released for reuse with citation of both.
Corrections welcome via issues.

[![](https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white)](https://github.com/deepseek-ai/deepseek-harness)
