# Buthe2a_Full + Bmobr — 54 条冻结陈述的编译证据（REPORT_FULL）

**状态：✅ 阶段 A 37/37、阶段 B 17/17 全部完成并编译通过（rc=0）。**
两个 Lean 文件各自恰好声明 **1 条自建公理**，合计 **2 条受信输入**；两条公理分居两文件，
**没有被合并成一条**。共覆盖 **54 条**冻结池子任务、**114,812 分**（`MATCH.tsv` 2026-12-04 口径）。

执行：`w15-fullproof`，2026-12-04。未 claim / 未 submit / 未发帖；未 `lake build`；
未改平台任务文件；只在 `$WS` 内写文件。全程 `lean -j1`、单进程。

---

## 1. 交付物

| 文件（相对 `handoff/leanproof/`） | bytes | sha256 | 说明 |
|---|---:|---|---|
| `Buthe2a_Full.lean` | 27589 | `75b8a087f08cf79cda8502abaa3d2ff69044aa06191506d84b374885f27d343d` | 阶段 A：37 条 Büthe-2(a) 任务 + 唯一公理 |
| `Bmobr.lean` | 16276 | `1c53d41e6a05a07a2bf516e778f08ecf1b1d364af597def3b87829e79e1f5c41` | 阶段 B：17 条 BMOBR 任务 + 第 2 条公理 + 已证桥 |
| `COVERAGE.tsv` | 4081 | `2521f1629fab91d2ada451ce0c90f3e04e6158716afd877f7fe9498b9910088d` | 54 行覆盖表 |
| `full.log` | 4735 | `dc37c71d15702651a258f7af89abc17b74fafcc70bed122d85a6f42ce8f6bc19` | 阶段 A 编译日志（38 行 `#print axioms`） |
| `bmobr.log` | 2359 | `acb219c2a38026fe4af97dd4f554d41ff4c6201dcbcebebb073711577099c273` | 阶段 B 编译日志（19 行） |
| `verify_full.out` / `verify_bmobr.out` | — | — | `verify_stmts.py` 输出，两者 `RESULT: OK` |
| `timev_full.log` / `timev_bmobr.log` | — | — | `/usr/bin/time -v` 原始记录 |
| `gen_full.py` / `gen_bmobr.py` / `make_coverage.py` | — | — | 生成脚本（复现用；无随机性） |
| `verify_stmts.py` | — | — | 已泛化：自动发现 `task_<hex>`、多文件、`EXPECTED_AXIOMS` |

`Buthe2a.lean`（最小版）及其 5 条定理未改动，`verify_stmts.py Buthe2a.lean` 仍 5/5 MATCH、OK。

---

## 2. 编译记录（rc / 耗时 / 峰值 RSS / `#print axioms`）

命令（脚本内部先取 `lake env printenv LEAN_PATH`，再在源文件目录下以 `lean -j1` 编译，
以便 `-o` 的 root 正确；从未调用 `lake build`）：

```bash
cd $WS/handoff/leanproof
./run_lean.sh Buthe2a_Full.lean full  -o Buthe2a_Full.olean
./run_lean.sh Bmobr.lean          bmobr -o Bmobr.olean
# 等价于：
LEAN_PATH=$(cd $WS/goldbach-work/lean && lake env printenv LEAN_PATH) \
  ~/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean -j1 -o <X>.olean <X>.lean
```

