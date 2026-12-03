# Buthe2a — 单公理编译证据（REPORT）

**状态：✅ 编译通过（rc=0）。** 文件里只有一条自建公理（Büthe 2018 Thm 2(a)），其余是 5 条冻结池子任务的投影。
本目录之外的任何文件都没有改动；没有 lake build / lake update；没有 claim / submit / push。

## 1. 交付物

| 文件 | 字节 | sha256 |
|---|---:|---|
| `Buthe2a.lean`（**主交付**） | 4575 | `31af5bfcf0475003bce396ec6caad5684b13ba5b8121ff4f54ddf732b6d75068` |
| `Buthe2a.olean`（同一源编译产物） | 172880 | `00702dc4063c2c1c7473376fda6a1f1e0e176207dc3fa597c7ae48ac39df53d1` |
| `Buthe2a_fullImport.lean`（辅助：仅 `import Mathlib` 变体） | 4552 | `2ff987a046722f2d515a7af3f0b4969a9b83fb91885625f86c3401af7f300e08` |
| `run_lean.sh`（编译/看门狗） | 1891 | `2b52b14db3a690c571cf2d0fd0e36347045bf4dbeaf555ec797dbd505422b7ae` |
| `verify_stmts.py`（陈述逐字比对 + 禁用 token 审计） | 2279 | `88b776d0ee7ab1bfc0148deaed80a60c9984ddf7ab5e3418a5df0bd238f995ed` |

日志证据：`buthe2a_olean.log`（主编译，含 6 行 axioms）、`timev.log` + `timev.time`（精确峰值 RSS 测量）、`fullimport.log`（`import Mathlib` 复核）。

环境：Lean **4.36.0**（`/home/yanshiqwq/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean`，commit `611c117b`），
project 的 Mathlib 缓存（lakefile 钉 `fc4f59e5…`，本地 checkout HEAD `287a2095`）。只用了 `lean -j1`，没有 `lake build`。

## 2. 编译结果（主文件）

实际命令（脚本自动：先 `lake env printenv LEAN_PATH`，再在源文件目录下编译，以便 `-o` 的 root 正确）：

```bash
cd handoff/leanproof && ./run_lean.sh Buthe2a.lean buthe2a_olean -o Buthe2a.olean
# 即 cwd=handoff/leanproof:
#   LEAN_PATH=$(cd goldbach-work/lean && lake env printenv LEAN_PATH) \
#   lean -j1 -o Buthe2a.olean Buthe2a.lean
```

- **rc = 0**；耗时 **6.049 s**（带 `-o`）/ **5.06 s**（不带 `-o`）；峰值 RSS 精确值 **3,190,948 kB = 3,116 MB ≈ 3.12 GB**
  （`/usr/bin/time -v` 的 `Maximum resident set size`；另有一路 3 s 轮询 `/proc/<pid>/status` 的看门狗，测得 3059 MB，两路一致）。
- 看门狗：每 3 s 采样，阈值 10000 MB，**未触发**。编译前 `free -g` available = **12 GB**（要求 ≥ 8）。
- 全程本任务只有 **1 个** lean 进程、`-j1`；同机预存的 square-packing lean 进程（PID 16458，≈4.2 GB）一直在跑，
  未干扰（总占用 ≈7.3 GB < 15 GB）。日志 `buthe2a_olean.log` 里 **没有 warning / error / sorry 字样**。
- 辅助变体 `Buthe2a_fullImport.lean`（`import Mathlib`）：rc = 0，12.065 s，峰值 **6690 MB**，axioms 输出与主文件逐字相同（`fullimport.log`）。

## 3. `#print axioms` 原文（`buthe2a_olean.log` 全文照抄）

```
'buthe_theorem_2a' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2a.task_cc06f2117ef76f499077bcc3' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2a.task_dc020fe256f426af9c414594' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2a.task_8ad20b50f23b0177733da610' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2a.task_e2fa1784786a076297930b27' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
'Buthe2a.task_8c8d4336aafe8cf26e14733f' depends on axioms: [buthe_theorem_2a, propext, Classical.choice, Quot.sound]
```

即：每条定理只依赖**那一条公理** + `propext` / `Classical.choice` / `Quot.sound`，没有别的。

## 4. 覆盖的池子任务（5 条，全部逐字）

定理类型逐字取自 `handoff/triage/tasks_api/<task-id>.json` 的 `statement` 字段（2026-12-04 快照），
`verify_stmts.py` 做空白归一化后 5/5 MATCH（见其输出）。

