# Independent static audit — `CGandGameEngineLearner/goldbach-proofs` main

**Window:** 2026-12-02 07:48:35Z → 2026-12-03 19:21:01Z (committer dates; 36 h before the query).  
**Query:** GitHub REST `commits?since=2026-12-02T07:00:00Z`, 250 commits, 3 pages, 0 API failures.  
**Candidates:** 159 new/modified `lean/**/*.lean` files with `additions ≥ 50`.  
**Audited:** top 40 by `additions` (the stated cap) — 48.09 MiB, 844,487 added lines, 5,525 top-level theorems.  
**Mode:** independent static audit. No claim, no submission, no Lean build, no `#print axioms`.  
**Audit run:** 2026-12-03 ~19:28–19:58 UTC.

## Verdict

No static red flag was found in the 40 audited modules.

| check | result |
|---|---|
| `sorry` / `sorryAx` / `admit` | 0 / 0 / 0 |
| `axiom` declarations | 0 |
| `native_decide` | 0 |
| `unsafe`, `implemented_by`, `opaque`, `#eval` | 0 / 0 / 0 / 0 |
| files > 2 MiB (size flag) | 0 |
| statement MATCH (proofs) | 35/35 |
| statement MATCH (refutations, `¬` of frozen) | 5/5 |
| statement DIFF | 0 |
| target fully-qualified name (namespace stack) | 40/40 |

All counts above are on comment/string-masked text. Raw, unmasked totals for `sorry`, `sorryAx`, `axiom`,
`native_decide`, `unsafe`, `implemented_by`, `opaque`, `admit`, and `#eval` are also 0 — masking did not hide anything.

## How the statement check was done

For each module, the last top-level theorem whose name ends in the module basename is the declared target.
Its statement is extracted, whitespace-normalized, and compared verbatim with the frozen `statement` from
`https://www.goldbach.tech/api/task?lemma=<task_id>` (desk endpoint for Erdos / Quadratic Primes tasks).
Outer parentheses are stripped on both sides; for refutation tasks the leading `¬` is stripped and the
remaining proposition is compared with the frozen statement. A `DIFF` would record the first differing
character offset and both snippets; there were none.

Task ids come from the commit subject (`Verify L-…`) or, for `Task<hex>.lean`, from the filename
(`L-goldbach-cut-<hex>`). Every one of the 40 selected files had a resolvable task id and an API statement.
The target declaration's fully-qualified name is also checked against the module path with a namespace-stack
walk (40/40 equal), so the statement is not hidden under an unexpected namespace.
For the five refutation tasks the API `file` field names the original target module (e.g. `Erdos/P859.lean`);
the API `refutation.module` field matches the `Cuts/Refute*.lean` module audited here.

## Checklist

Column legend: `add` = GitHub additions for the commit that added the file; `imp` = `import` lines;
`sor` = `sorry`; `ax` = `axiom`; `nd` = `native_decide`; `uns` = `unsafe`; `ev` = `#eval`; `ib` = `implemented_by`;
`op` = `opaque`. All counts are code-only (comments and strings masked). Links go to the file on `main`.

