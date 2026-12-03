# BMOBR Theorem 1 / 1.1 — statement and constant audit

**Scope.** This note pins the exact statement of Bennett–Martin–O'Bryant–Rechnitzer
(BMOBR), *Explicit bounds for primes in arithmetic progressions*, that the pool's
`psi_in_ap` tasks consume, and records the constant table used for the projection.
Everything below is read from the two primary sources named in §1; no number is
copied from the previous literature sweep without re-checking it here.

**Bottom line.** For `3 ≤ q ≤ 10^4` and `x ≥ 8·10^9`,

    |ψ(x;q,a) − x/φ(q)| < (1/840) · x/log x        (a coprime to q)

is a valid corollary of Theorem 1 (arXiv v3) = Theorem 1.1 (Illinois J. Math. 62
(2018)), eqs. (1.9)–(1.11). The previous round's excerpt is confirmed on every
point; the only change is bibliographic: the paper is no longer "to appear", and
the theorem is numbered **1.1** in the journal (the arXiv v3 numbers it **Theorem 1**).

---

## 1. Primary sources and provenance

| # | source | how obtained | local copy | sha256 |
|---|--------|--------------|------------|--------|
| S1 | arXiv:1802.00085 **v3** (last revised 2018-11-27 22:59:14 UTC; 103 pp.; e-print 109 KB) | `https://arxiv.org/e-print/1802.00085`, fetched 2026-12-04 02:08 +0800 | `handoff/litmatch/lit/bmobr2018/source.bin` (tar.gz) and `.../EBPAP.tex` | source.bin `72352427a2f8717029319cc76033cc539b076bc98b680aa98cb52680b8d48ac6`; EBPAP.tex `2a709b83d08cd74d4385cccd4cf373ab449725a6219178e146954a44159e752f` |
| S2 | Illinois J. Math. **62** (2018), no. 1–4, pp. 427–532; Theorem 1.1, eqs. (1.9)–(1.11), p. 431; Table 1, p. 432; definition (1.5), p. 429 | author PDF `https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf`, fetched 2026-12-04 02:31 +0800 (933,725 B) | `handoff/bmobr/lit/BeMaObRe-IJM-2018.pdf`; text layer `handoff/bmobr/lit/ijm_text.txt` | `958b0390475236b68afdec28ce006b1a1d6ac59484eea9443e0b287e9f61a541` |
| S3 | per-modulus data file `c_all_rounded.txt` (`c_psi`, `c_theta`, `c_pi` for 3 ≤ q ≤ 100000) | `http://www.nt.math.ubc.ca/BeMaObRe/c-psi-theta-pi/c_all_rounded.txt`, re-fetched 2026-12-04 02:36 +0800 (4,836,626 B, 99,998 data rows) | `handoff/bmobr/lit/c_all_rounded.txt`; the previous round's gz `handoff/litmatch/lit/bmobr_c_table.tsv.gz` is byte-for-byte the same table after gzip (`50d5b375…`, decompressed rows compare equal) | `ce5d67887f3e95a4b76b5cfcf9037187c0399357d6848a2f24e65cadf03f443c` |

Version check for S1: the arXiv abstract page states "Submitted on 31 Jan 2018
(v1), last revised 27 Nov 2018 (this version, v3)"; `/e-print/` always serves the
current version, so the fetched tar is v3. The tar's `EBPAP.tex` mtime is 2018-11-27 22:54 UTC — **five minutes before the
v3 deadline of 22:59:14 UTC** — and the gzip mtime is 2018-11-29 01:03:37 UTC,
consistent with the v3 source snapshot. S2's own first page gives
"Volume 62, Numbers 1–4, 2018, Pages 427–532", "Received December 21, 2018",
"© 2019 University of Illinois"; its Theorem 1.1 agrees with S1 line by line
(§2.2, §4).

Note: the previous round's `handoff/litmatch/tools/ap_check.py` docstring and
`assemble.py` citation still say *"Illinois J. Math., to appear"*. That string is
now stale (S2); it does not affect the coverage arithmetic.

---

## 2. Verbatim statement

### 2.1 arXiv v3 — LaTeX source, `EBPAP.tex` lines 212–234

