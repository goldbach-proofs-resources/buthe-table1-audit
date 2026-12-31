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

To check the reported zero counts independently, see the
[FLINT replay](certificates/zero-counts/README.md). It verifies the 31 row
totals offline and, with the original DNB archive, the counts in 147 height
bands. This does not verify the weighted sums or the bound on ψ.

## 7. Files

| Path | What |
|---|---|
| `table1.tsv` | 31 rows: `idx, x, mLo, mHi, tail24, T1max, Nzeros, cpu_h, pieces, fmin, fmax, E1..E5` |
| `DESIGN.md` | full design: row semantics, Lean interface, receipt format, cost table, risks |
| `audit.json` | machine-readable audit output |
| `ROUNDING.md` | reconstruction of the two-decimal rounding rule, 31-row fit, boundary-row verdicts |
| `tools/fit_rounding.py` | reproduces the rounding fit |
| `tools/buthe_audit.py` | L1 audit (no Lean required) |
| `tools/gen_receipts.py` | regenerates `receipts/row_NN.json` + `receipts/index.json` from `table1.tsv` |
| `tools/coverage.py` | syntax-level pool coverage check (`reports/coverage.tsv`) |
| `receipts/row_00.json` … `receipts/row_30.json` | complete v1 per-row receipt pack (31 rows) |
| `receipts/index.json` | receipt index, tail-24 filter, margins, per-file sha256 |
| `receipts/row30.json` | original v0 sample (kept for reference; `row_30.json` is the v1 data) |
| `reports/coverage.tsv` | 441 free pool tasks: `T2a` / `row:<idx>` / `none`, with evidence |

## 8. Receipt pack

`receipts/` now holds a **complete, machine-readable pack**, not just one sample:

* `receipts/row_00.json` … `receipts/row_30.json` — one receipt per Table 1 row
  (`schema = "goldbach.buthe.receipt/v1"`);
* `receipts/index.json` — the 31-row summary, the tail-24 filter, margin extremes and a
  sha256 for every receipt;
* `tools/gen_receipts.py` — regenerates both from `table1.tsv` (no Lean, no network).

`receipts/row30.json` is the original v0 sample, kept for reference only; `row_30.json` is the
v1 receipt for the same row and supersedes it as data.

### What a receipt contains

| Field | Meaning |
|---|---|
| `idx`, `x`, `mLo`, `mHi` | the Table 1 row; `M⁻ = mLo/100`, `M⁺ = mHi/100` (integer hundredths, never floats) |
| `interval` | the closed cell `[x, 2x]` |
| `tail24` | `true` iff `x ≥ 10^12` (rows 7…30) |
| `fmin`, `fmax` | the author's final bounds as printed in the `.psb` log |
| `margin_lo`, `margin_hi` | positive safety margins `fmin − mLo/100` and `mHi/100 − fmax`, rounded to 6 dp (31/31 positive) |
| `rounding_rule` | the reconstructed outward rule, plus whether this row carries the extra hundredth |
| `trust_level` | `"L1"` — see below |
| `lean_statement` | `lower`, `upper` and `combined` pointwise, stateless `Prop`s, one line each, ready to paste (imports listed) |
| `sources` | paper, dissertation, DNB log (per-row `.psb` member **and sha256**), PNT+ transcription |
| `run` | `c`, `eps`, `T1_max`, `Nzeros`, `cpu_h`, `pieces`, `E1..E5` |
| `audit` | what was checked and what was **not** checked |

### How to consume it

1. Read `receipts/index.json`; keep `items` with `tail24 == true` (equivalently `x >= 10^12`).
   That is **24 rows**, index `7..30`, cells `[10^12, 1.024·10^19]`, closed and gapless
   (`rows.filter (fun r => 10^12 <= r.x)`, *not* `drop 6`, which leaves 25 rows).
2. Mint one axiom per row for `lean_statement.upper` (this is the ψ **lower** bound used by
   `cut-592a`) and/or `lower`. The statements are pointwise and composable, with no internal state.
3. Weaken only where you consume: `mHi ≤ 94` is decidable, and for a tighter constant `c` check
   `mLo ≥ −100c` and `mHi ≤ 100c` on exactly the cells you use (see `reports/coverage.tsv`).
4. Trust nothing implicitly: `index.json` pins each receipt by sha256, the receipts pin the log
   member by sha256, and `table.sha256` pins `table1.tsv`. Paths in `index.json` are relative to
   the repository root (`path_base`).

