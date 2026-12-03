# STMT_EXTRA — 新增 3 条任务所用的定理逐字陈述

状态：**3/3 已编译**（`Extra.lean`, rc=0）。本文件只记录**原文逐字**与出处，不含任何凭记忆写的常数。

## 0. 结论速览

| 任务 id | 今日分值 | 覆盖来源 | Extra.lean 中的投影 | 结果 |
|---|---:|---|---|---|
| `L-goldbach-cut-9d71819fe7ab5e3668be5390` | 2140 | Büthe 2018 Thm 2, (1.6)+(1.7) | `Extra.task_9d71819fe7ab5e3668be5390` | rc=0 |
| `L-goldbach-cut-4852f9188fd05dfe6564b445` | 2139 | Büthe 2018 Thm 2, (1.6)+(1.7)（题面自身放宽到 0 / 2√x） | `Extra.task_4852f9188fd05dfe6564b445` | rc=0 |
| `L-goldbach-cut-ddcd994327b2928ec65b3f50` | 2141 | BKLNW 2021, Thm `psixmainthm` + 附表 `Wedpsixvals` 行 b=40,45,50,100 | `Extra.task_ddcd994327b2928ec65b3f50` | rc=0 |

今日 3 条 API 分值合计 **6,420**（brief 里写的 6,325 是旧快照；以 2026-12-04 03:1x 抓取为准）。

---

## 1. Büthe 2018 — θ 的上界 (1.6) 与下界 (1.7)

**出处**：J. Büthe, *An analytic method for bounding ψ(x)*, Math. Comp. **87** (2018), no. 312,
1991–2009, DOI `10.1090/mcom/3264`；arXiv:1511.02032v2。
本地文件：`handoff/litmatch/lit/buthe2018/introduction.tex`
（sha256 `0b7d1b9de58d5997b73776c800e235e671f2ee917504b972485cae1fab0905a3`）。
**注意**：该目录没有 `PROVENANCE.json`；按 `handoff/litmatch/REPORT.md` §3.1，这是 arXiv v2 源码，
期刊 PDF 未取得（付费墙）。定理号（Theorem 2）与 `handoff/buthe/PACK.md` 一致；
API 题面自己引用 "Theorem 2, (1.6) and (1.7)"，与本源码逐字吻合（见 §4 的不确定性说明）.

### 1.1 论文对 θ、ψ 的定义（同文件 L28–L32）

```latex
\begin{equation}
\pi(x) = \sum_{p\leq x} 1,\quad \vartheta(x) = \sum_{p\leq x} \log(p),\quad\text{and}\quad \pi^*(x) = \sum_{k\geq 1} \frac{\pi(x^{1/k})}{k}.
\end{equation}
```

论文用 `\vartheta` 表示 Chebyshev θ；Mathlib 的 `Chebyshev.theta x = ∑ p ∈ Ioc 0 ⌊x⌋₊ with p.Prime, log p`，
即 `∑_{p ≤ x} log p`，与之一致（`Chebyshev.psi` 同理为 `∑_{n ≤ x} Λ(n)`）。

### 1.2 Theorem 2（`introduction.tex` L34–L45，逐字）

```latex
\begin{thm}\label{t:explicit-bounds}
The following estimates hold:
\begin{align}
\abs{x-\psi(x)} &\leq 0.94 \sqrt{x} &\text{for $11 < x \leq 10^{19}$,} \label{e:psi-bound-final} \\
x-\vartheta(x) &\leq 1.95 \sqrt x &\text{for $1423 \leq x \leq 10^{19}$,} \label{e:theta-upper}\\
x - \vartheta(x) &> 0.05\sqrt x&\text{for $1\leq x \leq 10^{19}$,} \label{e:theta-lower} \\
\abs{\li(x)-\pi^*(x)}&< \frac{\sqrt{x}}{\log x}&\text{for $2 \leq x \leq 10^{19}$,} \label{e:pi-star-bound} \\
\li(x)-\pi(x) &\leq \frac{\sqrt x}{\log(x)}\Bigl( 1.95 + \frac{3.9}{\log x} + \frac{19.5}{\log(x)^2} \Bigl)&\text{for $2 \leq x \leq 10^{19}$,} \label{e:pi-upper} \\
\li(x) - \pi(x) &> 0&\text{for $2 \leq x \leq 10^{19}$.}\label{e:pi-lower}
\end{align}
\end{thm}
```

本题只需 (1.6)/(1.7) 两条（第 2、3 行）。

### 1.3 对应的公理（`Extra.lean`）