```latex
\begin{theorem} \label{main psi theorem}
Let $q \ge 3$ be an integer and let $a$ be an integer that is coprime to~$q$. There exist explicit positive constants $c_\psi(q)$ and $x_\psi(q)$ such that
\begin{equation}  \label{ultimate psi bound}
 \bigg| \psi (x; q, a) - \frac{x}{\phi (q)} \bigg| < c_\psi(q) \frac{x}{\log x}  \quad\text{for all } x \ge x_\psi(q).
\end{equation}
Moreover, $c_\psi(q)$ and $x_\psi(q)$ satisfy $c_\psi (q) \le c_0(q)$ and $x_\psi(q) \le x_0(q)$, where
...
\begin{equation} \label{c_0(q) definition}
c_0(q) = \begin{cases}
\frac{1}{840}, &\text{if } 3 \le q\le 10^4, \\
\frac{1}{160}, &\text{if } q>10^4,
\end{cases}
\end{equation}
and
\begin{equation} \label{x_0(q) definition}
x_0(q) = \begin{cases}
8 \cdot 10^9, &\text{if } 3\le q\le 10^5, \\
\exp(0.03 \sqrt q\log^3q), &\text{if } q>10^5.
\end{cases}
\end{equation}
\end{theorem}
```

(The `...` elides only three commented-out lines, `% \begin{equation} …`,
`% c_\psi(q) \le \frac1{3600}\frac q{\phi(q)}`, `% \end{equation}`, present
between lines 218 and 220 of the source.) The theorem environment is
lines 212–234; `\label{main psi theorem}` is on line 212,
`\label{ultimate psi bound}` on 214, `\label{c_0(q) definition}` on 221,
`\label{x_0(q) definition}` on 228.

Definition of `ψ(x;q,a)` (S1 lines 177–181, eq. label `theta xqa and psi xqa`;
S2 p. 429, eq. (1.5)):

> "given relatively prime positive integers `a` and `q`,
> `ψ(x;q,a) = ∑_{p^n ≤ x, p^n ≡ a (mod q)} log p`, where the sums are over
> primes `p` and prime powers `p^n`."

This is exactly `∑_{n≤x, n≡a (mod q)} Λ(n)`: `Λ(p^n)=log p`, and `Λ(0)=Λ(1)=0`.

### 2.2 Journal version — S2, p. 431, Theorem 1.1, eqs. (1.9)–(1.11)

PDF text layer (only whitespace artefacts cleaned; superscripts restored from
the surrounding layout — the extractor renders `10^4` as `104`):

> **Theorem 1.1.** Let `q ≥ 3` be an integer and let `a` be an integer that is
> coprime to `q`. There exist explicit positive constants `cψ(q)` and `xψ(q)`
> such that
> (1.9) `|ψ(x;q,a) − x/ϕ(q)| < cψ(q) x/log x` for all `x ≥ xψ(q)`.
> Moreover, `cψ(q)` and `xψ(q)` satisfy `cψ(q) ≤ c0(q)` and `xψ(q) ≤ x0(q)`, where
> (1.10) `c0(q) = 1/840, if 3 ≤ q ≤ 10^4;  1/160, if q > 10^4`,
> and
> (1.11) `x0(q) = 8·10^9, if 3 ≤ q ≤ 10^5;  exp(0.03√q log^3 q), if q > 10^5`.

Theorem 1.2 (θ) and Theorem 1.3 (π) reuse the same `c0(q)`, `x0(q)`.

### 2.3 The four questions asked, answered

| question | answer | evidence |
|---|---|---|
| Is `c_ψ(q)` for `3 ≤ q ≤ 10^4` really `1/840`? | **Yes.** One switch only, at `q = 10^4`. There is no separate `q ≤ 10^2` constant. | S1 (1.10), lines 221–226; S2 p. 431 |
| Is the `x` threshold `8·10^9`? | **Yes**, for `3 ≤ q ≤ 10^5` (not just `q ≤ 10^4`). Above `10^5` it is `exp(0.03√q log^3 q)`. | S1 (1.11), lines 228–233; S2 p. 431 |
| `<` or `≤`? | **Strict `<`** in both versions. The tasks ask `≤`, which follows. | S1 (1.9); S2 (1.9) |
| How are `a`, `q` restricted? | "`q ≥ 3` an integer, `a` an integer coprime to `q`"; the definition (1.5) says "relatively prime **positive** integers `a` and `q`". Since the pool has `a < q`, `gcd(a,q)=1`, `q ≥ 3`, it automatically has `a ≥ 1`. | S1 line 213 + lines 177–181; S2 p. 429, p. 431 |

