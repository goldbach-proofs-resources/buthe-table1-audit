# 全池文献匹配（L1）报告 — goldbach.tech, 2026-12-04

- 执行：`w12-litmatch`（文献-任务匹配子代理）。**未跑 `lean`/`lake`**；未 claim/submit/发帖/push。
- 输出目录：`handoff/litmatch/`（`MATCH.tsv` 441 行、`REPORT.md`、`tools/`、`lit/` 原文源码、`tasks_api/` 补抓）。
- 池：`handoff/pool/tasks_20261204.json`（1220 题，`active_claims==0` 的 free = **441**，合计 **933,580** 分）。
- 陈述：`handoff/triage/pool_statements.json` 覆盖 435/441；缺的 6 条用 `api/task?lemma=` 补抓（20,058 B，1.2 s 间隔，`tasks_api/`）。**441/441 都有 Lean 陈述**。

---

## 0. 一句话

把"已发表显式界"当 L1 公理，**57 条 free 题 / 121,137 分（13.0%）**可以闭合，全部来自**四条**定理：
Büthe Thm 2(a)（ψ，37 条 / 78,484）、Büthe Thm 2(b)+(c)（θ，2 条 / 4,216）、
BKLNW 2021 附表（ψ 相对界，1 条 / 2,109）、**BMOBR Thm 1（ψ(x;q,a)，17 条 / 36,328）**。
最后一条是本次**新发现的最大机会**（此前 handoff 未用到它），单条定理的价值约为 Büthe θ 项的 9 倍。
其余 **384 条 / 812,443 分**不能闭合：区间/常数不够、需要平均型输入、需要圆法/复分析、是 `∃C` 型（§4）；其中 20 条只差"4√x 型 AP 界"这一步。

---

## 1. 方法（可复现，全部脚本在 `tools/`）

1. `build_corpus.py` 合并冻结陈述 + API 补抓 → `corpus_free.json`（441 条，含 `stmt_source`）。
2. `features.py` / `templates.py` 做形状普查：把陈述按"结论模板"归一化（变量名→X、字面数→N）后聚类，
   得到 247 个不同结论模板；再按**结构判据**分族（`classify.py`、`match.py:family()`），不靠肉眼。
3. `atoms.py` 把陈述拆成 **(窗口, 原子)**：
   - 窗口 = 结论前所有 `a ≤ x1` / `x1 ≤ b` 假设（含 `10^k`、`Real.exp k`、`√(10)·10^14` 这类端点）；
   - 原子 = 结论里每个 `∧` 合取项，解析出 `fn ∈ {psi, theta}`、单/双侧、常数、归一化（`c√x` / `c·x` / 裸 0）。
   - 数值一律用 `Decimal`（60 位）；`exp(k)` 用 `Decimal.exp` 精确求，避免 float 端点比较误差。
4. `theorems.py` 定理库 **52 条记录**（4 个来源），每条都记 `cite` + `source`（本地文件 + 行号）。
5. `match.py` / `ap_check.py` 做覆盖判定，判据只有三条：
   **区间包含**（任务窗口 ⊆ 定理区间，严格端点单独处理）+ **常数不弱于**（同一归一化下 `c_task ≥ c_thm`；
   不同归一化时在窗口右端做逐点换算）+ **单双侧子集**（任务要多于定理给的一侧即不覆盖）。
6. `assemble.py` 生成 `MATCH.tsv`（441 行，每行带一句可核对的比对证据）。
7. `audit.py` **独立复核**：另一套实现（正则优先 + 手抄定理常数，不复用 `atoms.py`/`theorems.py` 的判定逻辑）
   重跑 57 条 L1 判定 → **57/57 一致，0 分歧**（`python3 tools/audit.py`）。

## 2. 形状普查（free = 441 / 933,580）