```lean
axiom buthe_theorem_2b :
    ∀ x : ℝ, 1423 ≤ x → x ≤ 10 ^ 19 → x - Chebyshev.theta x ≤ (1.95 : ℝ) * Real.sqrt x

axiom buthe_theorem_2c :
    ∀ x : ℝ, 1 ≤ x → x ≤ 10 ^ 19 → (0.05 : ℝ) * Real.sqrt x < x - Chebyshev.theta x
```

与原文逐项一致：区间端点 1423 / 1 / 10^19 与常数 1.95 / 0.05 未放宽、未收紧；`√x` 用 `Real.sqrt`。
（`5e-2 = 0.05` 在 Lean 里是同一个 `OfScientific` 字面量，证明中另用 `norm_num` 显式桥接。）

### 1.4 投影（为什么两条题是定理的子集，而不是改弱）

- `9d71819…`：题面窗口 `[1427, 10^19]` ⊂ (1.6) 的 `[1423, 10^19]` ⊂ (1.7) 的 `[1, 10^19]`；
  题面给 `5e-2√x < x−θx`（= 0.05√x）与 `x−θx ≤ 1.95√x`，两侧**恰好等于**定理常数。
  题面 `plain_statement` 自己注明 "taken from x = 1427（原文 (1.6) 印作 1423）"，即题目有意把左端收紧。
- `4852f918…`：题面窗口 `[10^12, 10^19]`；下侧只要 `0 ≤ x−θx`（由 (1.7) 的 `0.05√x < …` 且 `√x ≥ 0` 推出），
  上侧只要 `x−θx ≤ 2√x`（由 (1.6) 的 `≤1.95√x` 且 `√x ≥ 0` 推出）。**是题面自身比定理弱**，公理没有改弱。

---

## 2. BKLNW 2021 — ψ 的相对界附表

**出处**：S. Broadbent, H. Kadiri, A. Lumley, N. Ng, K. Wilk, *Sharper bounds for the Chebyshev
function θ(x)*, Math. Comp. **90** (2021), no. 331, 2281–2315, DOI `10.1090/mcom/3643`；arXiv:2002.11068。
本地文件：`handoff/litmatch/lit/bklmts2021/sharper-bounds-psi-theta-May2020-resubmittedMathComp.tex`
（sha256 `f656345f1300179bf826381cbd2b6f93fc84693b820ab5e7ab17dcb84a419f9f`），
来源记录 `PROVENANCE.json`（arXiv e-print, 482366 B,
sha256 `2b1158e7311b69c69915fe31c640d6bb4a61fe550c4e32dc49288e9e1960efa0`, 2026-12-04 抓取）。
文件名标明是 *May 2020 resubmitted* 的 Math. Comp. 版源码。

### 2.1 主定理（L339–L345，逐字）

```latex
\begin{theorem}[B\"uthe, Platt-Trudgian]
\label{psixmainthm}
Let $b >0$.  Then there exists a positive constant $\varepsilon(b)$ such that 
\begin{equation}
   \left| \frac{\psi(x)-x}{x}\right| \le \varepsilon(b),\ \text{for all}\ x\ge e^b.
\end{equation}
\end{theorem}
```

### 2.2 附表 `Wedpsixvals`（L4170–L4211，逐字）

```latex
\subsection{Table for $\psi(x)$: $|\psi(x) - x| < \varepsilon(b,b') x$ for every $e^{b} \le x \le e^{b'}$.}
Here $b'$ is the entry following $b$ in the table below. The result in the last row is valid in the interval $[e^{25000}, e^{26000}]$.
The calculations conducted here are using Wedeniwski's partial verification of the Riemann Hypothesis \cite{Wed}: $H_0=2\,445\,999\,556\,030$. 
%
Values for $b \in \{20\ldots 2000 \}$ are computed using the method of B\"uthe \cite{But}, and values for $b \in \{ 2500 \ldots  25000 \}$ are computed as in Theorem \ref{PlattTrudgian19+} using the method of Platt-Trudgian \cite{PT2019} .

\begin{table}[h!]
\caption{$|\psi(x)-x|<\varepsilon(b,b') x$ for every $ e^{b} \le x \le e^{b'}$.}
\label{Wedpsixvals}
...
& $ 40 $ &&& $ 1.93378\cdot 10^{-8 } $ & \\
& $ 45 $ &&& $ 1.09073\cdot 10^{-8 } $ & \\
& $ 50 $ &&& $ 1.11990\cdot 10^{-9 } $ & \\
& $ 100 $ &&& $ 2.45299\cdot 10^{-12 } $ & \\
```

