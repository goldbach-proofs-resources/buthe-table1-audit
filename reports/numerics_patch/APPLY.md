# APPLY — trusted `Numerics` import whitelist（可直接应用的补丁草案）

状态：**ready to apply / review**。基线是 `CGandGameEngineLearner/goldbach-proofs` `main @
78e162150140b793c24b4663c0d052fd7b7bc7bd`；被打补丁的四个文件在 `fba525d`、`8ea48bc`、`78e1621`
三个 main commit 上 sha256 完全一致，所以补丁对三者都可用。未向 `goldbach-proofs` push，未开 PR。

补丁：`PATCH.diff`，**7 files，+83 / −5**（4 个修改 + 3 个新增 Lean 空壳）。
测试：`node --test .github/scripts/outside-guard.test.mjs` → **80 / 80 pass**（基线 78，新增 2）。

**本补丁只影响 import 白名单（以及给白名单在 Lake 里一个构建 target）；不放宽净室、时限、内存、
单文件 2 MiB 体积限制、`MAX_OUTSIDE=16`，也不放宽 `checkPlain` 的任何禁令（`axiom`/`sorry`/
`native_decide`/`set_option` 等一律照旧）。**

---

## 1. 源码 provenance

见 `SOURCES.tsv`（路径、字节数、sha256、commit、备注）与 `EVIDENCE.md`。要点：

| 文件 | bytes | sha256 | commit |
|---|---:|---|---|
| `tools/goldbach.py` | 96351 | `a67b4057…53e64` | `78e1621…`（`fba525d` 同） |
| `.github/scripts/outside-guard.mjs` | 22154 | `0ad8a8ed…f599` | `78e1621…`（`fba525d` 同） |
| `.github/scripts/outside-guard.test.mjs` | 18372 | `4b1f8667…835f` | `78e1621…`（`fba525d` 同） |
| `lean/lakefile.toml` | 1531 | `9210c88c…8819` | `78e1621…`（`8ea48bc` 同） |

Mathlib pin 是 `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`（`lean/lake-manifest.json`）。

---

## 2. 三处 RFC 改动点（原文 + 行号）

### 2.1 CLI `base_ok` — `tools/goldbach.py:490`

```python
489:        # These grh_show_term namespaces are part of the pinned package, like Mathlib.
490:        base_ok = mod in {"Mathlib", "Main", "Statements"} or mod.startswith(("Mathlib.", "Lib.", "New."))
```

改动（1 行）：

```diff
-        base_ok = mod in {"Mathlib", "Main", "Statements"} or mod.startswith(("Mathlib.", "Lib.", "New."))
+        base_ok = mod in {"Mathlib", "Main", "Statements"} or mod.startswith(("Mathlib.", "Lib.", "New.", "Numerics."))
```

`base_ok` 只出现在 `local_check_proof`（`:461`）的 `:490`/`:499`，唯一调用点是 `:1355`；没有别的
判据复用它（`grep -n base_ok tools/goldbach.py` 只有这两行）。**但 CLI 和 CI guard 是两套检查，
只改这一行不会让 guard 放行**，见 §3。

### 2.2 `PROJECT_RE` — `.github/scripts/outside-guard.mjs:171`

```js
171:const PROJECT_RE = /^(?:(?:ResearchSupport|Conjectures|CheckerSuite)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
```

### 2.3 `BASE_ROOT_RE` — `.github/scripts/outside-guard.mjs:172`

```js
172:const BASE_ROOT_RE = /^(?:(?:ResearchSupport|Conjectures)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
```

两行各加一个分支（与 `Lib`/`New` 同形，要求至少一个点，裸 `Numerics` 不接受）：

```diff
-const PROJECT_RE = /^(?:(?:ResearchSupport|Conjectures|CheckerSuite)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
+const PROJECT_RE = /^(?:(?:ResearchSupport|Conjectures|CheckerSuite)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New|Numerics)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
-const BASE_ROOT_RE = /^(?:(?:ResearchSupport|Conjectures)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
+const BASE_ROOT_RE = /^(?:(?:ResearchSupport|Conjectures)(\.[A-Za-z][A-Za-z0-9_]*)*|(?:Lib|New|Numerics)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
```

语义：`BASE_ROOT_RE` 决定一个 module 能否作为 base root 被列出/到达并在 base step 编译；
`PROJECT_RE` 决定 base/outside module 的 import 边是否保留、以及 judged file 的 leaf imports
是否进入 pinned scope。两条都只加 `Numerics`，没有加别的名字。

---

## 3. RFC 之外、但实测必需的 3 处（仍然只加 `Numerics`）