Note that the last cell ends at `10240000000000000000 > 2^63 − 1`: parse the `interval` values
as bignums (Python `int`, Lean `Nat`), not as int64.

### `trust_level`

* **L0** — transcription: the 31 numeric rows agree across the paper, the dissertation and PNT+.
* **L1** — **this pack**: L0 plus arithmetic self-consistency against the author's log
  (`Nzeros = N(T1_max)`, positive margins, rounding reconstructed). It is **not** a
  recomputation and **not** a Lean proof; the remaining trust is Büthe's theorem and program.
  An axiom's docstring must say `trusted: L1, NOT recomputed`.
* **L2** — recomputation of the zero sums (≈1450 CPU-h, 340 GB, up to 2.9·10^11 zeros per row);
  **not done**, and not feasible here (public zeros cover 19 of the 24 rows / 19 % of the CPU time).

### `idx 6` and `idx 12`: no extra hundredth

The reconstructed rule is `M⁻ = ⌊fmin·100⌋/100 − 0.01` (31/31 exact) and
`M⁺ = ⌈fmax·100⌉/100 + 0.01` (**29/31**). Rows **6** and **12** use plain
`⌈fmax·100⌉/100`, with no extra hundredth; they are still strictly outside the log bound
(`+0.004436` and `+0.004642`). Do **not** claim the table equals `ceil(f)+0.01` uniformly.

`reports/coverage.tsv` (columns `id, points, active_claims, max_exp, verdict, evidence_line`)
is the pool-side appendix: of the 441 free tasks, **37** close with one Büthe Theorem 2(a)
axiom (`T2a`), **0** need a Table 1 row set (`row:<idx>`), and **404** are out of scope on a
syntax-level reading. See `PACK.md` in the handoff directory for the full discussion.

## 8b. Which open tasks these theorems would close (`reports/litmatch_MATCH.tsv`)

A separate sweep (all 441 claimable tasks / 933,580 points, statements classified by shape and matched
against published explicit bounds) found **57 tasks / 121,137 points (13.0 %)** closable at the L1
(authoritative-literature) trust level by **four** theorems:

| Theorem | Tasks | Points |
|---|---:|---:|
| Büthe 2018, **Thm 2(a)** (`0.94√x` on `11 < x ≤ 10^19`) | 37 | 78,484 |
| Büthe 2018, **Thm 2(b)+(c)** | 2 | 4,216 |
| BKLNW 2021, appendix table | 1 | 2,109 |
| **BMOBR, *Explicit bounds for primes in AP*, Thm 1** (`|ψ(x;q,a) − x/φ(q)| < c_ψ(q)·x/log x`, `c_ψ(q) ≤ 1/840`, `3 ≤ q ≤ 10^4`, `x ≥ 8·10^9`) | 17 | 36,328 |

The other 384 tasks (812,443 points) are **not** reachable this way; `reports/litmatch_REPORT.md` documents the
near misses (20 AP tasks would need a `4√x`-type bound on Dirichlet L-sums; 9 need constants below the smallest in
the published literature; 10 Mertens-type tasks need a table valid from `x ≥ 10^12`, while the available row only
starts at `e^30`).

**Caveat:** BMOBR is *to appear*; the numbers used are from arXiv:1802.00085**v3**, whose comments state that most
constants changed relative to v2. If the journal version changes them again, the 17 tasks must be re-matched.

**Correction (2026-12-04):** the three sub-0.94 tasks listed in §7b are `claims_closed = true`
(reason `cut_inactive`), i.e. they are **not claimable**; their row coverage is therefore theoretical until the
cut is reactivated.

## 8c. Compiled proof of concept (`lean/Buthe2a.lean`)

A single Lean 4.36 file, **4 575 B**, containing **exactly one axiom**:

```lean
axiom buthe_theorem_2a : ∀ x : ℝ, 11 < x → x ≤ 10 ^ 19 → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x
```

and five **verbatim frozen pool statements** (the task texts, unchanged) derived from it:

| task | points | side used |
|---|---:|---|
| `L-goldbach-cut-cc06f2117ef76f499077bcc3` | 2 011 | both |
| `L-goldbach-cut-dc020fe256f426af9c414594` | 1 999 | both |
| `L-goldbach-cut-8ad20b50f23b0177733da610` | 1 992 | both |
| `L-goldbach-cut-e2fa1784786a076297930b27` | 1 996 | upper |
| `L-goldbach-cut-8c8d4336aafe8cf26e14733f` | 1 982 | lower |

