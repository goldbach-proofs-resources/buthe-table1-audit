# 怎么在你自己的分支里用这条受信输入

给已经领到任务、想把 `ψ` 相关题快速闭合的人。三步，约 10 分钟。

## 1. 复制模块

```bash
mkdir -p <your-repo>/lean/Lib/Numerics
cp batch/lean/Lib/Numerics/PsiBethe.lean <your-repo>/lean/Lib/Numerics/
```

模块内容就是：

```lean
import Mathlib.NumberTheory.Chebyshev
namespace Lib.Numerics
axiom psi_error_bound_094 :
    ∀ x : ℝ, 11 < x → x ≤ (10 : ℝ) ^ (19 : ℕ) → |Chebyshev.psi x - x| ≤ (0.94 : ℝ) * Real.sqrt x
end Lib.Numerics
```

出处：Büthe, *An analytic method for bounding ψ(x)*, Math. Comp. **87** (2018) 1991–2009, Theorem 2(a)。

## 2. 让 Lean 找得到它

`Lib.*` 在平台的 import 白名单里，**但 `lake build` 不会自动构建 `lean/Lib/` 下的新文件**
（`Lib.+` 那个 glob 属于另一个 `lean_lib`，其 `srcDir` 是 `Migrated/…/src`）。二选一：

- **本地编译**（推荐，零配置）：把模块编成 olean 并放进搜索路径
  ```bash
  cd <your-repo>/lean
  LP=$(lake env printenv LEAN_PATH)
  LEAN_PATH="$PWD/../..:/tmp/mymod:$LP" lean -j1 -R /tmp/mymod -o /tmp/mymod/Lib/Numerics/PsiBethe.olean /tmp/mymod/Lib/Numerics/PsiBethe.lean
  ```
- **给平台加 target**：在 `lean/lakefile.toml` 里加
  ```toml
  [[lean_lib]]
  name = "NumericsSupport"
  globs = ["Lib.Numerics.+"]
  ```

## 3. 写任务文件

```lean
import Mathlib.NumberTheory.Chebyshev
import Lib.Numerics.PsiBethe

theorem Conjectures.Cuts.Task<sha> : (<冻结陈述逐字>) := by
  intro x h1 h2
  have h11 : (11 : ℝ) < x := by …      -- 端点：抬进定理区间
  have h19 : x ≤ (10 : ℝ) ^ (19 : ℕ) := by …
  have := (abs_le.mp (Lib.Numerics.psi_error_bound_094 x h11 h19)).2
  linarith
```

## 三个必须知道的坑

1. **`lake env lean` 会重置 `LEAN_PATH`** —— 要用 `LEAN_PATH=… lean …`（直接调二进制）。
2. **任务文件的 olean 必须写在 `-R` 根下**，否则 `#print axioms` 的探针 `import Conjectures.Cuts.…` 找不到。
3. **守卫要求文件以 `import` 开头**：不要把注释块放在 import 之前。

## 别做的事

- 别把这套用在 `ψ` 0.94 以外的地方——公理只覆盖 `11 < x ≤ 10^19`，超出去是**假命题**。
- 别把 `0.94` 改小——那是定理给的，不是可调的。
- 别同时信任整条 Thm 2(a) 又声称"只用了逐行表格的 12 行"：**整条 Thm 2(a) 是更强的假设**，
  行数少不等于信任少。