| 族 | 含义 | n | 分 | L1 闭合 n | L1 分 |
|---|---|---|---|---|---|
| `psi_one_dim` | `\|ψ(x)−x\| ≤ c√x` 及单侧变体（含 1 条 `c·x` 相对界） | 38 | 80,593 | **38** | **80,593** |
| `theta_one_dim` | `x−θ(x)` 的 `c√x` 上下界 | 2 | 4,216 | **2** | **4,216** |
| `psi_in_ap` | `ψ(x;q,a) − x/φ(q)` 偏差 | 80 | 171,245 | **17** | **36,328** |
| `mertens_recip_sum` | `∑_{p≤x} 1/p` 对 `log log x + M` 的界 | 10 | 21,247 | 0 | 0 |
| `prime_pair_count` | 素数对/带权计数 vs 奇异级数主项 | 155 | 330,035 | 0 | 0 |
| `complex_contour` | 复积分 / 实部不等式（移线输入） | 62 | 131,184 | 0 | 0 |
| `sum_positivity` | 显式有限和的正性（多项目标） | 36 | 76,485 | 0 | 0 |
| `existential_C` | `∃C`/`∃ε` 型 | 31 | 63,854 | 0 | 0 |
| `sieve_count` | 加权筛 / `∏(1−1/p)` 计数 | 16 | 34,627 | 0 | 0 |
| `vonmangoldt_corr` | `∑Λ(n)Λ(N−n)` 相关和 | 5 | 10,513 | 0 | 0 |
| `character_sum` | 特征和 / 原特征 | 5 | 7,504 | 0 | 0 |
| `other` | 无法归入单一形状 | 1 | 2,077 | 0 | 0 |
| **合计** | | **441** | **933,580** | **57** | **121,137** |

分类是**保守**的：一条题只要结论里出现了合取的第二项（例如"主项 − 误差 ≤ ∑"），就仍归入族内；
只有确实不是单变量显式界的才进 `other`/`existential_C`。

---

## 3. 四条定理：精确引用、原文位置、覆盖比对

### 3.1 Büthe 2018 — ψ 的 0.94√x（37 条 / 78,484）

> J. Büthe, *An analytic method for bounding ψ(x)*, **Math. Comp. 87 (2018), no. 312, 1991–2009**,
> DOI `10.1090/mcom/3264`；arXiv:1511.02032v2。**Theorem 2**（源码 label `t:explicit-bounds`）：
> - **(a)** `|x − ψ(x)| ≤ 0.94√x` for `11 < x ≤ 10^19`（eq. `e:psi-bound-final`）
> - **(b)** `x − ϑ(x) ≤ 1.95√x` for `1423 ≤ x ≤ 10^19`（eq. `e:theta-upper`）
> - **(c)** `x − ϑ(x) > 0.05√x` for `1 ≤ x ≤ 10^19`（eq. `e:theta-lower`）
> - (d) `|li(x) − π*(x)| < √x/log x`；(e) `li(x) − π(x) ≤ (√x/log x)(1.95 + 3.9/log x + 19.5/log²x)`；(f) `li(x) − π(x) > 0`，均为 `2 ≤ x ≤ 10^19`。

原文逐字读到：`lit/buthe2018/introduction.tex`（Theorem 2 整段）。期刊 PDF **未取得**（付费墙），
题号按 arXiv v2 与既有 `handoff/buthe/PACK.md` 一致。

覆盖比对（逐条列在 `MATCH.tsv`）：37 条题全部形如
`∀x, a ≤ x → x ≤ b → |ψ x − x| ≤ 0.94√x`（或单侧 `ψ−x ≤`、`−(0.94√x) ≤ ψ−x`、`ψ ≤ x+0.94√x`、`x−0.94√x ≤ ψ`），
其中 `10^10 ≤ a`、`b ≤ 10^19`，故 **窗口 ⊂ (11, 10^19]**、常数 `0.94 ≥ 0.94`、侧向为定理的子集。
最紧的一条：`I = [10^10, 10^19]`（`8c8d4336`），左端 `10^10 > 11` 成立。