The hypothesis "coprime to q" is `gcd(a,q)=1`, not `a < q`; the pool's extra
`a < q` fixes the residue representative and is harmless.

---

## 3. Constants

### 3.1 Blanket constants (verbatim from (1.10), (1.11))

| constant | range | value | source |
|---|---|---|---|
| `c_0(q)` | `3 ≤ q ≤ 10^4` | **1/840** = 0.001190476… | S1 l.223; S2 (1.10) |
| `c_0(q)` | `q > 10^4` | **1/160** = 0.00625 | S1 l.224; S2 (1.10) |
| `x_0(q)` | `3 ≤ q ≤ 10^5` | **8·10^9** | S1 l.229–230; S2 (1.11) |
| `x_0(q)` | `q > 10^5` | **exp(0.03√q log^3 q)** | S1 l.231–232; S2 (1.11) |

The pair used by the pool (`c = 1/840`, `x ≥ 8·10^9`) sits in the rectangle
`3 ≤ q ≤ 10^4` × `x ≥ 8·10^9`.

### 3.2 Per-modulus values `c_ψ(q)` (S3), and the margins

`c_psi` is column 5 of S3; line number of modulus `q` is `q − 1` (header is
line 1). All values below are from S3, re-fetched and hash-pinned in §1.

| window | max `c_ψ(q)` | argmax `q` | S3 line | compare | margin |
|---|---|---|---|---|---|
| `3 ≤ q ≤ 105` | 0.0009591 | 104 | 103 | `1/840` = 0.00119048 | 19.4 % |
| `3 ≤ q ≤ 10^4` | 0.0011278 | 9240 | 9239 | `1/840` | 5.26 % |
| `10^4 < q ≤ 10^5` | 0.0058889 | 99991 | 99990 | `1/160` = 0.00625 | 5.78 % |
| `3 ≤ q ≤ 10^5` | 0.0058889 | 99991 | 99990 | `1/160` | 5.78 % |

Cross-check against S2's own printed values: Table 1 (p. 432) lists
`q = 3…10`:

| q | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|
| `c_ψ(q)` | 0.0003964 | 0.0004770 | 0.0003665 | 0.0003964 | 0.0004584 | 0.0005742 | 0.0005048 | 0.0003665 |
| `x_ψ(q)` | 576,470,759 | 952,930,663 | 1,333,804,249 | 576,470,831 | 686,060,664 | 603,874,695 | 415,839,496 | 1,333,804,249 |

These eight `c_ψ` values are identical to S3 lines 2–9 (column 5). The
appendix sample (S1 lines 3605–3620; Table 6 in S2, p. 519) gives
`q=5040 → 0.0011204`, `q=55440 → 0.0034065`,
`q=99991 → 0.0058889`, again identical to S3 (lines 5039, 55439, 99990).
Finally, S1 lines 283–287 / S2 p. 432 state
`c_ψ(q) ≤ c_θ(q) ≤ c_π(q) ≤ c_0(q)` for `3 ≤ q ≤ 10^5`.

### 3.3 `x_ψ(q)` is far below `8·10^9` for the small moduli

S1 lines 3763–3781 (Table 9 in S2, p. 523) give, e.g., `x_ψ(3) = 576,470,759`,
`x_ψ(4) = 952,930,663`, `x_ψ(5) = 1,333,804,249`, and `x_ψ(10^5) = 17,876`.
This is why `x_0(q) = 8·10^9` is a very loose uniform threshold. It is *not*
used as evidence for the projection: the projection only uses the printed
inequality `x_ψ(q) ≤ x_0(q)`.

---

## 4. The exact trusted corollary (what the receipt records)