| module | bytes | add | imp | sor | ax | nd | uns | ev | ib | op | task | stmt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| [Cuts/Refuted0433ff96e50a765e89f3b86.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Refuted0433ff96e50a765e89f3b86.lean) | 1,632,114 | 34,398 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p859` | MATCH_REFUTATION |
| [Cuts/Refuteefb478a3d62e8fae050af299.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Refuteefb478a3d62e8fae050af299.lean) | 523,471 | 10,928 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p176` | MATCH_REFUTATION |
| [Cuts/Refutefab17ee61c8e4cf9f9a0984f.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Refutefab17ee61c8e4cf9f9a0984f.lean) | 526,757 | 12,802 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p872` | MATCH_REFUTATION |
| [Cuts/Refutefc56dc0471285729af533d92.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Refutefc56dc0471285729af533d92.lean) | 896,686 | 16,031 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p60` | MATCH_REFUTATION |
| [Cuts/Refuteff369505a877be28764ac870.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Refuteff369505a877be28764ac870.lean) | 894,958 | 18,353 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p706` | MATCH_REFUTATION |
| [Cuts/Task0b016850fec2779575d0d080.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task0b016850fec2779575d0d080.lean) | 1,358,362 | 15,918 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-0b016850fec2779575d0d080` | MATCH |
| [Cuts/Task1bf54398bd03ed7c0822bb8a.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task1bf54398bd03ed7c0822bb8a.lean) | 994,429 | 11,802 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-1bf54398bd03ed7c0822bb8a` | MATCH |
| [Cuts/Task210bb614adf36e462009f5f5.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task210bb614adf36e462009f5f5.lean) | 1,949,409 | 28,511 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-210bb614adf36e462009f5f5` | MATCH |
| [Cuts/Task282492990738a7ed8a8105e2.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task282492990738a7ed8a8105e2.lean) | 2,057,106 | 27,199 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-282492990738a7ed8a8105e2` | MATCH |
| [Cuts/Task3b94f6d8541dd1b6c18f38d5.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task3b94f6d8541dd1b6c18f38d5.lean) | 1,260,302 | 14,313 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-3b94f6d8541dd1b6c18f38d5` | MATCH |
| [Cuts/Task7009fae2c18e45438884b677.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task7009fae2c18e45438884b677.lean) | 1,046,905 | 16,350 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-7009fae2c18e45438884b677` | MATCH |
| [Cuts/Task875e5842896d193009aad8d8.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task875e5842896d193009aad8d8.lean) | 1,281,465 | 17,540 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-875e5842896d193009aad8d8` | MATCH |
| [Cuts/Task9517ac57ee2129528abaeb93.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task9517ac57ee2129528abaeb93.lean) | 1,174,419 | 16,388 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-9517ac57ee2129528abaeb93` | MATCH |
| [Cuts/Task9c0912d479414b73ff762172.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Task9c0912d479414b73ff762172.lean) | 1,492,607 | 10,897 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-9c0912d479414b73ff762172` | MATCH |
| [Cuts/Taske62fa6098059cb6a4d7e7975.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Cuts/Taske62fa6098059cb6a4d7e7975.lean) | 1,266,264 | 18,908 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-cut-e62fa6098059cb6a4d7e7975` | MATCH |
| [Erdos/P1002.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1002.lean) | 930,364 | 20,638 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1002` | MATCH |
| [Erdos/P1040.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1040.lean) | 768,113 | 13,419 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1040` | MATCH |
| [Erdos/P1088.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1088.lean) | 574,919 | 11,452 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1088` | MATCH |
| [Erdos/P1131.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1131.lean) | 468,897 | 11,904 | 52 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1131` | MATCH |
| [Erdos/P1152.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1152.lean) | 698,668 | 15,003 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1152` | MATCH |
| [Erdos/P1155.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1155.lean) | 1,442,916 | 33,755 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1155` | MATCH |
| [Erdos/P12.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P12.lean) | 907,419 | 20,054 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p12` | MATCH |
| [Erdos/P1201.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P1201.lean) | 1,608,910 | 33,530 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p1201` | MATCH |
| [Erdos/P148.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P148.lean) | 898,722 | 22,043 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p148` | MATCH |
| [Erdos/P173.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P173.lean) | 1,162,807 | 24,376 | 114 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p173` | MATCH |
| [Erdos/P345.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P345.lean) | 1,017,376 | 20,579 | 143 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p345` | MATCH |
| [Erdos/P536.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P536.lean) | 1,217,058 | 34,297 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p536` | MATCH |
| [Erdos/P551.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P551.lean) | 1,919,707 | 10,756 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p551` | MATCH |
| [Erdos/P643.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P643.lean) | 1,043,791 | 25,348 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p643` | MATCH |
| [Erdos/P653.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P653.lean) | 1,309,397 | 28,366 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p653` | MATCH |
| [Erdos/P654.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P654.lean) | 829,248 | 15,199 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p654` | MATCH |
| [Erdos/P848.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P848.lean) | 1,432,205 | 21,201 | 22 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p848` | MATCH |
| [Erdos/P911.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Erdos/P911.lean) | 1,933,391 | 35,134 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-erdos-p911` | MATCH |
| [Goldbach/LiLiuHypothesisSRefutation.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/LiLiuHypothesisSRefutation.lean) | 716,529 | 14,732 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-li-liu-hypothesis-s-refutation` | MATCH |
| [Goldbach/LinnikTenSlabRangeGrh.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/LinnikTenSlabRangeGrh.lean) | 2,078,026 | 31,127 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-linnik-ten-slab-range-grh` | MATCH |
| [Goldbach/LinnikTenTailRangeGrh.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/LinnikTenTailRangeGrh.lean) | 1,769,004 | 27,320 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-linnik-ten-tail-range-grh` | MATCH |
| [Goldbach/MoebiusGoldbachComplement.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/MoebiusGoldbachComplement.lean) | 1,333,884 | 17,627 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-moebius-goldbach-complement` | MATCH |
| [Goldbach/MoebiusShiftedPrimesLargeShift.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/MoebiusShiftedPrimesLargeShift.lean) | 2,074,827 | 29,638 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-moebius-shifted-primes-large-shift` | MATCH |
| [Goldbach/ShiftedPrimeSquareLayers.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/Goldbach/ShiftedPrimeSquareLayers.lean) | 2,052,259 | 36,578 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-goldbach-shifted-prime-square-layers` | MATCH |
| [QuadraticPrimes/LiouvilleRed3FactorDistribution.lean](https://github.com/CGandGameEngineLearner/goldbach-proofs/blob/main/lean/Conjectures/QuadraticPrimes/LiouvilleRed3FactorDistribution.lean) | 1,884,837 | 20,073 | 86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | `L-quadratic-primes-liouville-red3-factor-distribution` | MATCH |

Totals: 40 modules, 50,428,528 bytes, 844,487 additions, 6,387 top-level theorem/lemma declarations.

## Red flags

**None at the requested thresholds.** Four observations from manual review of the hits that a naive scan finds:

1. **`constant` — 5 raw hits, 0 declarations.** All five are the structure field `AffineForm.constant`
   (`Refuteefb478a3d62e8fae050af299.lean:4040/4417/6101/7273`) or a term argument list
   (`Task210bb614adf36e462009f5f5.lean:13665`), not Lean `constant` declarations. No hidden axioms.
2. **`set_option maxHeartbeats 0 in` — performance only.** 5,991 occurrences across 9 of the 40 files
   (max 698 in `Task0b016850fec2779575d0d080.lean`, 457 in `Task1bf54398bd03ed7c0822bb8a.lean`);
   `maxRecDepth 60000` appears 2,665 times across 7 files. This disables heartbeat limits for long tactic
   blocks; it is not a soundness hole, but it does make those blocks expensive to re-check.
3. **Size distribution abuts 2 MiB.** Largest file is 2,078,026 B (`LinnikTenSlabRangeGrh.lean`); four files are
   > 1.9 MiB. This looks like a platform cap/splitting convention, not an anomaly, and none crossed the 2 MiB flag.
4. **`import Main` / `import New.Main` — resolved, not dangling.** Eight `Main` and one `New.Main` import
   do not map to `lean/<Module>.lean` by path, but `lean/lakefile.toml` defines a `GRH` library with
   `srcDir = "Migrated/lsernau/grh-lean/grh_show_term/src"` and roots `Main`, `Statements`; the imports resolve there.

The five refutations are Erdos 60, 176, 706, 859, 872; each proves the negation of the frozen statement and is
reported by the API as `refutation.status = verified`. This audit checks the statement, not the refutation proof.

## Coverage and limits

- 159 candidate files existed; 40 were audited (top `additions`), 119 were not. Selection is by size, not by risk.
- The selection cutoff was 10,756 additions; 119 candidates below it were not downloaded.
- All 40 selected files are pure additions (`deletions = 0`); `additions` equals the file line count (checked with `wc -l`).
- Each downloaded file was verified against the repository tree: 40/40 git blob SHA-1 matches; SHA-256 is in `AUDIT.tsv`.
- `raw.githubusercontent.com` timed out during the audit; files were fetched with the GitHub Git Blobs API and
  decoded locally. Same bytes, still HTTP GET-only.
- **This is not a proof certificate.** No module was compiled, no olean was built, no `#print axioms` was run,
  and no proof body was checked. Imported modules (`Mathlib` plus 46 local imports) were not audited. Platform CI
  is assumed, not replayed. The statement check is syntactic: it catches a bait-and-switch target, not a wrong proof.