行 b=40,45,50,100 的 `b'` 分别是下一行 45,50,100,200，所以四个区间是
`[e^40,e^45]`, `[e^45,e^50]`, `[e^50,e^100]`, `[e^100,e^200]`，与题面完全一致。

### 2.3 对应公理（`Extra.lean`）

```lean
axiom bklmts_2021_psi_table :
    (∀ x : ℝ, Real.exp 40 ≤ x → x ≤ Real.exp 45 →
        |Chebyshev.psi x - x| < (193378e-13 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 45 ≤ x → x ≤ Real.exp 50 →
        |Chebyshev.psi x - x| < (109073e-13 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 50 ≤ x → x ≤ Real.exp 100 →
        |Chebyshev.psi x - x| < (111990e-14 : ℝ) * x) ∧
    (∀ x : ℝ, Real.exp 100 ≤ x → x ≤ Real.exp 200 →
        |Chebyshev.psi x - x| < (245299e-17 : ℝ) * x)
```

`193378e-13 = 1.93378·10^-8`、`109073e-13 = 1.09073·10^-8`、`111990e-14 = 1.11990·10^-9`、
`245299e-17 = 2.45299·10^-12`：即表中四行的原值，逐位相同。
公理保留 `b'` = 下一行的约定，没有跨行外推、没有放宽。

### 2.4 投影

`ddcd9943…` 的题面就是上述四个合取项（区间、ε、严格 `<` 全同），逐字投影，无改动。

**该表自带的可信前提**：表内数值是在 Wedeniwski 的部分 RH 验证高度
`H_0 = 2 445 999 556 030` 下算出来的（原文 §2.1 明说）。这是公理的信任边界的一部分，
不是本次新增的假设；API 题面也只要求这四行。

---

## 3. 编译与审计

- 文件：`handoff/leanproof/Extra.lean`（3 条公理 + 3 条投影定理 + `#print axioms`）。
- 命令：`cd handoff/leanproof && ./run_lean.sh Extra.lean extra`
  （内部 `LEAN_PATH=$(cd goldbach-work/lean && lake env printenv LEAN_PATH)`，再
  `lean -j1 Extra.lean`；编译前 `free -g` available = **11 GB** ≥ 8 GB）。
- rc = **0**，耗时 **9.053 s**，峰值 RSS **3,267 MB**，watchdog 未触发；全程只有 1 个 lean 进程。
- 日志：`handoff/leanproof/extra.log`（含全部 `#print axioms` 原文）。
- 语句比对：`reverify_api/verify_extra.py` 把 3 个 theorem 的 type 与今日 API `statement`
  做空白归一化后逐字比较 → **3/3 MATCH**；禁用 token（sorry/admit/native_decide/decide!/implemented_by）零命中。

`#print axioms` 原文：

```
'Extra.task_ddcd994327b2928ec65b3f50' depends on axioms: [bklmts_2021_psi_table, propext, Classical.choice, Quot.sound]
'Extra.task_9d71819fe7ab5e3668be5390' depends on axioms: [buthe_theorem_2b, buthe_theorem_2c, propext, Classical.choice, Quot.sound]
'Extra.task_4852f9188fd05dfe6564b445' depends on axioms: [buthe_theorem_2b, buthe_theorem_2c, propext, Classical.choice, Quot.sound]
```

即：每条题只依赖完成它**必需**的公理，没有多余公理被发现。

---

## 4. 不确定性（审计必读）

1. **期刊版 vs arXiv 版编号**：Büthe 2018 的期刊 PDF 未取得；题号与 (1.6)/(1.7) 按 arXiv:1511.02032v2。
   API `plain_statement` 恰好引用 "Theorem 2, (1.6)/(1.7)" 且复述了 "印刷 1423" 的细节，可视为平台侧
   独立确认了同一编号/同一陈述。若期刊版改过编号，只影响**引用标签**，不影响公理的数学内容。
2. **BKLNW 表号**：题面 `plain_statement` 写 "Appendix B.1, Table 8"；arXiv 源码只有 label `Wedpsixvals`。
   四行数值逐位一致（见 §2.2），表号未与期刊版核对。数值本身没有不确定性。
3. **BKLNW 表的 RH 条件**：以 Wedeniwski 的 `H_0 = 2 445 999 556 030` 部分验证为输入；公理继承这一前提。
4. **`0.05` vs `5e-2`**：题面写 `5e-2`，公理写 `0.05`；Lean 中二者是同一字面量，证明用 `norm_num` 显式桥接
   （`show (5e-2:ℝ) = 0.05`），不是改弱。