| 文件 | rc | 耗时（看门狗） | 耗时（`time -v`） | 峰值 RSS（看门狗） | 峰值 RSS（`time -v`） | axioms 行 | warning/error |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Buthe2a_Full.lean` | **0** | 15.079 s | **14.27 s** | 3,156 MB | **3,241,992 kB = 3,166 MB** | **38** | **0** |
| `Bmobr.lean` | **0** | 9.050 s | **7.83 s** | 3,645 MB | **3,753,692 kB = 3,666 MB** | **19** | **0** |

- 看门狗每 3 s 轮询 `/proc/<pid>/status`，阈值 10 GB，未触发；其"耗时"含最多一个 3 s 轮询粒度，
  `time -v` 是精确值。两路 RSS 相差 <0.6%，互相印证。
- 每次起编译前 `free -g` available = **12 GB**（要求 ≥8 GB）；全程同一时刻只有 1 个 `lean` 进程、`-j1`。
  同机 20 小时 square-packing 复现进程（约 2.0 GB RSS、98.5% CPU）一直在跑，未受干扰。
- 两文件合计 57 行 `#print axioms` 原文见附录 A（`full.log`、`bmobr.log` 全文照抄）。

`#print axioms` 结论：

- `Buthe2a_Full.lean`：38 行（1 条公理 + 37 条定理）**全部**为
  `[buthe_theorem_2a, propext, Classical.choice, Quot.sound]`；没有任何一行多出别的公理。
- `Bmobr.lean`：17 条任务定理 + 公理本身共 18 行为
  `[bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]`；
  桥 `psiAP_nat` 的 1 行为 `[propext, Classical.choice, Quot.sound]`（**桥是证明，不是公理**）。

示例（原文）：

```
'Buthe2aFull.task_cc06f2117ef76f499077bcc3' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Bmobr.task_ac21cbfc6b3ea0da898faa58' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'psiAP_nat' depends on axioms: [propext, Classical.choice, Quot.sound]
```

---

## 3. 阶段 A：Büthe 2018 Thm 2(a) 的 37/37 全覆盖

- **选行**：`MATCH.tsv` 中 `covering_theorem` 含 `Buethe` 且 `needed_const_range` 含 `0.94` 的行，
  脚本内 `assert len(rows) == 37`；`MATCH.tsv` 分数合计 **78,484**。
- **陈述来源**：`handoff/triage/tasks_api/*.json`（2026-12-03 16:34 冻结快照，607 条），
  37 条全部命中，无需补抓。每条定理类型是该 JSON `statement` 字段的**逐字**复制（仅换行/空白归一化），
  `verify_stmts.py` 复核 **37/37 MATCH**。
- **同一快照的 `points` 合计 71,679**，与 `MATCH.tsv`（78,484）不同——平台分数在两次快照间漂移；
  两个值都记入 `COVERAGE.tsv`（见 §6）。
- **证明形态**：每条一律三步：`intro` → `h11 : 11 < x1` → `h19 : x1 ≤ 10^19` → 代入公理。
  `proof_lines`（含 `:= by` 行、不含类型行）9–12 行/条。结论形态分布：
  - 15 条 上侧 `psi x - x ≤ 0.94√x`（`(abs_le.mp …).2`）
  - 12 条 双侧 `|psi x - x| ≤ 0.94√x`（直接代入）
  - 4 条 下侧 `-0.94√x ≤ psi x - x`（`(abs_le.mp …).1`）
  - 3 条 下侧 `x - psi x ≤ 0.94√x`（`.1` 后 `linarith`）
  - 1 条 双侧 ∧ `0 ≤ x` 合取（`constructor`，第二支由 `h11` 经 `linarith`）
  - 1 条 上侧 `psi x ≤ x + 0.94√x`（`.2` 后 `linarith`）
  - 1 条 下侧 `x - 0.94√x ≤ psi x`（`.1` 后 `linarith`）
- **端点处理**：全部纯数字端点用 `norm_num` + `linarith`；5 条含 `√` 端点的任务单独处理，仍只用
  Mathlib 真实引理：
  - 下界 `10^12·√10 ≤ x`：`Real.one_le_sqrt` + `nlinarith`；
  - 下界 `√(10^12·10^13) ≤ x`、`√(10^16·10^19) ≤ x`：`Real.lt_sqrt` + `norm_num`；
  - 上界 `x ≤ √(10^12·10^13)`、`x ≤ √(10^16·10^19)`：`Real.sqrt_le_iff` + `norm_num`。