The paper states the theorem with existential `c_ψ(q)`, `x_ψ(q)`, then bounds
them by `c_0(q)`, `x_0(q)`. The usable statement is the two-step consequence:

1. fix `q` with `3 ≤ q ≤ 10^4` and `a` coprime to `q`;
2. by (1.10) `c_ψ(q) ≤ 1/840`, and by (1.11) `x_ψ(q) ≤ 8·10^9` (as `q ≤ 10^4 ≤ 10^5`);
3. hence for every `x ≥ 8·10^9` (so `x ≥ x_ψ(q)` and `x/log x > 0`),

       |ψ(x;q,a) − x/φ(q)| < c_ψ(q)·x/log x ≤ (1/840)·x/log x.

No monotonicity in `x` is needed; the theorem's inequality is stated for *all*
`x ≥ x_ψ(q)`. The corollary is uniform in `a` because the constants `c_ψ(q)`,
`x_ψ(q)` are attached to `q` only, and the theorem is stated for each `a`
individually (the paper takes a maximum over `a` when computing `x_ψ(q)`;
S1 l. 3760).

Two consequences worth recording:

* **`1/160` is not enough.** The arXiv/IJM *abstract* advertises the uniform
  θ bound `1/160` for `3 ≤ q ≤ 10^5`. For ψ on `3 ≤ q ≤ 10^4` the theorem is
  sharper (`1/840`, eq. (1.10)). A projection citing the abstract instead of
  (1.10) would fail: `1/160 = 0.00625 > 1/840 = 0.00119`.
* **Strict vs non-strict.** Both versions print `<`. The pool writes `≤`.
  `lt_of_lt_of_le` followed by `le_of_lt` is the only weakening.

---

## 5. Differences from the previous round's excerpt

| item | previous round (`handoff/litmatch/REPORT.md` §3.4, `ap_check.py`) | this audit | verdict |
|---|---|---|---|
| theorem number | "Theorem 1" (arXiv numbering) | arXiv v3: Theorem 1; journal: **Theorem 1.1** | numbering only; the pool's own brief already says "定理 1.1", so the pool was quoting the journal |
| publication status | "Illinois J. Math. (to appear)", no volume/pages | **Illinois J. Math. 62 (2018), no. 1–4, 427–532** (received 2018-12-21) | bibliographic update; no mathematical change |
| `c_0(q)` switch | `1/840` for `3 ≤ q ≤ 10^4`, `1/160` for `q > 10^4` | identical | **no difference** |
| `x_0(q)` threshold | `8·10^9` for `3 ≤ q ≤ 10^5`; `exp(0.03√q log^3 q)` above | identical | **no difference** |
| inequality | `|ψ − x/φ(q)| < c_ψ(q) x/log x` | identical (strict `<`) | **no difference** |
| hypotheses | `q ≥ 3`, `gcd(a,q)=1` | identical; definition (1.5) also says `a` positive | no difference in effect (pool has `a ≥ 1`) |
| shape | "existential `c_ψ`, `x_ψ`, with `c_ψ ≤ c_0`, `x_ψ ≤ x_0`" | identical; §4 makes the corollary explicit | clarification, not a correction |

No constant or threshold in the previous excerpt was wrong. The only stale
item is the citation string "to appear" (and the arXiv-only theorem number).

---

## 6. What is *not* checked here

* No Lean/lake run (forbidden while the square-packing reproduction is using
  the machine). Every Lean snippet in `LEAN.md` is an uncompiled draft.
* S2 was not compared with S1 page by page. Checked against S1: Theorem 1.1,
  eqs. (1.9)–(1.11), Table 1, the `c_ψ ≤ c_θ ≤ c_π ≤ c_0` chain, the appendix
  `x_ψ` samples, and the (1.5) definition. Everything checked agrees.
* S3's `c_psi` is rounded (the file name says so). The projection does **not**
  use S3 for the constant: it uses the printed `c_0(q) = 1/840`. S3 only supplies
  the per-window margin in `TASKS.tsv`.
* The journal PDF is the author's posted copy (`personal.math.ubc.ca/~bennett/`),
  not a publisher-licensed download. Its first page and copyright line identify
  it as the IJM typeset version.
