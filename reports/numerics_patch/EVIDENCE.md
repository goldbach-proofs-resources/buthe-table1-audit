# EVIDENCE — trusted `Numerics` import whitelist

Collected 2026-12-03 (UTC) while drafting `PATCH.diff`. No `lean`/`lake` was run.

## 0. Provenance

- `goldbach-proofs` main moved while this was drafted: `fba525d139bb408b30a371776352fd7bbec48f31` →
  `8ea48bcbdfc66b476c1c16e84aea74499fc9292c` → `78e162150140b793c24b4663c0d052fd7b7bc7bd`.
- The four files the patch touches were fetched at `fba525d` and re-fetched at `8ea48bc` and
  `78e1621`: **all four sha256 values are identical at all three commits** (see `SOURCES.tsv`).
- Mathlib pin (from `lean/lake-manifest.json`): `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`.

## 1. Original change points (`grep -n` on the fetched file)

```
$ grep -n "base_ok" tools/goldbach.py
490:        base_ok = mod in {"Mathlib", "Main", "Statements"} or mod.startswith(("Mathlib.", "Lib.", "New."))
499:        if not (base_ok or listed_ok or community_ok):
```

```
$ grep -n "PROJECT_RE\|BASE_ROOT_RE" .github/scripts/outside-guard.mjs
171:const PROJECT_RE = /^(?:(?:ResearchSupport|Conjectures|CheckerSuite)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
172:const BASE_ROOT_RE = /^(?:(?:ResearchSupport|Conjectures)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
```

`base_ok` occurs only at lines 490 and 499, both inside `local_check_proof`
(`tools/goldbach.py:461`), whose only caller is `tools/goldbach.py:1355`. It is not reused by
another criterion.

## 2. Before the patch: the guard refuses `Numerics.*` at three layers

Run against the pristine fetched copy:

```
checkImports(empty) -> REFUSED: line 2: import Numerics.Smoke is not allowed (only Mathlib, the GRH modules and the modules the gap lists)
checkGap(listed)    -> REFUSED: gap L-goldbach-x lists a malformed import
closure             -> REFUSED: the gap lists Numerics.Smoke, which is not under an allowed project root
```

This is why `PATCH.diff` also touches `MODULE_RE` (line 25) and `checkImports` (line 98):
changing only `PROJECT_RE`/`BASE_ROOT_RE` cannot let a judged task file import `Numerics.*`.

## 3. After the patch

```
$ git apply --check PATCH.diff && git apply PATCH.diff && echo APPLY_OK
APPLY_OK
$ node --test .github/scripts/outside-guard.test.mjs
ℹ tests 80
ℹ pass 80
ℹ fail 0
```

Baseline (unpatched test file): `78 pass`. The patch adds exactly two tests.

Guard chain on a fixture base tree (`lean/Numerics/{Smoke,PsiBethe,ApPsiBmor}.lean`,
task proof `lean/Conjectures/Goldbach/X1.lean` importing `Numerics.PsiBethe`):

```
$ node outside-guard.mjs gap sim/gaps.json L-goldbach-numerics-smoke lean/Conjectures/Goldbach/X1.lean sim
imports.json: []
$ node outside-guard.mjs imports sim/proof.lean sim/imports.json sim/build-imports.json
imports allowed: Numerics.PsiBethe
build-imports.json: ["Numerics.PsiBethe"]
$ node outside-guard.mjs closure . sim/build-imports.json lean/Conjectures/Goldbach/X1.lean sim
built before the locked step: Numerics.PsiBethe
outside-written, built only in the locked step: (none)
```

CLI side (`tools/goldbach.py` imported as a module, no Lean invoked):

```
LOCAL_CHECK_PROOF_PASS
NEGATIVE_CONTROL: REFUSED: line 2: import Numericx.Smoke is not allowed ...
```

## 4. Mathlib `Numerics` namespace check

Raw output in `evidence/mathlib_check.txt`:

| check | result |
|---|---|
| mathlib4 tree at pin `fc4f59e`, paths matching `(^|/)Numerics(/|$)` | `truncated=false`, **0** |
| vendored mathlib copy in `goldbach-proofs`, `Mathlib/.../Numerics` paths | `truncated=false`, **0** |
| GitHub code search `"namespace Numerics" repo:leanprover-community/mathlib4` | **0** |
| sanity: `"namespace Finset" repo:leanprover-community/mathlib4` | 162 |
| any `Numerics` in mathlib4 Lean files | 2 files, both the doc tag `numerics, number theory, ...` |

Conclusion: no top-level `Numerics` namespace and no `Mathlib.Numerics` module in Mathlib.
`Numerics.` does not collide with Mathlib. (Caveat: code search indexes Mathlib's default
branch; the path checks were done at the pinned revision.)

The in-repo file `lean/Migrated/calr3/.../TernaryGoldbach/Helfgott/Numerics.lean` declares
`namespace TernaryGoldbach.Helfgott`, not a root `Numerics`, so it does not clash either.

## 5. Checksums of the deliverables

```
22c7252ae43cc3eaa8c447e8fd008e1373fe68a52cffcdf3bba966c63b674290  PATCH.diff
6d473c969d7b68587c205d95145439bd3b68af3c9ffe5e52f878bd0ac922f9fe  SMOKE/Smoke.lean
3b3dd67091d782db71bf0f0d85acf1204de9fe93edb7c6a83532cee8b43c0a47  SMOKE/PsiBethe.lean
799e9b2cc3fe70484f6c3cc6443516017235de25e81d83d63a39e72d2b4ba7d3  SMOKE/ApPsiBmor.lean
```