**与 handoff 的差异（重要）**：旧 handoff 说"Table 1 的逐行常数再覆盖另外 3 条（0.88/0.66）"。
在 `tasks_20261204.json` 里**没有任何** ψ 题带 0.88 或 0.66（全池 JSON 搜 `0.88`/`0.66` 命中 0 次），
那 3 个 id（`2fc13ff8…`、`9b58909b…`、`592867f9…`）在 **2026-12-01 与 2026-12-04 两个快照里都不存在**。
因此本次不需要 Table 1 逐行数据即已闭合全部 0.94 题；Table 1 仍是"更紧常数"场景的备用资产。

### 3.2 Büthe 2018 — θ 的 √x 双侧（2 条 / 4,216）

| 题 | 需求 | 覆盖 |
|---|---|---|
| `9d71819f…`（2,109） | `1427 ≤ x ≤ 1e19`: `0.05√x < x−θ(x) ≤ 1.95√x` | 下侧 ← Thm 2(c)（`>0.05√x`, `x≥1`），上侧 ← Thm 2(b)（`≤1.95√x`, `x≥1423`）。窗口 `[1427,1e19]` ⊂ 两者；`0.05 ≥ 0.05`、`1.95 ≥ 1.95` |
| `4852f918…`（2,107） | `1e12 ≤ x ≤ 1e19`: `0 ≤ x−θ(x) ≤ 2√x` | 下侧 `0 ≥ 0` 由 2(c)（`0.05√x>0`）给出；上侧 `2 ≥ 1.95` 由 2(b) 给出 |

注：`9d71819f` 的 `plain_statement` 自带一句"印刷下限 1423 在 1427 以下失效"的注记；对**覆盖**无关紧要——
题目窗口从 1427 起，比定理窗口更窄，定理直接覆盖。

### 3.3 BKLNW 2021 附表 — ψ 的相对界（1 条 / 2,109）

> S. Broadbent, H. Kadiri, A. Lumley, N. Ng, K. Wilk, *Sharper bounds for the Chebyshev function θ(x)*,
> **Math. Comp. 90 (2021), no. 331, 2281–2315**, DOI `10.1090/mcom/3643`；arXiv:2002.11068。
> 文末 "Useful Tables"（源码 label `Section:Tables`）中 $\psi$ 表（label `Wedpsixvals`）：
> `|ψ(x) − x| < ε(b,b')·x` for every `e^b ≤ x ≤ e^{b'}`，其中 `b'` 是表中 `b` 的**下一行**；
> `b ∈ {20…2000}` 用 Büthe 方法算，`b ∈ {2500…25000}` 用 Platt–Trudgian 方法算。

被覆盖题 `ddcd9943…` 的 4 个合取项与本表 4 行**逐项对齐**：

