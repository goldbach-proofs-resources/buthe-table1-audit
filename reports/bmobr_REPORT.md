# BMOBR Theorem 1.1 — trusted-entry receipt and 17-task projection

*Sub-agent `w13-bmobr`, 2026-12-04. No `lean`/`lake` run, no claim, no submission, no post.*

## Summary (GitHub-ready, 13 lines)

```
Status: statement audited against arXiv v3 and the Illinois J. Math. typeset PDF; 17/17 tasks
(36,328 pts) covered by one L1 axiom. Nothing claimed, submitted, or posted.
BMOBR Thm 1.1 (Illinois J. Math. 62 (2018) 427-532; arXiv:1802.00085v3 Theorem 1): for integers
q >= 3 and a coprime to q, |psi(x;q,a) - x/phi(q)| < c_psi(q) x/log x for x >= x_psi(q), with
c_psi(q) <= 1/840 (3 <= q <= 10^4), <= 1/160 (q > 10^4); and x_psi(q) <= 8*10^9 (3 <= q <= 10^5),
exp(0.03 sqrt(q) log^3 q) (q > 10^5).
Corollary used: 3 <= q <= 10^4, x >= 8*10^9 => |psi(x;q,a) - x/phi(q)| < x/(840 log x).
Previous excerpt: confirmed on every constant, threshold, sign, and hypothesis; only the citation
changed ("to appear" -> IJM 62 (2018) 427-532) and the number (arXiv Thm 1 = journal Thm 1.1).
All 17 fit the blanket 1/840: largest per-q c_psi in a task window is 0.0009591 (q=104); global max
over 3 <= q <= 10^4 is 0.0011278 (q=9240), 5.26% below 1/840. No task needs a finer per-modulus
constant. Projection: one shared 12-18-line Nat<->Real bridge (uncompiled draft), then 1 proof line
per task (12 two-sided, 3 upper-only, 2 lower-only via abs_le).


## Uncertainties

1. **No kernel check.** The axiom/bridge in `LEAN.md` are drafts; `Nat.floor_natCast`,
   `Finset.sum_filter`, and the `push_cast` of `8*10^9` are the three places that may need a
   one-tactic fix on first compile.
2. **Axiom is the corollary, not the existential theorem.** The receipt records Theorem 1.1
   verbatim *and* the derived blanket statement; the derivation uses only `c_ψ ≤ c_0` and
   `x_ψ ≤ x_0` from (1.10)–(1.11). If a reviewer wants the literal existential form axiomatised,
   it is a different (weaker-looking, harder-to-wire) signature.
3. **Journal vs arXiv.** Compared: Theorem 1.1, (1.9)–(1.11), Table 1 (p. 432), Table 6 (p. 519),
   Table 9 (p. 523), definition (1.5). Not compared: every appendix formula, page by page. The
   journal PDF is the author-hosted typeset copy.
4. **Data table is rounded.** `c_all_rounded.txt` supplies the per-window margins only; the
   projection's constant comes from the printed `1/840`. The 5.26% global margin is consistent
   with `c_ψ ≤ 1/840`, and is not needed for the proof of coverage.
5. **The 17 statements were parsed from the frozen corpus** (`corpus_free.json`, 2026-12-04
   snapshot). A re-cut of the pool can change `q` windows; `TASKS.tsv` records the exact parsed
   windows so a drift is visible.
6. **The actual `x_ψ(q)` are much smaller than 8·10^9** (e.g. 5.76·10^8 for q=3), but this is not
   used: coverage rests on the printed `x_ψ(q) ≤ 8·10^9` only.

## What is in this directory

| file | content |
|---|---|
| `STMT.md` | verbatim theorem (arXiv LaTeX + journal text), constant tables, source hashes, differences vs the previous sweep |
| `receipts/axiom_bmobr_thm1.json` | machine-readable L1 receipt: provenance, constants, verification/not-verified, Lean signature, 17 covered tasks |
| `TASKS.tsv` | the 17-row projection: q window, a range, x interval, required/used constant, per-window max `c_ψ`, steps, Lean body, risk |
| `LEAN.md` | the uncompiled axiom + bridge draft, and how each task consumes it |
| `tools/build_tasks.py` | regenerates `TASKS.tsv`; asserts the hand-audited metadata against the parsed statements |

Reproduce:

```bash
python3 handoff/bmobr/tools/build_tasks.py     # TASKS.tsv (17 rows, 36,328 pts)
```

## One-line result for the lead

One axiom (`bmobr_thm1_1_blanket`, 1/840, q ≤ 10⁴, x ≥ 8·10⁹) + one 12–18-line bridge closes
**17/17 tasks / 36,328 points**; no finer per-modulus constant is needed; the previous sweep's
statement was correct, only its citation was stale.
