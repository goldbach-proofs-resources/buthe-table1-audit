# REPORT — trusted `Numerics` bundle: patch draft against `main @ 78e1621`

## 摘要（13 行）

1. **状态**：补丁草案完成、`git apply` 可过；未向 `goldbach-proofs` push、未开 PR、未发 discussion；未跑 `lean`/`lake`。
2. **基线**：`main @ 78e162150140b793c24b4663c0d052fd7b7bc7bd`；四个被改文件在 `fba525d`/`8ea48bc`/`78e1621` 上 sha256 完全一致。
3. **RFC 三处**：`tools/goldbach.py:490`；`outside-guard.mjs:171`（`PROJECT_RE`）、`:172`（`BASE_ROOT_RE`）。
4. **实测还需 3 处**（同一白名单）：`MODULE_RE:25`、`checkImports:98`、`lean/lakefile.toml` 的 `Numerics` lean_lib；否则任务 import 在 guard 第一步被拒或不被预编译。
5. **交付**：`PATCH.diff` 7 files **+83/−5**；`node --test` **80/80**（基线 78，新增 2 条）。
6. **Mathlib**：**没有**顶层 `Numerics` 命名空间，也没有 `Mathlib/Numerics` 模块（pin `fc4f59e` 的目录树 + 代码搜索）；**不需要**改名。仅 2 个 Mathlib 文件在 doc tag 里出现 “numerics”。
7. **风险 Top1**：RFC 的“两个正则”最小实现不可用（实测 `checkImports`/`checkGap`/`closure` 三层全拒），必须带 §3 的三处。
8. **风险 Top2**：lakefile 没有 `Numerics` lib 时 `lake build +Numerics.Smoke` 很可能 unknown target；本机未跑 lake，未最终证实。
9. **风险 Top3**：体积/预算——单文件 2 MiB 上限、base step 每轮重编 Numerics 依赖、无总量上限；真实证书 20–150 MB 时可能爆 30 min/16 GiB。
10. **边界**：只动 import 白名单与 Lake target；净室、时限、内存、2 MiB、`MAX_OUTSIDE=16`、`checkPlain` 禁令全部未改。
11. **安全**：`Numerics.*` 不存在时 `closure` 的 `read` 会 fail-closed（not a plain file of the base tree）。
12. **命名**：`Goldbach.Numerics` 更保守、可避免未来生态撞名，但当前 Mathlib 无冲突，非必需。
13. **证据**：`SOURCES.tsv`、`EVIDENCE.md`、`evidence/mathlib_check.txt`、`PATCH.diff`、`APPLY.md`。

## 可发 #7470 的评论草稿

> 我们按 #7469 的提案做了一份可直接 `git apply` 的草案，并跑了端到端演练。方向可行，但**只改
> `base_ok` + `PROJECT_RE`/`BASE_ROOT_RE` 还不够**，实测有三处会让链路断掉：
>
> 1. 任务文件 `import Numerics.Smoke` 在 guard 的 `imports` 步会被 `checkImports` 拒绝——它用的
>    白名单是 `GRH_MODULE_RE`，不是 `PROJECT_RE`；若把 `Numerics.*` 写进 `gap.imports`，又会被
>    `checkGap`/`closure` 的 `MODULE_RE` 判 malformed。所以 `checkImports` 与 `MODULE_RE` 各需要
>    一行 `Numerics` 分支（都只加 `Numerics`，不动别的名字）。
> 2. `lean/lakefile.toml` 需要 `[[lean_lib]] name = "Numerics"`，否则 base step 的
>    `lake build +Numerics.Smoke` 找不到 target（`Conjectures`/`GRH` 都是显式 lean_lib）。
>    这一点我们没能在本机实跑 `lake`，建议 CI 首跑确认。
> 3. Mathlib 在 pin `fc4f59e` 下**没有**顶层 `Numerics` 命名空间，也没有 `Mathlib/Numerics`
>    模块，`Numerics.` 不会撞名；担心未来生态撞名的话 `Goldbach.Numerics` 更稳，但当前不必。
>
> 对 (b) 的回答：白名单 + 一个 `Numerics.Smoke` 验证链是可行的，代价是 4 处 guard + 1 处
> lakefile；`PATCH.diff` 里带了这些和 2 条 `node:test`（80/80 通过）。对 (c)：空真/占位证书建议
> 用 `trusted_bundle` 明确标注、保持 `axiom`-free，并且不要把 `Prop := True` 占位当成已验收结论；
> 本草案的 `PsiBethe`/`ApPsiBmor` 就是只有 `namespace` + 占位 `Prop` + “不要用 axiom”的注释。
>
> 草案与证据（公开仓库）：
> https://github.com/goldbach-proofs-resources/buthe-table1-audit/tree/main/reports/numerics_patch