RFC 说“guard 两个正则各加一个分支”就够了。我们按真实 guard 代码走了一遍
`gap → imports → closure`，发现**不够**：任务文件 `import Numerics.Smoke` 会在第一步被
`checkImports` 拒绝，或者被 `MODULE_RE` 判为 malformed，根本到不了 `PROJECT_RE/BASE_ROOT_RE`。
证据（原始 guard）：

```
checkImports(empty) -> REFUSED: line 2: import Numerics.Smoke is not allowed (only Mathlib, ...)
checkGap(listed)    -> REFUSED: gap L-goldbach-x lists a malformed import
closure             -> REFUSED: the gap lists Numerics.Smoke, which is not under an allowed project root
```

因此 `PATCH.diff` 还改了下面 3 处；它们仍然只加 `Numerics`，没有引入第二个白名单名字。

### 3.1 `MODULE_RE` — `outside-guard.mjs:25`

```js
25:export const MODULE_RE = /^(?:(?:ResearchSupport|Conjectures)(\.[A-Za-z][A-Za-z0-9_]*)+|(?:Lib|New)(\.[A-Za-z][A-Za-z0-9_]*)+|Main|Statements)$/;
```

`MODULE_RE` 用于 `checkGap` 的 `gap.imports`（`:75`）、`imports` 命令写 `build-imports.json`
（`:301`）、`closure` 的 listed 校验（`:320`）。加 `Numerics` 后，任务既可以直接 `import
Numerics.*` 不列出，也可以显式写进 `gap.imports`。

### 3.2 `checkImports` — `outside-guard.mjs:98`

```js
98:    if (!(name === 'Mathlib' || name.startsWith('Mathlib.') || ok.has(name) || GRH_MODULE_RE.test(name) || (ok.has('ResearchSupport.GRH') && name.startsWith('ResearchSupport.GRHSource.')))) refuse(...)
```

这正是 `base_ok` 在 guard 侧对应的白名单；加 `name.startsWith('Numerics.')`，并把错误信息改成
“the GRH and Numerics modules”。没有把它塞进 `GRH_MODULE_RE`——后者还被 `sourcePath`（`:178`）用来
决定模块是否在 `Migrated` 快照下，误加会让 `Numerics.Smoke` 解析到
`lean/Migrated/lsernau/.../Numerics/Smoke.lean`。新增的单测专门钉住这一点（见 §4）。

### 3.3 `lean/lakefile.toml:14-16` 之后加 `Numerics` lean_lib

```toml
14:[[lean_lib]]
15:name = "Conjectures"
16:globs = ["Conjectures.+"]
```

新增：

```toml
[[lean_lib]]
name = "Numerics"
globs = ["Numerics.+"]
```

理由：authoritative 的 base step 是 `lake build … +<base-imports>`（`.github/workflows/authoritative.yml:267-287`）。
Lake 的模块 target 由 `lean_lib` 定义，本仓库的 `Conjectures`、`GRH` 都是显式 `lean_lib`；没有
`Numerics` 这一条，`lake build +Numerics.Smoke` 很可能报 unknown target。**这条是高风险改动但
本机没有跑 `lake`（任务硬约束：20 小时复现占满单核），需 CI 首跑确认**；加了它不会改变默认
targets，也不会影响其他 lib。

---

## 4. 两条单测（沿用现有 `node:test` 写法）

追加在 `.github/scripts/outside-guard.test.mjs` 原第 235 行之后（新文件 239 行起）：

1. `closure: a community proof may import the trusted Numerics bundle` —— 一个
   `Conjectures.Goldbach.X2` proof `import Numerics.PsiBethe`，`PsiBethe` 再 import `Numerics.Smoke`；
   断言 `outside` 只有该 proof，`base` 是 `Numerics.PsiBethe`/`Numerics.Smoke`。覆盖
   `PROJECT_RE`（outside proof 的 import 边、base 模块边）与 `BASE_ROOT_RE`（Numerics 作为 base root）。
2. `closure: Numerics is base, and the imports command carries it into the build list` —— 断言
   `<base>/lean/Numerics/Smoke.lean` 的路径（`GRH_MODULE_RE` 不匹配 Numerics，避免误落到
   `Migrated`），并实际调用 `outside-guard.mjs imports`，断言 `build-imports.json` 包含
   `["Numerics.Smoke"]`。覆盖 `BASE_ROOT_RE`、`MODULE_RE`、`checkImports` 与 `sourcePath`。

`node --test`：baseline 78 pass → patched **80 pass / 0 fail**。

---

## 5. `PATCH.diff` 结构