- The frozen statements come from the public task API; their catalogue revision / manifest hash was not re-checked.

## GitHub-ready summary

```
Independent static audit: 40 Lean modules merged into goldbach-proofs main,
2026-12-02 07:48Z .. 2026-12-03 19:21Z (top 40 of 159 new/modified modules with additions >= 50;
48.1 MiB, 844,487 added lines, 5,525 top-level theorems).

No static red flags:
- 0 sorry / sorryAx / admit / axiom / native_decide / unsafe / implemented_by / opaque / #eval
  (0 also in raw unmasked text).
- 40/40 final theorem statements match the frozen /api/task statement after whitespace normalisation
  (35 proofs, 5 refutations: Erdos 60, 176, 706, 859, 872).
- 0 modules > 2 MiB; largest 2,078,026 B (LinnikTenSlabRangeGrh.lean).
- 5 raw "constant" hits manually checked: structure fields/term args, no constants/axioms declared.

Caveat: static-only. No compilation, no #print axioms, no proof-body review; imports and platform CI assumed.
This is a statement-integrity/red-flag screen, not a proof certificate. No claim or submission was made.
Full table: AUDIT.tsv; per-theorem names and 300-char statement prefixes: THEOREMS.tsv.
```

## Reproducibility

- Commit list: `meta/commits_p{1,2,3}.json`; per-commit file lists: `meta/commit_<sha>.json`;
  candidate pool and selection: `meta/candidates.json`, `meta/candidates.log`.
- Sources: `src/` (40 files, 48.1 MiB); per-file metrics: `meta/audit.json`; task API cache: `meta/tasks/`.
- Raw checklist: `AUDIT.tsv` (12 required columns; extra token counts folded into `note`).
- All 159 candidates, with ranks and audit status: `CANDIDATES.tsv`.
- Fully-qualified-name check: `meta/check_fqn.py` (prints `checked 40, mismatches 0`).
- Per-theorem detail: `THEOREMS.tsv` (`is_target = 1` marks the compared declaration; only `theorem` /
  `private theorem` declarations are listed, per the requested pattern; helper lemmas are counted in `decls`).