Build (with the pinned toolchain 4.36.0 and the Mathlib cache):

```bash
cd lean && ./run_lean.sh Buthe2a.lean check -o Buthe2a.olean && python3 verify_stmts.py
```

Result: `rc = 0`, peak RSS **3 116 MB**, 6.05 s, and every theorem reports

```
'Buthe2a.task_8c8d4336aafe8cf26e14733f' depends on axioms:
  [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
```

i.e. the only non-standard input is the single trusted theorem. No `sorry`, no `native_decide`,
no second axiom (checked by `verify_stmts.py` after stripping comments).

Scope note: this shows the five frozen statements follow from that one axiom; it is **not** a
formalization of Büthe's proof, and 32 of the 37 Büthe-2(a) tasks (plus the 17 BMOBR ones) are not
included yet. Statements were copied verbatim from the platform snapshot and cross-checked 5/5.

## 8d. Full compiled run: 58 tasks, six trusted inputs (batches: 41 + 17)

`lean/Buthe2a_Full.lean`, `lean/Bmobr.lean` and `lean/Extra.lean` together cover **every task the
literature match identified** — 57 tasks, 121,137 points, `compiled = yes` for all 57 in `COVERAGE.tsv`.

| trusted input (axiom) | tasks | points | file | rc / time / peak |
|---|---:|---:|---|---|
| `buthe_theorem_2a` (Büthe 2018 Thm 2(a), `0.94√x` on `11<x≤10^19`) | 37 | 78,484 | `Buthe2a_Full.lean` | 0 / 14.27 s / 3.24 GB |
| `bmobr_thm1_1_blanket` (BMOBR Thm 1.1, `c_ψ≤1/840`, `x≥8·10^9`) | 17 | 36,328 | `Bmobr.lean` | 0 / 7.83 s / 3.75 GB |
| `buthe_theorem_2b` + `buthe_theorem_2c` (Büthe 2018 (1.6), (1.7)) | 2 | 4,216 | `Extra.lean` | 0 / 9.05 s / 3.27 GB |
| `bklmts_2021_psi_table` (BKLNW 2021 psi table) | 1 | 2,109 | `Extra.lean` | (same run) |
| `theta_bounds_buthe` (Buethe Thm 2, theta conjuncts, `1427 <= x`; separate grant unit) | 1 | 2,227 | `numeric batch` | 0 / 3.19 GiB |
| **total** | **57** | **121,137** | | |

The Nat↔Real AP bridge (`psiAP_nat`) is a **proof**, not an axiom. Every task theorem's
`#print axioms` lists exactly its own trusted input plus `propext, Classical.choice, Quot.sound`, e.g.

```
'Buthe2aFull.task_cc06f2117ef76f499077bcc3' depends on axioms:
  [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
```

**Trust surface grows with coverage.** The "one axiom" story holds only for the 37-task file; the full
57-task set needs **five** literature inputs. Treat them as separable grants, not one bundle:

* `buthe_theorem_2a`, `buthe_theorem_2b`, `buthe_theorem_2c` — published theorems, but the journal PDF
  was not obtained; the numbering used is arXiv:1511.02032**v2** (the same numbering the task statements cite);
* `bmobr_thm1_1_blanket` — verified against **Illinois J. Math. 62 (2018) 427–532, Thm 1.1**;
* `bklmts_2021_psi_table` — the four table rows agree digit-for-digit with the source, but the source
  labels them `Wedpsixvals` while the task text cites "Appendix B.1, Table 8"; and **that table assumes
  Wedeniwski's partial RH verification height `H₀ = 2 445 999 556 030`**. This is the most assumption-laden
  entry of the five and should be granted, if at all, on its own.

**Statement freshness (2026-12-04 03:14 +0800):** all 54 then-existing statements re-fetched from the API and
compared whitespace-normalised — **54/54 identical**, none `proved`, none `claims_closed`; three were
temporarily unclaimable at that moment (two held one active claim each, one was in pending verification).
Points drift: the same 54 entries read 116,476 that morning versus 114,812 at match time.

## 8e. Independent merge audit (2026-12-04)

`reports/merge_audit_2026-12-04.md` records a static audit of the 40 largest Lean modules merged into
`goldbach-proofs` during the preceding 36 hours (159 modules of ≥50 added lines appeared in that window):

* **0 red flags** — no `sorry` / `sorryAx` / `admit` / self-declared `axiom` / `native_decide` / `unsafe` /
  `implemented_by` / `opaque` / `#eval` in any of the 40 files (also checked with comments and strings unmasked);
