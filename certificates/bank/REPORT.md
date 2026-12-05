# bank 复现报告：49 个周期掩码 + 一条记录的独立重算

子代理 w29-bank · 2026-12-05 · 只读 `$WS/goldbach-work` 未动，未 `lake build`、未 clone、未 claim/submit/push。
源：`handoff/bank/src/` → 符号链接到 `handoff/walk/_src/`（上一轮从 main 用 `gh api` 拉取的 1:1 副本）。
产物全部在 `handoff/bank/`。

## 0 结论

| 问题 | 结论 |
|---|---|
| 49 个掩码拆清了？ | **是**，逐个素数、逐个种子、逐位移都落到行号：`SIEVE.md`（48 行）+ `SIEVE_GROUPS.tsv`（49 行全表）。 |
| 能否独立造出 bank 数据？ | **walk 那一半能**：约 460 行 Python + 110 行 C，不依赖任何 Lean 计算即复现 249 条记录的证书端点；**bank/corr4 那一半不能**（不是数学障碍，是 345 条 `natK` 切片计划 + 页 lane 编码）。 |
| 一条记录成本 | **2.85 s 单核 C**（201,326,592 个数 / 1.78e7 个 rough 原子 / 71 M 数每秒）+ **237.56 B**。8 核 0.29 s。 |
| 2700 s 内能 `decide` 一条记录？ | **能，富余 ~950×**：一条记录 64 个 slot，模块实测吞吐 ≥7.4e7 数/s ⇒ ≤2.72 s/record；我们的生成器 2.85 s/record，同一量级。 |
| 精确卡点 | ①`correction A` 需要的 bank（1.570e8 个原子、3 重卷积）与 345 条 `natK (bankPart …)` 切片计划；②页 lane 的 `8·corr4` 编码（`LowValid/UpValid`，96-bit 页 + 16-bit digit）；③每 slot 的 4-bit 宽度码选择规则（生成器优化，非受证数据）。 |

## 1 `W11bPairs.sieve` = 100 个素数的 562-rough 轮筛（详见 `SIEVE.md`）

```
sieve a = mask XOR (mask AND raw (a/6)),  mask = 2^2^20 - 1        (W:4403-4406)
raw b   = OR_{i<49} ( pat6Fast (2^20+2P_i) g_i  >>>  2*(b mod P_i) )   (W:4444,4448,4452)
```
* `g_i = (P_i, [(p,j1,j5)…])`：49 组 = 3 组三元组 + 45 组二元组 + 1 组单元（251），`P_i=∏p`；
  组内素数合起来正好是全部 100 个 5..562 的素数（= `smallPrimes`，W:4039；`small_spec` W:4041）。
* `pat6Fast` 生成的掩码**严格周期 2p**、只有两个热位 `{j1,j5}`（`pat6Fast_eq_pat6XK` F:3228）。
* 种子 `(j1,j5)` 是 `p | val6 0 j` 的两个解（`SeedOk` F:2189、`seed_dvd_iff` F:2192），
  `val6 A j = A+3j+1+j%2`（F:2092）。于是
  **`p | val6 a j ⟺ (j+2·(a/6 mod p)) mod 2p ∈ {j1,j5}`**，这正是 `sieve_spec`（W:4574）。
* 物理规模：49 张掩码共 `55,933,386 bit = 6.83 MB`，但每条记录的**有效状态只有 49 个余数 = 8484 bit**。
* 注意 bank 用的是**另一套**筛（`W22Odd.groups` W:6471 + `mark` W:6477，奇整数、周期 p、含素数 3）。

## 2 独立实现与逐项对齐（`CHECK.tsv`，18/18 MATCH）

实现：`py/wheel.py`（按 Lean 的 49 组字面量重建掩码，含 `pat6Fast` 的 repK 递归与周期读法两条路径）、
`c/rough.c`（真正的分段 Eratosthenes，素数靠试除得到，不用任何 Lean 字面量）、`py/records.py`（跑全 249 条记录）。

| 对齐项 | 结果 |
|---|---|
| `smallPrimes` 100 项 | 逐项相等（我算的 [5,562] 素数 = 模块字面量） |
| 49 组周期 = ∏组内素数 | 49/49；`ΣP_i=2,276,581`、`max P=174,743` |
| 种子 `SeedOk` | 49/49 组、200 条整除关系全过 |
| `pat6Fast` 递归 vs 周期读法 | 49/49 组在 `2^20+2P_i` bit 上全等 |
| **`sieve a` 全 2^20 bit** | 与 C 分段筛**位级全等**（a=0, 6·123456789, 22020096, A0, A0+201326592, A0+2·201326592；popcount 268854/278162/280554/278246/278145/278275） |
| r0 的 64 个 slot 计数 | 掩码路径 = C 路径，64/64 相等（合计 17,804,721） |
| `pCap4/tCap4/qCap4`、`B`、`K0/K1` | ⌊B/563ᵏ⌋、A0+158946·3145728、⌊2^24 ln A0⌋-2 / ⌊2^24 ln B⌋+2 全部复算吻合 |
| 首个原子 tag | ⌊2^24 ln A0⌋ = 451,942,594 = `K0+2` |
| 单 slot tag 跨度 | 最大 **106**（与 Psi14:31「106 keys at A0」一致），全 15,936 个 slot ≤ `SPAN`=1023 |
| 端点链 | 249/249：`a_{k+1}=a_k+201326592`、`u_k=l_{k+1}`、`v_k=h_{k+1}` |
| **`accum` 增量（模块的 4 个大整数）** | r0：我们 6S·Σ=**12,070,157,912,173,741.95** 落在证书区间 `[12,069,365,455,678,691, 12,070,950,368,326,295]` 内，相对位置 0.5000001（半宽 7.92e11，偏离中点 2e-7 半宽） |
| **全 249 条同项** | **249/249 落在证书区间内**，最坏偏离中点 = 2.23e-7 半宽 |
| 原子总数/密度 | 5.013e10 个数里 4,433,351,216 个 rough 原子 = 0.088437/数，Mertens ∏(1-1/p)=0.088429（比值 1.00009，5e11 处正常漂移） |