- 公理声明（全文）：

```lean
axiom buthe_theorem_2a :
    ∀ x : ℝ, 11 < x → x ≤ 10 ^ 19 → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x
```

---

## 4. 阶段 B：BMOBR Thm 1.1 的 17/17

**第 2 条受信输入**（`Bmobr.lean` 中唯一 axiom）：

```lean
axiom bmobr_thm1_1_blanket (q a : ℕ) (x : ℝ)
    (hq3 : 3 ≤ q) (hq4 : q ≤ 10 ^ 4) (ha : a.Coprime q)
    (hx : (8 * 10 ^ 9 : ℝ) ≤ x) :
    |psiAP x q a - x / (q.totient : ℝ)| < x / (840 * Real.log x)
```

- **出处**：Bennett–Martin–O'Bryant–Rechnitzer, *Explicit bounds for primes in arithmetic progressions*,
  Illinois J. Math. **62** (2018) 427–532, **Theorem 1.1**, eqs. (1.9)–(1.11)
  （arXiv:1802.00085v3 的 Theorem 1）。本地逐字审计（LaTeX 源 + 期刊 PDF + `c_all_rounded.txt`）
  见 `handoff/bmobr/STMT.md`：`c_0(q)=1/840`（3≤q≤10^4）、`x_0(q)=8·10^9`、原文严格 `<`。
- **为什么这仍是"一条定理"而不是新数学假设**：公理是 (1.9) 代入 `c_ψ(q) ≤ c_0(q)=1/840`
  与 `x_ψ(q) ≤ x_0(q)=8·10^9` 后的**直接推论**（论文的 ∃c_ψ、∃x_ψ 被这两条显式上界吸收），
  常数与阈值都取论文原值，没有放宽；`(1/840)·x/log x` 与 `x/(840·log x)` 只是域恒等式；
  论文的 `<` 对任务的 `≤` 只差 `le_of_lt`。**这是本证据集里唯一一条"定理 + 常数表"形式的受信输入，
  已在 §8 弱化说明中单列。**
- **`psiAP` 定义**（论文词汇，`Real x`）：
  `∑ n ∈ range (Nat.floor x + 1), if n % q = a % q then Λ n else 0`。
  它把 `n=0,1` 也纳入求和；因 Mathlib 的 `vonMangoldt 0 = vonMangoldt 1 = 0`，与论文
  "对素数幂求和" 的定义一致（约定说明，见 §8）。
- **桥（已证明，非公理）**：

```lean
theorem psiAP_nat (q a n : ℕ) :
    psiAP (n : ℝ) q a
      = ∑ k ∈ Finset.range (n + (1 : ℕ)) with k % q = a % q,
          ArithmeticFunction.vonMangoldt k := by
  simp only [psiAP, Nat.floor_natCast]
  rw [Finset.sum_filter]
```

  这正是平台陈述里 `∑ x11 ∈ Finset.range (x3+1) with x11 % x1 = x2 % x1, Λ x11` 的形式。
  桥本身 `#print axioms` 只有 `propext / Classical.choice / Quot.sound`（无自建公理）。
- **17/17 全覆盖**：陈述来自同一冻结快照，`verify_stmts.py` **17/17 MATCH**。
  证明 7–8 行/条：`omega` 由 `x1 ≤ 105`（或 `x1 ≤ 30`）得 `x1 ≤ 10^4`，
  `exact_mod_cast` 把 `8000000000 ≤ x3` 抬到 ℝ，代入公理，`rw [psiAP_nat] at h`，
  最后按结论形态 `le_of_lt` / `(abs_le.mp …).2` / `(abs_le.mp …).1`。
  形态：12 条双侧、3 条上侧、2 条下侧；任务里 `Odd`、`Even`、`10 < x`、`x ≤ 2a` 等多余前提
  只弱化陈述，证明中不用。