| 文件 | 改动 |
|---|---|
| `tools/goldbach.py` | `base_ok` 加 `"Numerics."`（1 行） |
| `.github/scripts/outside-guard.mjs` | `MODULE_RE`、`checkImports`、`PROJECT_RE`、`BASE_ROOT_RE` 各加 `Numerics`（4 行 + 错误信息 1 行） |
| `.github/scripts/outside-guard.test.mjs` | 追加 2 条 test（29 行） |
| `lean/lakefile.toml` | 新增 `[[lean_lib]] name="Numerics"` 块（6 行） |
| `lean/Numerics/Smoke.lean` | 新增 13 行（`namespace Numerics` + `def` + `example`） |
| `lean/Numerics/PsiBethe.lean` | 新增 17 行（占位 `Prop`，无 `axiom`） |
| `lean/Numerics/ApPsiBmor.lean` | 新增 13 行（占位 `Prop`，无 `axiom`） |

`PATCH.diff` 带 3 行上下文；`git apply --check` 与 `git apply -R --check` 都已实测通过。

### 任务文件如何 import

`Numerics.Smoke` 是链路验证文件：任务 proof 只要写

```lean
import Numerics.PsiBethe
-- 或
import Numerics.Smoke
```

即可。它像 `Main`/`Lib.*` 一样是 base module，**不需要**写进 `gap.imports`；guard 的 `imports`
步骤会把它带进 `build-imports.json`，`closure` 再把它放进 `base-imports.txt`，base step 在
locked step 之前编译。若任务愿意显式写进 `gap.imports: ["Numerics.PsiBethe"]`，本补丁后
`checkGap`/`closure` 也接受（`MODULE_RE`）。

`trusted_bundle` 是纯标注字段：`checkGap` 只读 `id/file/module/statement/imports`，未知字段被忽略；
CLI 的 `matching_task` 也只比较 `statement`/`imports`。所以本补丁不需要 JSON schema 改动。

---

## 6. 本地验证（不需要 Lean）

```bash
cd /path/to/goldbach-proofs
git apply --check /path/to/PATCH.diff && git apply /path/to/PATCH.diff

node --test .github/scripts/outside-guard.test.mjs
# 期望: tests 80 / pass 80 / fail 0
```

手工复现 guard 三连（fixture 见 `EVIDENCE.md` §3）：

```bash
node .github/scripts/outside-guard.mjs gap     gaps.json GAP_ID lean/Conjectures/Goldbach/X1.lean out
node .github/scripts/outside-guard.mjs imports out/proof.lean out/imports.json out/build-imports.json
node .github/scripts/outside-guard.mjs closure . out/build-imports.json lean/Conjectures/Goldbach/X1.lean out
cat out/base-imports.txt          # 期望包含 Numerics.PsiBethe（若 proof 也 import Smoke，则两者都有）
```

CLI 侧（若本地有 Python，不需要 Lean）：

```bash
python3 - <<'PY'
import importlib.util, pathlib
spec = importlib.util.spec_from_file_location('gb', 'tools/goldbach.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
lean = b'import Mathlib\nimport Numerics.Smoke\n\ntheorem Conjectures.Goldbach.X1 : True := trivial\n'
m.local_check_proof(lean, {'imports': []}, pathlib.Path('.'))
print('OK')
PY
```

本环境**没有**运行 `lean`/`lake`（单核已被 20 小时复现占满）。`lakefile.toml` 的改动因此只有
仓库先例（`Conjectures`/`GRH` 都是显式 lean_lib）+ Lake target 语义支撑，需 CI 首次 build 确认。

---

## 7. 回滚

```bash
git apply -R PATCH.diff
```

或手工：

```bash
git checkout -- tools/goldbach.py .github/scripts/outside-guard.mjs \
                .github/scripts/outside-guard.test.mjs lean/lakefile.toml
rm -rf lean/Numerics
```

必须整体回滚：只回退 guard 而保留任务里的 `import Numerics.*`，任务会在 guard 第一步被拒；
只回退 lakefile 而保留 `lean/Numerics/`，base step 找不到模块 target。回滚后重跑
`node --test .github/scripts/outside-guard.test.mjs`。

---

## 8. 合并注意

- 7 个文件放同一个 commit：白名单、`Numerics` lean_lib、`lean/Numerics/` 源码必须同时落地，
  否则中间状态会 guard 放行但 base build 失败（或反过来）。
- 本补丁不放宽 `MAX_BYTES`/`MAX_PROOF_BYTES`（单文件 2 MiB），也不改 `MAX_OUTSIDE=16`；
  但 base 模块总量没有上限，真实证书的体积/编译时间风险见 `REPORT.md` R3。
- 风险与不确定点的完整列表见 `REPORT.md`。