即：**模块里唯一"数据"（每记录 4 个大整数）被我们从第一性原理重算出来，249 条全中，误差 1e-8 量级。**

## 3 成本（实测，非估算）

| 项 | 实测 |
|---|---|
| C 分段筛一条记录（201,326,592 数，64 slot） | **2.85 s** / 单核 / 25 MB RSS / 71 M 数每秒 |
| 8 进程跑完 Psi14 全 249 条（5.01e10 数） | **71.5 s**（= 0.287 s/record） |
| 一条记录的字节 | **237.56 B**（249 条 59,152 B；文件 1,046,906 B = 987,754 B 固定开销 + 记录段） |
| bank 扫描 `[1, pCap4]`（1.774e9 数） | **17.3 s** / 219 MB / **157,015,825 个原子**（0.0884·pCap4 ✓） |
| bank 的 3 重卷积（2^24 tag 槽） | **未测**（估计 1 次 2^25 NTT ≈ 2–4 s，两卷 ≈ 10–25 s）；`natK` 切片/页 lane 编码未实现 |
| 整条 0.94 链（2,483.5 条记录 / 158,946 slot） | 2,483.5 × 2.85 s ≈ **7,080 s ≈ 2.0 core-h**（8 核 15 min）+ bank ≈ 1 min/模块 |

**能否在 2700 s 内 `decide`**：能。一条记录 = 64 个 slot 的 `recordCheck3`；平台已接受模块反推的吞吐
≥7.4e7 数/s ⇒ 一条记录 ≤2.72 s 内核时间；2700 s 可装 **≈950 条记录**，与 Psi13 的 994 条同量级。
字节上限 2 MiB / 237.56 B = 8,824 条 ⇒ **约束是内核时间，不是字节**。

## 4 精确卡点（下一步要做的事）

1. **`correction A`（bank/corr4）**：`accum` 里唯一的模块级常数。需要
   (a) `[1,pCap4]` 上的 tag 直方图（我们 17 s 能出，1.570e8 原子）；(b) `pairMoment/tripleMoment`
   的 3 重卷积与 `LOW8/UP8`；(c) 把结果切成 **345 条 `natK (bankPart …)`**（`bp4_0`..`bp4_5` W:1162-1167 的
   `a n cin c h dl dh ok` 参数 = 切片边界与组状态），再用 `partC`/`foldLit`/`pageLitL`/`prepC`
   编成 96-bit 页 lane（`PB=1572864`、`GK=261632`、16-bit digit，Task7009:517-518,547）。
   这一段没有生成器（`chain/gen/*.py` 不在公开仓库），要按 `bankPart` 的语义重写约 1–2 千行。
2. **页 lane 编码**：`LowValid/UpValid`（`v + lowNeg tg k ≤ lowPos tg k`，k=n>>>22）要求每个 lane
   的整数表示落在区间内；页句柄参数（`lo s k`/`up s k`）在记录里**不存**，是 `prep` 现场算的。
3. **宽度码**：`pickW code i = 5+nibble`（Psi14:2536）只影响 `recordCheck3` 是否通过，**不是受证数据**；
   生成器选 b(16)/c(17) 依赖 `roomCheckUp/Lo` 与修正页的匹配，我们没复现。任一条能过检查的码都合法。

## 5 最大不确定点

* 内核真实 `s/record`：只知道模块级 ≥7.4e7 数/s 的下界（994 条/2700 s 的假设）。若 Psi13 实际只用了
  一半预算，一条记录的 `decide` 还有 2× 余量，结论不变。
* 第 4 节的 3 重卷积在 **Lean 内核**里的代价（不是 C 的代价）：`pairMoment` 是 2^24 tag 槽上的大整数
  卷积，若内核按朴素 O(n²) 做就是灾难——但从 Psi13/Psi14 已接受看它显然是按页/切片做的（`natK` 分片就是这个目的），
  这条只能靠文件体积（345 片 ≈ 290 KB）间接确认，没有实测。

## 6 产物

```
SIEVE.md                       49 个掩码的逐行拆解（48 行）
SIEVE_GROUPS.tsv               49 组全表：行号/P/素数/种子/L
CHECK.tsv                      18 项对齐（ours | module | verdict | evidence）
py/wheel.py                    独立重建 sieve（+ pat6Fast 递归双路径 + 结构校验）
py/records.py                  249 条记录 x 64 slot 的独立重算与区间比对
py/check.py                    生成 CHECK.tsv
c/rough.c                      分段 Eratosthenes（slots/bits/trial 三个子命令）
out/rec.tsv                    249 行：count, sigma, 6S·sigma, [u-h, v-l], inside, relpos
out/slots_r0.tsv               r0 的 64 个 slot 计数/Σlog/tag 范围
out/res.json, out/summary.json 每 slot 明细 / 汇总（249/249，worst 2.23e-7）
```