| # | 池子 task id | points | 形状 / 区间 | 文件内定理 |
|---:|---|---:|---|---|
| 1 | `L-goldbach-cut-cc06f2117ef76f499077bcc3` | 2011 | 双侧 `\|ψ−x\| ≤ .94√x`，[1e13, 1e14] | `Buthe2a.task_cc06f2117ef76f499077bcc3` |
| 2 | `L-goldbach-cut-dc020fe256f426af9c414594` | 1999 | 双侧，`0<x` 且 (1e12, 1e14] | `Buthe2a.task_dc020fe256f426af9c414594` |
| 3 | `L-goldbach-cut-8ad20b50f23b0177733da610` | 1992 | 双侧，[1e15, 1e17] | `Buthe2a.task_8ad20b50f23b0177733da610` |
| 4 | `L-goldbach-cut-e2fa1784786a076297930b27` | 1996 | 上侧 `ψ−x ≤ .94√x`，[1e16, 1e17] | `Buthe2a.task_e2fa1784786a076297930b27` |
| 5 | `L-goldbach-cut-8c8d4336aafe8cf26e14733f` | 1982 | 下侧 `−.94√x ≤ ψ−x`，(9999999999, 1e19] | `Buthe2a.task_8c8d4336aafe8cf26e14733f` |

证明形态：双侧 = `exact buthe_theorem_2a x h11 h19`；上侧 = `(abs_le.mp …).2`；下侧 = `(abs_le.mp …).1`。
`11 < x` 与 `x ≤ 10^19` 各自由冻结前提经 `norm_num`（数值幂）+ `linarith` 得到。没有 `norm_num` 之外的数值决策过程。

## 5. 唯一公理

```lean
axiom buthe_theorem_2a :
    ∀ x : ℝ, 11 < x → x ≤ 10 ^ 19 → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x
```

与 `handoff/buthe/PACK.md` §3.5、`handoff/buthe/DESIGN.md` §3.2 的写法逐字一致。
论文印刷形式是 `|x − ψ(x)| ≤ 0.94√x`（`11 < x ≤ 10^19`）；本文件按 PACK/brief 用 `|ψ(x) − x|`，两者只差 `|a−b|=|b−a|`。
公理覆盖的区间/常数与论文一致，没有放宽也没有收紧。

## 6. 弱化 / 偏差说明（审计必读）

1. **公理仍是公理**：这是把一条 L1 受信定理"编译化"为可核验的推导，不是把 Büthe Thm 2(a) 形式化证明了。论文证明本身未在 Lean 中复现（PNT+ 的 `theorem_2a` 至今 `sorry`）。
2. **只覆盖 37 条 Büthe-2a 任务中的 5 条**（挑的是形状/区间最干净的 5 条）。其余 32 条没有落进本文件；它们用同一套 3 行投影应同样可过，但**未编译即未证**。BMOBR（`ψ(x;q,a)`，需 AP 桥）按 brief **未做**，留作下一步。
3. **写成命名 theorem 而不是裸 `example`**：因为 `#print axioms` 必须点名常量才能逐条给出审计行。定理类型（冻结陈述）逐字未动，这是加强不是弱化。
4. **没有新建/修改平台任务文件**：`lean/Conjectures/Cuts/Task*.lean` 未触碰，本文件夹里也没有伪造 Task 文件；因此严格的结论是"冻结命题可从公理推出"，而不是"平台任务文件已能编译"。平台任务文件的语境是 `import Mathlib`，已用 `Buthe2a_fullImport.lean` 在同一语境下复核通过。
5. **points 取自 2026-12-04 快照**（如 cc06f = 2011），与更早的 `MATCH.tsv`（2196）不同；命题文本不受影响。
6. 没有 `sorry`、没有 `admit`、没有 `native_decide`/`decide!`/`implemented_by`；`verify_stmts.py` 在去注释后的源码上核对：**axiom 声明数 = 1**，禁用 token 0 次。
7. 本文件不 claim 任务已解决：落地仍需平台侧把证明体接进任务文件并走提交流程（本轮明确不做）。

## 7. 最大卡点

编译本身没有卡点（主文件一次过，6 s / 3.1 GB）。真正的边界只有两条：**(a)** 公理是受信输入不是证明；
**(b)** 覆盖面 5/37（BMOBR 完全未动）。技术上唯一的小坑是 `lean -o` 要求源文件位于 Lean 的 root 目录内
（否则 `input file … must be contained in root directory`），已在 `run_lean.sh` 里通过"在源文件目录下编译"解决。

## 8. 复现

```bash
export ELAN_HOME=/home/yanshiqwq/.elan; export PATH=$ELAN_HOME/bin:$PATH
cd /home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e/handoff/leanproof
./run_lean.sh Buthe2a.lean check -o Buthe2a.olean   # 期望 rc=0 + 6 行 axioms
python3 verify_stmts.py                             # 期望 RESULT: OK
```
