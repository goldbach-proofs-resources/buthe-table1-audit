# The 0.94 interval-certificate format, reconstructed and validated

The board's `ψ(x) − x ≤ 0.94√x` tasks above `10¹¹` are being closed on main by *interval certificates*:
a Lean module encoding enough data for the kernel to re-derive a rigorous bound over a range,
with `ChebyshevRangeA94d` as the framework. The generator that produces those modules is **not in the
public repository**, so this directory reconstructs the format from the modules themselves and validates
the reconstruction against the real data.

**Everything below was verified against `main` on 2026-12-05**; the scripts and the validation tables are here.

## 1. What a certificate actually stores

Not a prime table and not a table of ψ values. One record covers **201,326,592 numbers** and stores:

1. four `accum` endpoint integers (upper/lower bounds of the walk endpoint);
2. one 4-bit width code per slot (64 slots per record);
3. parameters for the kernel's computation plan (bank shards, page handles, group states).

Primes, rough numbers, log labels and moments are **recomputed by the kernel** from those parameters.
That is why the files are small and why `decide` is expensive.

## 2. The sieve (fully reconstructed)

```
sieve a = mask XOR (mask AND raw (a/6)),   mask = 2^(2^20) − 1
raw b   = ⋁_{i<49} ( pat6Fast (2^20 + 2·P_i, g_i) >>> 2·(b mod P_i) )
```

49 groups of primes (3 triples + 45 pairs + 1 singleton) whose `P_i` are products of the 100 primes
`5 ≤ p ≤ 562`; each mask has strict period `2p` and only two hot bits `{j1, j5}`, with the seed given by
the two solutions of `p | A + 3j + 1 + (j mod 2)`. Together they are exactly the 562-rough numbers of
`val6 a j = a + 3j + 1 + (j mod 2)`. Full per-group table: `bank/SIEVE_GROUPS.tsv`; derivation with line
numbers: `bank/SIEVE.md`.

## 3. The correction (fully reconstructed)

`corr4 = 3S·P2 − 2S·P3 + 1.5S·P4` is **not** a prime-power or a log-linearisation term: it is the
**rough-composite inclusion–exclusion**

```
ψ = (rough log-sum) − P2/2 + P3/3 − P4/4 + missedPowers
```

with `P2 ↔ p·q`, `P3 ↔ p·q·r`, `P4 ↔ p·q·r·s` (non-zero from `563^4 = 1.0053e11`, hence absent in the
earlier W11b modules and present from Psi14 on). Small prime powers belong to `missedPowers` and are **not**
part of `corr4`. Derivation with line numbers: `corr/MATH.md`.

## 4. Validation of the reconstruction

| item | result |
|---|---|
| sieve, bit level | **identical** on 2²⁰ bits, 6 different starts (incl. `A0` and the next two record starts) |
| slot counts | all **64** slot counts equal between two independent implementations |
| walk endpoints | **249/249** records hit: `r0 = 12,070,157,912,173,741.95` sits at relative position **0.5000001** of its certificate interval; worst deviation **2.23e-7** of the half-width |
| `corr4(A)` | independent `238,219,210,509,480,502.447` vs `238,219,219,334,946,569.2` derived from `Holds`, relative **3.70e-8** |
| `accum(A)` | `489,912,010,878,868,417` inside `[489,911,634,653,455,757, 489,912,404,755,213,210]`, relpos **0.48854** |
| `8corr4(A0)` | inside `[LOW8, UP8]` of width **3.75e-7** |
| four-term necessity | the three-term version falls **below LOW8 by 4.4 interval widths** ⇒ the `P4` term is required |
| label vs product path | `N2` +2296, `N3` +1542, `N4` **bit-identical** |

Scripts: `bank/py`, `bank/c`, `corr/src`, `walk/gen`. Tables: `bank/CHECK.tsv`, `corr/CHECK.tsv`.

## 5. Measured costs

| quantity | measured |
|---|---|
| one record, walk half | **2.85 s** single-core C (201,326,592 numbers, 1.78e7 rough atoms) + **237.56 B** |
| one record, correction half | ~**78 s** per record naive (bank 58 s / 1.76 GB once, then 0.6 s/key × 128 keys, plus P2/P3/P4) |
| kernel budget | measured throughput ≥7.4e7 numbers/s ⇒ a 2,700 s module holds ~950 records (bytes would allow 8,824) |
| `[1e12,2e12]` | 4,967 records / 1.423e7 keys / 1,424 pages; **naive generation 81 core-days** (8 cores × 10 days); only **2 files** by bytes; kernel ~**20** modules of 2,700 s |
| `[1e12,1e19]` | 10.62 TB of records, 5.06e6× the 2 MiB cap, kernel ≈3,854 years ⇒ structurally infeasible |

## 5b. The emitter (added 2026-12-05)

`emit/emit.py` (364 lines, four modes) reconstructs the module text from the record data. Evidence that it is
correct rather than merely plausible:

| check | result |
|---|---|
| `--selftest` re-derives Psi14's `records` / `wk` / `walkA` / `rangeA` | **byte-identical** to the module |
| `--plan-audit` against **both** accepted modules (Psi13, Psi14) | **27/27** plan parameters correct (`pCap4/K0/K1/CW/KS/NG/WN/TA…UQ`, `pl2/pl3a/pl3b/pl4`, `gridB/gridQ/gridQ2`, `NM`) |
| skeleton accounting | 25 blocks, bytes sum **exactly** to 1,046,905; only 5 classes vary with the interval, 64% of the bytes are invariant |
| sample output | `emit/sample_prefix_module.lean`, 16,080 lines / 981,043 B, same theorem shape as Psi14 |

What we could **not** yet do is compile a produced module: `W11b`/`Psi12`/`Psi13` ship as source only (no oleans),
and building them needs >1 h and >10 GiB resident (our attempts died in GMP at 9.54 GiB). So the kernel
acceptance of a *new* module is unverified — everything up to the module text is verified.

## 6. What is still missing (the actual bottleneck)

Not mathematics — **a blocked-convolution planner**: pages must be produced from bank-digit prefix sums in
`O(8192)` (the `lanesN/lanesW` path), whereas our reconstruction is per-key and therefore ~10⁴× more
expensive. Recovering `planTot/gridB/gridQ/pl2/pl3a/pl3b/pl4` plus the 345 `bankPart` slices from the missing
`chain/gen` is the remaining 1–2k lines, and it is what would turn the 81 core-days for `[1e12,2e12]` into
something practical.

**Bottom line.** The format is no longer opaque: an independent implementation reproduces every quantity we
could check, including the hard non-trivial ones. What keeps `(1e12,1e19]` out of reach is scale
(10.6 TB / 3,854 years), not understanding.