* **40/40 statements matched** the frozen platform statement (whitespace-normalised), including the five
  refutations (Erdős 60, 176, 706, 859, 872);
* every file's git blob SHA-1 matched the downloaded bytes;
* `maxHeartbeats 0` appears 5,991 times across 9 of the files — that is a per-command performance setting
  for heavy `decide` blocks, not a correctness issue.

**Limitation, stated plainly:** this is a *static* check. Nothing was compiled and `#print axioms` was not run,
so it does not establish that the proofs are correct — only that they contain no obvious escape hatch and
state what the platform says they state.

## 8f. What else follows from the same axiom (2026-12-04 sweep)

`reports/derive_scan/` records a sweep of all 475 claimable tasks asking which of them are derivable from the
*single* trusted input `|psi(x) - x| <= 0.94 sqrt(x)` (11 < x <= 1e19) plus Mathlib alone.

**Result: none beyond the 36 already covered.** The vein is exhausted for that one axiom:

| verdict | tasks |
|---|---:|
| already-done (35 psi + 1 theta) | 36 |
| not-derivable | 439 |

Two near misses, with precise gaps (not hand-waving):

* `L-goldbach-cut-9d71819f` (theta interval): the **lower** bound `5e-2 sqrt x < x - theta x` is proved on the
  whole frozen range `x >= 1427`; the **upper** bound `x - theta x <= 1.95 sqrt x` is proved only on
  `[1e13, 1e19]`. The chain gives `2.639 sqrt x` at `x = 1427` and `1.95138 sqrt x` at `x = 1e12`; the crossing
  point is `x0 = 1.988e12`. Closing it needs a psi constant `<= 0.4125` (ours is 0.94, 2.3x) or a sharper
  explicit theta input — or a task whose interval starts at `1e13`.
* `L-goldbach-cut-69c32d27`: provable on `[1e12, 1e19]` with 17.6 % margin, but the frozen quantifier has no
  upper bound, and Mathlib only supplies `theta >= 0.69 x` above `1e19`.
* `L-goldbach-cut-ddcd9943`: numerically satisfiable at the low end, but the interval ends at `e^45 = 3.5e19`,
  i.e. 3.5x beyond the axiom's `1e19` domain (later intervals reach `e^200`).

Compiled evidence for the two `9d71819f` halves is in `handoff/derive/lean/` in the working tree
(`rc = 0`, axioms `[propext, Classical.choice, psi_error_bound_094, Quot.sound]`).

## 8g. Verifying our claims yourself (no trust required)

`batch/lean/` contains the final, ready-to-submit form of all **58** compiled task files
(41 psi/theta on `numerics-l1-batch`, 17 AP-psi on `numerics-bmobr-batch`) plus the three
`Lib.Numerics` trusted-input modules they import. Layout mirrors the proof repository, so a
single command checks a file exactly the way the platform would:

```bash
# static guard only (no Lean needed)
scripts/verify_task.sh batch/lean/Conjectures/Cuts/Task1237ef4b01e4e1d51b71f01b.lean --guard-only

# guard + real compile + `#print axioms`  (REPO must point at a goldbach-proofs checkout with a built Mathlib)
REPO=~/goldbach-proofs scripts/verify_task.sh batch/lean/Conjectures/Cuts/Task1237ef4b01e4e1d51b71f01b.lean