- **没有采用** LEAN.md §4 警告的捷径（直接把 `ExplicitAPBound`（Nat 形式）设为公理）；
  受信输入保持在论文的实变量词汇，Nat↔Real、`<`→`≤`、`Λ(0)=Λ(1)=0` 全部由已证桥承担。

---

## 5. 两条受信输入（明确声明）

本证据集**恰好两条**受信输入，分居两个文件，每个文件各 1 条 `axiom`，互不 import、**未合并**：

1. `Buthe2a_Full.lean`：`buthe_theorem_2a` — Büthe 2018 Thm 2(a)，`11 < x ≤ 10^19`，`0.94√x`；
2. `Bmobr.lean`：`bmobr_thm1_1_blanket` — BMOBR 2018 Thm 1.1 的小模数推论，`3 ≤ q ≤ 10^4`，
   `x ≥ 8·10^9`，`1/840`。

两文件都只 import Mathlib（`Mathlib.NumberTheory.Chebyshev`；Bmobr 另加 `Mathlib.Tactic`），
不 import 任何平台任务文件或彼此。

---

## 6. `COVERAGE.tsv`

- **54 行数据**（+1 表头）：阶段 A 37 + 阶段 B 17；`compiled` 列 **54/54 = yes**。
- `points` 列合计 **114,812**（= 78,484 + 36,328，`MATCH.tsv` 口径；与 litmatch 报告的 57 条
  121,137 分减去本任务未做的 3 条 6,325 分一致）。
- 第 6 列 `points_snapshot` 记录**同一冻结陈述快照**（2026-12-03 16:34）里的 `points`：
  阶段 A 71,679 + 阶段 B 33,178 = **104,857**。两列差异纯粹是平台分数漂移（任务本身/陈述文本不变），
  按 brief 要求把"抓取时刻"的值一并记录。BMOBR 的 `MATCH.tsv` 分数来自 2026-12-04 的池快照。
- `proof_lines` 定义：证明体物理行数（含 `:= by` 行，不含定理类型行）；范围 7–12。
- `axiom_used`：阶段 A `buthe_theorem_2a`（37 行），阶段 B `bmobr_thm1_1_blanket`（17 行）。

---

## 7. 与最小版（`Buthe2a.lean`，5 条）的差异

| 项 | 最小版 | 本版 |
|---|---|---|
| 覆盖 | 5 条 / 9,980 分 | **54 条 / 114,812 分**（37 Büthe + 17 BMOBR） |
| 自建公理 | 1 条 | **2 条，分居两文件**（每文件各 1 条） |
| 文件 | `Buthe2a.lean` | `Buthe2a_Full.lean`（namespace `Buthe2aFull`）+ `Bmobr.lean`（namespace `Bmobr`） |
| 桥 | 无 | `psiAP_nat`（已证，非公理） |
| 验证脚本 | 5 条硬编码映射 | 自动发现全部 `task_<hex>`、支持多文件/`EXPECTED_AXIOMS`；对最小版回归仍 5/5 OK |
| 审计产物 | `REPORT.md` | 本报告 + `COVERAGE.tsv` + 完整编译/`time -v` 日志 |

证明风格未变：命名 `theorem`（便于逐条 `#print axioms`）、冻结类型逐字、只做真实推导。

---

## 8. 弱化 / 约定说明（审计必读）

1. **公理仍是公理**：两条受信输入都是已发表定理的"编译化"，论文证明未在 Lean 中复现。
   本证据证明的是"54 条冻结命题可从这 2 条定理推出"，不是"这 2 条定理被形式化证明"。
2. **BMOBR 公理是推论形式**：它不是 (1.9) 的单行照抄，而是 (1.9)+(1.10)+(1.11) 的合成
   （∃c_ψ、∃x_ψ 被显式上界替换）。这是本证据集唯一需要读者额外核对的地方；
   `handoff/bmobr/STMT.md` 已逐行比对 arXiv v3 LaTeX 源与 IJM PDF，常数/阈值无任何放宽。