| 区间 | 题要求 ε | 表值 ε(b,b') | 判定 |
|---|---|---|---|
| `[e^40, e^45]` | `1.93378e-8` | 行 b=40：`1.93378·10^-8` | 相等 |
| `[e^45, e^50]` | `1.09073e-8` | 行 b=45：`1.09073·10^-8` | 相等 |
| `[e^50, e^100]` | `1.11990e-9` | 行 b=50：`1.11990·10^-9` | 相等 |
| `[e^100, e^200]` | `2.45299e-12` | 行 b=100：`2.45299·10^-12` | 相等 |

（任务 `plain_statement` 写的是"Appendix B.1, Table 8"；我读到的是 arXiv 源码里的这张表，
**未与期刊版表号核对**，见 §6。）

### 3.4 BMOBR — ψ(x;q,a)（17 条 / 36,328）← 本次最大新增

> M. A. Bennett, G. Martin, K. O'Bryant, A. Rechnitzer, *Explicit bounds for primes in arithmetic progressions*,
> **Illinois J. Math.（"to appear"）**；arXiv:1802.00085v3（103 页）。**Theorem 1**（源码 label `main psi theorem`）：
> 对整数 `q ≥ 3`、`gcd(a,q)=1`，存在显式 `c_ψ(q), x_ψ(q)` 使
> `|ψ(x;q,a) − x/φ(q)| < c_ψ(q)·x/log x` 对所有 `x ≥ x_ψ(q)`，
> 且 `c_ψ(q) ≤ c_0(q)`、`x_ψ(q) ≤ x_0(q)`，其中
> `c_0(q) = 1/840 (3 ≤ q ≤ 10^4)`，`= 1/160 (q > 10^4)`；
> `x_0(q) = 8·10^9 (3 ≤ q ≤ 10^5)`，`= exp(0.03√q·log³q) (q > 10^5)`。
> 逐模数精确值 `c_ψ(q)` 在作者公布的数据表
> `http://www.nt.math.ubc.ca/BeMaObRe/c-psi-theta-pi/c_all_rounded.txt`（99,998 行，4.8 MB）。

覆盖比对：17 条题全部满足
- `3 ≤ q ≤ 105`（有的进一步限定 `q ≤ 30`、`q` 为奇数、`Odd x1`…），故 `q ≤ 10^4`；
- `x ≥ 8·10^9`（题面端点就是 `8000000000`、`10^10`、`10^12`，与定理的 `x_0` 完全对应）；
- 要求 `|∑_{n≤x, n≡a(q)} Λ(n) − x/φ(q)| ≤ x/(840·log x)`，恰好 `= c_0(q) = 1/840`。
因此**一条定理 + 一个常数**闭合，且不需要逐模数表。逐模数表给出的最大 `c_ψ(q)`（在各自 q 窗口内）
是 `5.3e-4 … 9.6e-4`，全部 `< 1/840 = 1.190e-3`，作为独立复核记录在 `MATCH.tsv`。

---

## 4. 不能闭合的情形（384 条 / 812,443）

### 4.1 `psi_in_ap` 剩余 63 条 / 134,917（最大的"差一点"集群）

| 子类 | n | 分 | 为什么不能 |
|---|---|---|---|
| 需要 `4√x` 型 AP 界（`q ≤ 52`/`≤105`, `x∈[1e10,1e12]`） | 20 | 42,845 | 已发表的无条件显式 AP 界只有 `O(x/log x)`（BMOBR）与 `x·exp(−c√log x)`（Ramaré 型）。把 BMOBR 的 `x/(840 log x)` 与题目要的 `4√x` 逐点比：`x=1e10` 时 `5.17e5` vs `4.0e5`（**只差 1.29 倍**），`1e11` 时差 3.7 倍，`1e12` 时差 **10.8 倍**（`4.31e7` vs `4.0e6`）——题目左端恰好压在定理下限 `x_0=8e9` 上方一点点，然后往大 x 迅速拉开。GRH 型 `√x·log²(qx)/8π` 更差（`x=1e10/1e12` 时系数 `21.1/30.4 ≫ 4`）。要覆盖只能靠 **Büthe 式对 Dirichlet L 的计算**（逐模数、带零点求和），公开文献没有这种表。 |
| 需要 `1.745√x` | 1 | 2,162 | 同上（更强） |
| 需要 `x/(1680 log x)` | 1 | 2,075 | BMOBR 逐模数表：该 q 窗口内最小 `c_ψ` 已 >`1/1680`（详见 4.2） |
| 需要 `x/(3360 log x)` | 6 | 12,969 | 见 4.2：`q ≤ 105` 内**最小** `c_ψ(q) = 3.665e-4 = 1/2729`，比 `1/3360 = 2.976e-4` 还大 → **任何 q 都不可能** |
| 需要 `x/(6720 log x)` | 2 | 4,124 | 同上（差 4.1 倍） |
| 需要 `x/(11200 log x)` | 1 | 2,180 | 同上（差 10.7 倍） |
| 两点（`Ico(x/2+1, x+1)` 差分） | 1 | 2,075 | 需 `ψ(x;q,a) − ψ(x/2;q,a)`；两次单点应用只能给 `≈1.5·c·x/log x`，本次未做该换算 |
| 捆绑/平均型（对 q 求和或取 sup） | 31 | 66,487 | 结论是"`∃` 逐模数误差函数 `ε(q)` 且 `∑_{q∈[√x,x^{3/5}]} ε(q) ≤ C x/log^κ x`"或 `sup_a`；这是 **Bombieri–Vinogradov 型平均输入**，点态显式界（无论多强）都推不出来 |

### 4.2 "常数不够"到底差多少（可判定为文献壁垒，不是检索遗漏）

从 BMOBR 公布的 `c_ψ(q)` 表（3 ≤ q ≤ 99999）直接算：

| q 窗口 | 表内最小 `c_ψ` | 最大 `c_ψ` | 池子要求 |
|---|---|---|---|
| `[3,105]` | `3.665e-4`（q=5）= 1/2729 | `9.591e-4`（q=104） | `1/1680 = 5.95e-4`（1 条）、`1/3360 = 2.98e-4`（6 条）、`1/6720`、`1/11200` |
| `[31,105]` | `4.390e-4`（q=97） | `9.591e-4` | `1/11200 = 8.93e-5` |

因为 `1/3360, 1/6720, 1/11200` 都**小于全表最小值 1/2729**，这些题在 BMOBR 体系内对**任何**模数都不可能被覆盖。
唯一可能松动的是"更紧的逐模数计算"（新论文/新数据），不是本文能补的。

### 4.3 `mertens_recip_sum` 10 条 / 21,247 — 只差一行表

任务要求（`λ(x) = ∑_{p≤x} 1/p`，`M = 0.26149 72128…` 用 tsum 精确定义）：
`log log x + M − 2.964e-6/log x ≤ λ(x)`（以及镜像的上界 `+6.836e-6/log x`），`x > 10^12`（部分到 `e^14`、`e^100`）。

已发表的最接近结果：
> S. Broadbent, A. Fiori, H. Kadiri, N. Ng, K. Wilk, *Bounds for Mertens Sums*, **arXiv:2608.01498**（2026-08），
> Theorem 2(ii)（label `1overpthm`）：`|λ(x) − log log x − M| ≤ A_ℓ(x_0)/(log x)^ℓ`（`x ≥ x_0`），
> 表 `Altable` 给 `A_1(x_0)`：`log x_0 = 25 → 1.5302e-5`，`30 → 1.2469e-6`，`35 → 1.0194e-7`，`50 → 1.1626e-9`…

**缺口是区间，不是常数**：表里 `log x_0 = 30 → A_1 = 1.2469e-6 ≤ 2.964e-6` 已经够强，但只对 `x ≥ e^30 = 1.0686e13`；
相邻行 `log x_0 = 25`（`x ≥ 7.2e10`）的 `1.5302e-5` 又比需求弱 5.2 倍。而 10 条题全部落在 `(1e12, e^30) = (1e12, 1.07e13)`
这一段**没有表格行**的地方（按两行线性内插，`A_1 = 2.964e-6` 的交点约在 `x ≈ 2e12`，正好卡在题目左端之上）。
→ 若把该文 (76) 式的闭式 `A_ℓ(x_0)` 在 `x_0 = 10^12` 求值且结果 ≤ `2.964e-6`，这 10 条即可闭合；本次**没有做该求值**
（需要 η_0 的 BKLNW 表值 + 三个修正项，属"复算"而非"引用"）。

### 4.4 其余 311 条 / 656,279 — 形状上就不是显式界

- `prime_pair_count` 155 / 330,035：结论形如 `{p : p, N−p 皆素数}.card ≥ 𝔖(N)·N/log²N` 或 `∑_{n} Λ(n)Λ(N−n) ≥ c·𝔖(N)N`。
  需要圆法（major/minor arc）主项 + 奇异级数，**没有任何已发表显式界是这个形状**（即使 GRH 也不行）。
- `complex_contour` 62 / 131,184：`(∫ …).re ≤ …`、`‖∑_{χ} …‖ ≤ …`——移线/留数输入，不是数论显式界。
- `sum_positivity` 36 / 76,485：显式多项目标的非负性（如 `∑_{n∈I} f(n) − (99/1000)|B|2^k ≥ 0`）。
- `existential_C` 31 / 63,854：`∃C, ∀x≥X₀, …`——没有具体常数，L1 公理无法直接给（需先取定 C 的形式）。
- `sieve_count` 16 / 34,627：加权筛计数 / `∏(1−1/p)` 乘积。
- `vonmangoldt_corr` 5 / 10,513、`character_sum` 5 / 7,504：相关和与特征和。
- `other` 1 / 2,077。

---

## 5. 新发现："一条定理闭合一大批"的机会

### 5.1 首选：BMOBR Thm 1（新增，17 条 / 36,328）

- **价值**：单条定理 = 36,328 分，是 Büthe θ 项（4,216）的 8.6 倍；且题面端点与定理的 `x_0 = 8e9`、`c_0 = 1/840`
  **完全同源**——几乎可以断定这批题就是按这条定理逐条改写的（推断，非证据）。
- **成本**：一条 L1 公理（`c_0 = 1/840, x_0 = 8e9, 3 ≤ q ≤ 1e4`）+ 一个 `abs_le`/`le_trans` 投影，
  与 Büthe 0.94 的用法同构；不需要 4.8 MB 的逐模数表。
- **推广面**：同一篇 Theorem 2/3 还给了 `θ(x;q,a)` 与 `π(x;q,a)` 的同型界（`c_0(q)`、`x_0(q)` 相同），
  以及 `Corollary 1.7`（`x ≥ 1000` / `x ≥ 10^6`）与 `Corollary 1.8`（所有 q）；
  本池目前没有 `θ(x;q,a)`/`π(x;q,a)` 题，但若后续出现，可立即复用。

### 5.2 次选：BKLNW 附表（23 行，覆盖 `[e^20, e^2000]`）

- 本次只闭合 1 条（2,109），但**表本身是通用资产**。我转录了 23 行（`b = 20…2000`，含 `b=50 → 100` 这种跳档），
  组成 22 个首尾相接的区间，覆盖 `[e^20, e^2000] = [4.85e8, 1e868]`；原表还继续给 `b = 2500…25000`（用 Platt–Trudgian 方法），
  本次未转录——本池里唯一需要 `x > 1e19` 的就是 `ddcd9943`（到 `e^200`），已由 `b=100` 那行覆盖。
- 用法注意：表的区间是 `[e^b, e^{b'}]`，`b'` 是**下一行**，不是 `b+5`；`b=50` 的下一行是 `100`（跳档）。

### 5.3 差一点的三个"只需补数据"的点

1. **AP `1/1680`（1 条，2,075）**：只要某篇文献对 `q ∈ [31,105]` 给出 `c_ψ(q) ≤ 5.95e-4` 的**逐模数**值即可
   （BMOBR 表内该窗口 `max = 9.59e-4`，`min = 4.39e-4`，即少数 q 已够、多数不够）。
2. **AP `4√x`（20 条，42,845）**：需要"Büthe 方法 + Dirichlet L 零点"的公开计算表（目前不存在）。
   这是全池**单个最大**的未闭合集群，也是唯一值得为它单独做计算的集群。
3. **Mertens（10 条，21,247）**：见 4.3，只差 `A_1(10^12)` 这一个数（或作者表里补一行 `log x_0 = 27.6`）。

---

## 6. 不确定点 / 未取得原文

| 项 | 状态 | 影响 |
|---|---|---|
| Büthe 2018 期刊 PDF | **未取得**（付费墙）。逐字读到的是 arXiv:1511.02032v2 源码 | 题号/常数与 PACK 一致；若期刊版改过 `0.94`/`10^19` 需重核 |
| BMOBR（Illinois J. Math.） | arXiv 页写 **"To appear"**，无卷期页码；我读的是 **v3**，其 Comments 明说"改进 Section 2 后**多数常数变了**" | 若期刊版常数再变，17 条判定需重跑（区间/常数都在 `theorems.py` 一处） |
| BKLNW 附表表号 | 池子写 "Appendix B.1, Table 8"；arXiv 源码只有 label `Wedpsixvals` | 未与期刊版表号核对；数值 4 行逐位一致 |
| mertens2026 | **预印本**（arXiv 2026-08），未见期刊版；且池子的 `2.964e-6 / 6.836e-6` **不在**该文任何表里 | 出处未确认；即使确认，仍有 4.3 的区间缺口 |
| Rosser–Schoenfeld 1962 / Dusart 2010 / Platt–Trudgian | **未用于任何覆盖**：池子里 `π(x)` vs `li(x)` 题 0 条、`θ` 的 `x/log^k` 题 0 条、`∑ log p/p` 题 0 条，这些定理无对象（Dusart 2010 源码已抓，`lit/dusart2010/`，仅作交叉核对备用） | 不影响结论；R–S 1962 原文未取得（无 PDF 工具） |
| 旧 handoff 的 "0.88/0.66 再覆盖 3 条" | **在本快照不成立**：全池 JSON 无 `0.88`/`0.66`；那 3 个 id 在 12-01/12-04 两快照均不存在 | 已在本报告 §3.1 更正 |
| `psi_in_ap` 31 条"捆绑/平均型" | 只做了结构判定，**没有**逐条尝试化归 | 若其中有实际等价于点态界的，可能多闭合几条（估计 ≤ 2–3 条） |
| 资源约束 | 未跑 `lean`/`lake`；HTTP 总量 ≈ 5.6 MB（arXiv 4 份源码 665,804 B + UBC 逐模数表 4,836,626 B + goldbach.tech 20,058 B + 2 个索引页 ≈ 43 KB），远低于 150 MB 上限，同域间隔 ≥ 1.2 s | — |
| 独立复核 | `tools/audit.py` 用另一套实现复算：57/57 一致、0 分歧 | 若将来改动 `theorems.py` 的常数，先跑 audit |

---

## 7. 可直接发到 GitHub discussion 的摘要（≤20 行）

```
Systematic L1 sweep over the free pool (441 tasks / 933,580 pts, snapshot 2026-12-04).

57 tasks / 121,137 pts (13.0%) are closable by four published explicit bounds:
  * Buethe 2018 (Math. Comp. 87, 1991-2009) Thm 2(a): |psi(x)-x| <= 0.94 sqrt(x), 11 < x <= 1e19
      -> 37 tasks / 78,484 pts   (already known)
  * Buethe 2018 Thm 2(b)+(c): 0.05 sqrt(x) < x-theta(x) <= 1.95 sqrt(x), 1423 <= x <= 1e19
      -> 2 tasks / 4,216 pts     (new)
  * Broadbent-Kadiri-Lumley-Ng-Wilk 2021 (Math. Comp. 90, 2281-2315), appendix psi table
      -> 1 task / 2,109 pts      (new; 4 table rows match its 4 conjuncts exactly)
  * Bennett-Martin-O'Bryant-Rechnitzer, Explicit bounds for primes in AP (Illinois J. Math., to appear)
      Thm 1: |psi(x;q,a) - x/phi(q)| < c_psi(q) x/log x, c_psi(q) <= 1/840 (3<=q<=1e4), x >= 8e9
      -> 17 tasks / 36,328 pts   (new; biggest single-theorem batch after Buethe)

Not closable (384 tasks / 812,443 pts): 155 need prime-pair/circle-method asymptotics; 63 more AP tasks
are 1.5x-10.7x too tight (the smallest tabulated c_psi(q) for q<=105 is 3.665e-4 = 1/2729, so the 1/3360
family is impossible for ANY modulus - a literature barrier, not a search gap); 20 AP tasks need a
4 sqrt(x) bound on [1e10,1e12], i.e. a Buethe-style computation for Dirichlet L; 10 Mertens tasks miss
only a table row (arXiv:2608.01498 Thm 2(ii) gives A_1 = 1.2469e-6 <= 2.964e-6 but only for x >= e^30,
while the tasks start at 1e12).
Caveat: BMOBR is "to appear" and its arXiv v3 says most constants changed vs v2 - re-check before trusting.
```

---

## 8. 给 lead 的下一步（按性价比排序）

1. **先拿 BMOBR 那 17 条（36,328 分）**：一条 L1 公理即可，证据列已在 `MATCH.tsv` 写好；
   id 清单：`grep -P "\tL1\t" handoff/litmatch/MATCH.tsv | grep BMOBR`。
2. 再拿 θ 两条（4,216）+ ψ 相对界一条（2,109）——都是"抄定理 + 一个 `abs_le`/`linarith` 投影"。
3. 37 条 0.94 题（78,484）按既有 Büthe 方案走，不需要 Table 1 逐行数据。
4. **不要**再去检索"更紧的 AP 常数"：`1/3360` 及更紧的 9 条（21,348 分）在任何已公布 `c_ψ(q)` 下都不可能，
   这是文献壁垒（最小 `c_ψ = 1/2729`）。
5. 若要继续扩分数，唯一值得投入计算的是 **20 条 `4√x` AP 题（42,845 分）**：需要 Büthe 方法 + Dirichlet L 零点的
   公开计算表（目前不存在）；其次是 Mertens 10 条（21,247）—— 只需作者补一行 `log x_0 ≈ 27.6` 的表值。

## 9. 文件

```
handoff/litmatch/
├── MATCH.tsv            441 行（每行一条题；L1 行给出定理名 + 窗口/常数比对；非 L1 行给出原因）
├── REPORT.md            本文件
├── summary.json         分族 / 分定理汇总（机器可读）
├── corpus_free.json     441 条 free 题 + 陈述 + 来源
├── match_rows.json      ψ/θ 族原子级解析结果
├── ap_rows.json         ψ(x;q,a) 族逐条判定
├── buckets.json         形状聚类中间结果
├── tasks_api/           6 条补抓的 API 响应
├── lit/
│   ├── buthe2018/       arXiv:1511.02032v2 源码（Theorem 2 逐字读到）
│   ├── bklmts2021/      arXiv:2002.11068 源码（附表 Wedpsixvals 23 行）
│   ├── bmobr2018/       arXiv:1802.00085v3 源码（Theorem 1 + 常数表样例）
│   ├── mertens2026/     arXiv:2608.01498 源码（Thm 2(ii) + Altable）
│   ├── dusart2010/      arXiv:1002.0442 源码（备用，未用于覆盖）
│   └── bmobr_c_table.tsv.gz   BMOBR 逐模数 c_psi(q) 表（3 ≤ q ≤ 99999，1.1 MB gz）
└── tools/
    ├── build_corpus.py  features.py  templates.py  classify.py   （普查/分族）
    ├── atoms.py         theorems.py                              （原子解析/定理库）
    ├── match.py         ap_check.py                              （覆盖判定）
    ├── assemble.py      audit.py                                 （汇总 / 独立复核）
    ├── coverage_engine.py                                        （早期原型，已被 match.py 取代）
    └── fetch_arxiv.py                                            （抓取，含 provenance）
```

复现：`python3 tools/build_corpus.py && python3 tools/match.py && python3 tools/ap_check.py && \
python3 tools/assemble.py && python3 tools/audit.py`
（BMOBR 逐模数表已固化到 `lit/bmobr_c_table.tsv.gz`，1.1 MB；原址
`http://www.nt.math.ubc.ca/BeMaObRe/c-psi-theta-pi/c_all_rounded.txt`。）
所有抓取物的 sha256 + 字节数记在各 `lit/*/PROVENANCE.json`。