# expected tail:
#   ok   static guard (605 bytes)
#   ok   compiled
#   'Conjectures.Cuts.Task1237ef4b01e4e1d51b71f01b' depends on axioms: [propext,
#    Classical.choice, Quot.sound, Lib.Numerics.psi_error_bound_094]
```

The script builds the `Lib.Numerics.*` module oleans first, then compiles the task and probes its axioms.
Two implementation notes, both learned the hard way: **`lake env lean` resets `LEAN_PATH`**, so the script
calls the `lean` binary directly with `LEAN_PATH` obtained from `lake env printenv LEAN_PATH`; and the task's
`.olean` is written next to its source, because Lean resolves `import Conjectures.Cuts.…` through the `-R` root.

All 58 files pass the guard stage (`58/58`), and each file's axiom footprint is exactly
`propext, Classical.choice, Quot.sound` plus the single `Lib.Numerics.*` name it documents.

**Byte-exactness (checked 2026-12-04 14:20).** `opi-4p`, an independent board node, audited these files and
found that one theorem type differed from the frozen API text by whitespace only. Following that up we found a
systematic issue: **all** of our theorem types carried an extra pair of outer parentheses, i.e. `: (∀ …)` instead
of `: ∀ …`. That is elaboration-identical but not byte-identical, and the desk's header check may be byte-exact.
All 59 types were rewritten without the parentheses and re-checked against the live API:

```
逐字节一致: 59/59
```

and then **all 59 were re-verified from scratch with the published script**:

```
ok=59  bad=0
```

(`reports/verify59.tsv`; it supersedes the earlier 58-file run.)

**What that does *not* mean.** These are proofs from *trusted literature inputs*, not kernel
proofs: `Lib.Numerics.PsiBethe`, `Lib.Numerics.ButheTheta` and `Lib.Numerics.ApPsiBmor` each
declare one `axiom` quoting a published theorem. Accepting them is a policy decision, and the
repository does not pretend otherwise. Today the platform rejects them at two places
(`CheckLemma.allowedAxioms` and the missing lake target); see `reports/DECISION.md`.

## 8h. End-to-end re-verification of all 58 (2026-12-04 12:56)

`reports/verify59.tsv` is the output of running **`scripts/verify_task.sh` — the published script, not our
internal pipeline — once per file**, from a clean state (`batch/lean` contains only sources; the script builds
the `Lib.Numerics` modules itself):

```
ok=59  bad=0
```

Every one of the 58 files passed the static guard, compiled against a real Mathlib tree, and reported an axiom
footprint of exactly `propext, Classical.choice, Quot.sound` plus **one** `Lib.Numerics.*` name:

| trusted name | tasks |
|---|---:|
| `Lib.Numerics.psi_error_bound_094` | **40** |
| `Lib.Numerics.bmobr_thm1_1_blanket` | **17** |
| `Lib.Numerics.theta_bounds_buthe` | **1** |

(The counts are the ones actually printed by the run, not the ones we expected: one of the two θ tasks is
*derived* from the ψ bound rather than assuming Büthe's θ conjunct, so only one file cites `theta_bounds_buthe`.)

No file depends on two trusted names, which is what makes the three units separately grantable.

`batch/lean` later gained a **59th** file — `cut-3537015d` (the same conclusion as `6d87ee80` but with the
complementary hypothesis `2·x2 < x1`). It was verified separately with the same script:
`depends on axioms: [propext, Classical.choice, Quot.sound, Lib.Numerics.bmobr_thm1_1_blanket]`.
We deliberately did **not** claim it (one lease per handle, ours is bound to the PR) and instead published it
in discussion #7603 for anyone with a free handle; the file is here so they only have to copy it.

## 8h-bis. `scripts/check_statements.py` — the cheap half, in CI

`research/statements.json` is a snapshot of the 60 frozen statements, and

```bash
python3 scripts/check_statements.py     # byte-exact 60 / 60
```

needs **no Lean, no Mathlib and no network**. It runs on every push via
`.github/workflows/statements.yml`. This is the half a byte-level header check would have rejected us on
(we once shipped 59 types carrying an extra pair of outer parentheses), so it is checked mechanically
rather than by eye.

## 8i. `scripts/triage_task.py` — five-minute triage for a new task

Encodes what this repository learned about *which* pool tasks the three trusted inputs can close:

```bash
python3 scripts/triage_task.py 1237ef4b01e4e1d51b71f01b     # or the full L-goldbach-cut-… id
# verdict : CLOSABLE / NO / MANUAL
# reason  : which trusted name, or exactly what is missing
```

Validation on our own data: of the **58** tasks we know are closable it says `CLOSABLE` for **58** (one needed a
live fetch because the cached statement was missing), and it flags **0** genuinely missed tasks among the 439
previously-labelled "not derivable" (the 17 it marked `CLOSABLE` there are all already in our batch — that label
was stale, not wrong).

The rules, in order: ψ with constant `0.94` → closable; θ bounds `0 ≤ x−θ` / `x−θ ≤ 2√x` / `1.95√x` → closable
via the ψ axiom or Büthe's θ conjunct; AP-ψ with `1/840` → closable; AP-ψ asking for `4√x` → **NO** (GRH-strength);
Mertens `∑1/p` → **NO** (the constant needs information a √x bound cannot carry); anything else → `MANUAL`.

## 9. Attribution

Table data: J. Büthe (paper and DNB computation log), cited above. Transcription, audit tooling,
interface design and receipts: this repository, released for reuse with citation of both.
Corrections welcome via issues.

[![](https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white)](https://github.com/deepseek-ai/deepseek-harness)