## 风险与不确定点

### R1（高）— RFC 的两正则版本不工作，必须带 `MODULE_RE` + `checkImports`

原始 guard 的三层拒绝已写进 `EVIDENCE.md` §2。危险在于：如果只 merge 171/172 两行，任务作者
会看到“CLI 本地通过、CI 被拒”的割裂现象。**本补丁把修复一起带上；review 时请勿删这两行。**

### R2（高）— `lakefile.toml` 的 `Numerics` target（未实跑验证）

`.github/workflows/authoritative.yml:267-287` 用 `lake build … +<module>` 编译 base-imports。
Lake 的模块 target 来自 `lean_lib`；仓库先例是 `Conjectures`/`GRH` 都显式声明。没有这一条，
`+Numerics.Smoke` 很可能 unknown target。**不确定点**：本机单核被 20 小时复现占满，禁止跑
`lean`/`lake`，所以这条只有语义与先例支撑；建议 CI 首跑或维护者本地 `lake build +Numerics.Smoke`
确认。即使不需要，这一条也只是显式声明一个已有目录，不会影响默认 targets。

### R3（高）— 体积/编译预算

- guard 的 `readModule`（`outside-guard.mjs:279-283`）对**每个** base 模块强制 `size <= MAX_BYTES`
  （2 MiB，`:26`）；RFC 里 20–150 MB 的证书必须切成很多 <2 MiB 的文件。
- base step 会在**每次**运行编译 `base-imports.txt` 里的全部模块；`MAX_OUTSIDE` 只约束 outside
  模块，对 base/Numerics 没有总量上限；`lake exe cache get` 只带 Mathlib 的缓存。
- 30 分钟 / 16 GiB 的净室预算下，大量 Numerics 模块可能把 base step 或 build 拖爆。建议在 RFC
  里补：单任务 Numerics 依赖总量上限、分片命名规范、预编译 olean/artifact cache，或至少先测
  `Numerics.Smoke` 链路的实际耗时。

### R4（中）— 命名空间

已查：Mathlib pin 无顶层 `Numerics`，无 `Mathlib/Numerics`；仓库内
`TernaryGoldbach.Helfgott.Numerics` 用的是 `namespace TernaryGoldbach.Helfgott`，也不冲突。
`Numerics` 仍是通用名（GitHub 上 TorchLean 等 22 个 Lean 文件用根 `Numerics`），但那些包不在本
仓库依赖里，且 guard 只允许 Mathlib/白名单，所以**现在没有实际冲突**。若维护者想更保守，
`Goldbach.Numerics` 需要同步改：CLI 前缀、4 处 guard 正则、lakefile 的 lib 名/globs、任务
import 与 Smoke 的 namespace——本补丁没有做这个改名。

### R5（中）— `trusted_bundle` 目前是纯标注

`checkGap`（`outside-guard.mjs:65-77`）只读 `id/file/module/statement/imports`，未知字段忽略；
`matching_task`（`tools/goldbach.py:1061-1075`）也只比 `statement`/`imports`。如果以后要让
`trusted_bundle` 有约束力（例如只有标了才允许 import Numerics），需要另写校验。另：
`matching_task` 的自动 cut 分支（`:1069-1070`）只接受 `ResearchSupport`/`Conjectures` 开头的
generated imports，若 cut 任务也要 Numerics，还需第三处改动（本补丁未碰）。

### R6（中）— `Numerics.*` 是前缀通配

`checkImports` 放行任何 `Numerics.X` 字符串，不检查文件是否存在；authoritative 的 `closure`
会在 `read` 返回 null 时 fail-closed，所以不会静默放行不存在模块。advisory 只做 `imports` 不做
`closure`，坏 import 会更晚在 build 时失败——仍安全，但错误信息不如 closure 清晰。

### R7（低）— 覆盖范围/漂移

- 本补丁基于 `78e1621`；文件行号会随 main 前进而漂移（但四个文件的 sha256 在三个 commit 上未变）。
- `tools/goldbach.py:489` 的注释仍说 “These grh_show_term namespaces…”，加 Numerics 后略旧，
  是 cosmetic；为了最小 diff 没有改。
- `Numerics.Smoke` 用 `example` 而不是 `theorem`：它不是 proof file，不走 `checkPlain`；不要把它
  复制到 `lean/Conjectures/` 下（会被当任务文件）。
- 本报告没有在真实 Lake/Lean 下验证 `Smoke.lean`；语法是 Lean 4 基础（`def`/`example`/`rfl`），
  `PsiBethe`/`ApPsiBmor` 只 import Mathlib 并用 `ℝ`，风险低但仍属未编译验证。