3. **`psiAP` 端点约定**：`range (floor x + 1)` 含 0、1；因 `Λ 0 = Λ 1 = 0`，与论文
   "对素数幂 p^n ≤ x 求和" 相同。该约定同时出现在公理与桥中，未单独证明 `Λ 0 = Λ 1 = 0`。
4. **陈述逐字**：54/54 与平台快照逐字一致（空白归一化后），未改弱、未加强；命名 theorem 是加强审计粒度。
5. **分数漂移**：`points`（MATCH 口径）与 `points_snapshot`（陈述冻结口径）不同，两者都在表中；
   不把任一值当作"当前实时分"。
6. **平台语境**：未把证明体接进平台 `Conjectures/...` 任务文件（未触碰任何平台文件），
   因此严格结论是"冻结命题可从公理推出"，不是"平台任务已可编译/可提交"。本任务明确不 claim、不 submit。
7. **禁用项**：两文件去注释后 `axiom` 数各为 1；无 `sorry`、`admit`、`native_decide`、`decide!`、
   `implemented_by`、`#eval`（`verify_stmts.py` 自动审计，见输出）。
8. **`q` 的上界**：BMOBR 公理要求 `q ≤ 10^4`，任务只给 `q ≤ 105`，方向一致，无间隙。

---

## 9. 为什么是 54，而不是 litmatch 的 57

litmatch 的 57 条 L1 = 本证据的 54 条 + 下面 3 条；这 3 条需要第 3/第 4 条受信输入，
超出 brief 的"1–2 条公理"预算，**按要求未做**：

| task_id | points | 需要的定理 |
|---|---:|---|
| `L-goldbach-cut-9d71819fe7ab5e3668be5390` | 2,109 | Büthe 2018 Thm 2(b) + 2(c)（θ，`0.05√x` / `1.95√x`） |
| `L-goldbach-cut-4852f9188fd05dfe6564b445` | 2,107 | Büthe 2018 Thm 2(b) + 2(c)（θ，`0` / `2√x`） |
| `L-goldbach-cut-ddcd994327b2928ec65b3f50` | 2,109 | BKLNW 2021 附表（`|ψ−x| < c·x`，c≈1e-8…1e-12） |

它们不能由 Thm 2(a) 推出：θ 的下界 `x − θ(x) ≤ 0.05√x` 强于 ψ 能给的 `0.94√x`。
若下一轮允许 4 条受信输入，可再扩 3 条 / 6,325 分；技术形态与阶段 A 同类（1 行投影）。

---

## 10. 最大卡点

- **编译层面没有卡点**：两个文件都是一次编译通过（新代码 0 error、0 warning）。
- 唯一的真实风险是 BMOBR 的 Nat↔Real 桥（平台 `Finset.range (x+1) with …` 形式 vs 论文的
  实变量 ψ），它**一次通过**：`Nat.floor_natCast` + `Finset.sum_filter` 共 2 个引理。
- 边界是**证据论边界**而非工程边界：整套结论的可信度等于 2 条公理的可信度；
  真正剩余的工作是形式化 Büthe/BMOBR 的论文证明（远超本预算），或把已编译推导接进平台任务文件并走提交流程。

---

## 11. 复现

