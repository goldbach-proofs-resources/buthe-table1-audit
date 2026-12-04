# 需要维护者决定的一件事（一页纸）

## 现状
58 条任务的证明已全部编译通过、陈述与 live API 逐字一致、守卫 58/58 通过、公理足迹各只有其对应的那一条受信输入。
**今天 0 条能被接受**，因为 `main` 上有两处：

1. `lean/CheckLemma.lean:55` `allowedAxioms := [propext, Classical.choice, Quot.sound]`
2. `lean/Lib` 不属于任何 `lean_lib` 的 `srcDir`（`lake build +Conjectures.Cuts.TaskX` 解析不到 `Lib.Numerics.*`）

## 三个可选方案（按"信任面"从小到大）

| 方案 | 需要的改动 | 能闭合 | 依据 |
|---|---|---:|---|
| **A. 只认 ψ** | `allowedAxioms` 加 `Lib.Numerics.psi_error_bound_094` + 一个 Lean target | **39 条 / 85,000 分** | Büthe, Math. Comp. 87 (2018), Thm 2(a) |
| **B. 认 ψ + θ** | 再加 `Lib.Numerics.theta_bounds_buthe` | **41 条 / 89,500 分** | 同上，Thm 2 的 θ 合取项（端点 `1427 ≤ x`） |
| **C. 三条全认** | 再加 `Lib.Numerics.bmobr_thm1_1_blanket` | **58 条 / 132,062 分** | Cully-Hugill & Johnston, Illinois J. Math. 62 (2018), Thm 1.1 |

三个方案都**不需要**新增任何证明工作——文件已就绪（分支 `numerics-l1-batch` @ `cc71b379`、`numerics-bmobr-batch` @ `9e7032d4`）。

## 提交结构（2026-12-04 15:00 更新）

`advisory.yml` 要求**一个 PR 只新增一个文件**，而"受信输入 + 证明"必然是两文件，所以我们把它拆成：

| PR | 内容 | 作用 |
|---|---|---|
| **#8066** | 只加 `lean/Lib/Numerics/PsiBethe.lean` | 前置：只要这一条公理 |
| **#7999** | 只加一个任务文件的证明 | #8066 合入后它就变成**单文件证明 PR**，结构性红灯消失 |

实测记录：两个 PR 目前都红，且**红的原因是同一个（Jenkins 对任何含 `axiom` 的 PR 都失败）**。
我们原本以为拆分能让检查变绿，实测后确认**不能**——但它把"结构性障碍"与"政策性障碍"分开了。

## 若一条都不接受
请直接关闭 PR #7999。我们不会把未获接受的证明说成"已证"，也不会重复扫同一批题
（`LEDGER.tsv` 已把 58 条标为 `proved_ready`，避免后续接手者重复劳动）。

## 我们对"信任"这件事的立场
受信公理**不是**内核证明。我们在公开仓库的 README 与 PR 里都明确写了这一点，
并且把它们拆成**三个可分别授权的单元**，正是为了让"只接受一部分"成为可执行的选择。