```bash
export ELAN_HOME=/home/yanshiqwq/.elan; export PATH=$ELAN_HOME/bin:$PATH
cd $WS/handoff/leanproof

# 1) 重新生成（无随机性）
python3 gen_full.py          # -> Buthe2a_Full.lean (37 theorems)
python3 gen_bmobr.py         # -> Bmobr.lean (17 theorems + bridge)
python3 make_coverage.py     # -> COVERAGE.tsv

# 2) 编译（每次先确认 free -g available >= 8G；只跑一个 lean）
./run_lean.sh Buthe2a_Full.lean full  -o Buthe2a_Full.olean   # 期望 rc=0 + 38 行 axioms
./run_lean.sh Bmobr.lean          bmobr -o Bmobr.olean        # 期望 rc=0 + 19 行 axioms

# 3) 陈述与禁用项复核
python3 verify_stmts.py Buthe2a_Full.lean    # 37/37 MATCH, RESULT: OK
EXPECTED_AXIOMS=1 python3 verify_stmts.py Bmobr.lean  # 17/17 MATCH, RESULT: OK
python3 verify_stmts.py Buthe2a.lean         # 最小版回归 5/5, RESULT: OK

# 4) 精确峰值 RSS（可选）
LEAN_PATH=$(cd $WS/goldbach-work/lean && lake env printenv LEAN_PATH) \
  /usr/bin/time -v $ELAN_HOME/toolchains/leanprover--lean4---v4.36.0/bin/lean \
  -j1 -o Buthe2a_Full.olean Buthe2a_Full.lean
```

---

## 附录 A：`#print axioms` 原文（`full.log` 38 行，逐字）

```text
'buthe_theorem_2a' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_cc06f2117ef76f499077bcc3' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_dc020fe256f426af9c414594' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_1244051226c122061f4b3ec3' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_6dd9c5671c5150dd94a2badd' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_e2fa1784786a076297930b27' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_c445b93e5ccf44f59a402485' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_8ad20b50f23b0177733da610' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_8c8d4336aafe8cf26e14733f' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_af6b70c951568623abfc80d0' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_bf99458b63cd7d88a67f5614' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_498840293f696e4e9bc7dcd0' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_55cbc7703cb275ccd2356327' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_812e3a374e7fafc74e4a1b4c' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_ed01bc2110840266d34f0ce9' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_71df45848647d9192117ae93' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_825b27be4b7289aa20ded7b7' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_18aa7d21e1283178e76f1209' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_8b8d13cc21972c8e848bf860' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_b0825e6604efcdfa590e1f2c' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_5f14d658274c7588198982f5' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_80a670279a79c97fd257ca60' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_500ad90de54cd094869c6a59' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_e66717d13b445cc78d43d3b5' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_08437a2fe7b06764506b7704' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_50704961094d2c982424f4c5' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_ed413d7558e2a025ed8c5443' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_fb2c441af1c9e20115063e05' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_4cf4b6462039d74d1b38c388' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_9e35162ccd3a887fd15c4f7e' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_cae381bd0714d9cb12994231' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_59e1c58c31d10c92ff839ba0' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_b731fc55779d7b5571ba52a2' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_1237ef4b01e4e1d51b71f01b' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_49562f55ceaf3164fb89b51a' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_6c1a5c776f4e091c4b7fdfe2' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_cf3025c3b3283fe1fd97786a' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2aFull.task_ff33afb52859eb3c3f708d6b' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
```

## 附录 B：`#print axioms` 原文（`bmobr.log` 19 行，逐字）

```text
'bmobr_thm1_1_blanket' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'psiAP_nat' depends on axioms: [propext, Classical.choice, Quot.sound]
'Bmobr.task_ac21cbfc6b3ea0da898faa58' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_10797a62cd6af1a82d2f6e56' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_6f45adaf7a957b962a2f766b' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_67e91b9225d5ec6de3e5ee0a' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_85ed6f8b6e2169f99c82f19b' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_d0a8995041e206fe36cb9c8a' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_8db46434cc03d5f1c40587a3' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_f018922cb96b55bc467ee2de' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_ebd65971772cd0960bdbc27c' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_efffdf1e2a405c12cc38a31b' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_6d87ee809bbf383799992c4c' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_8f9df0999f9efb43c5202775' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_cd1f9bf54c9d1b43dfffad84' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_763ccc578a7c17c4ef193875' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_b90b40306b82c88bfc92f078' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_04053f397f27a918475d3cf7' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
'Bmobr.task_b0ff81cb33d2ffeff9994238' depends on axioms: [bmobr_thm1_1_blanket, propext, Classical.choice, Quot.sound]
```
