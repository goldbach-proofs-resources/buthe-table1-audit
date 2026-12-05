# `tg` 的整数实现，以及 `l,h,u,v` 真正的来源（逐条 `文件:行号` + 整数语义 + 位宽）
`P = Task7009fae2c18e45438884b677.lean`（Psi14）／`F = Taska94d632967570e9e5d4aeac8.lean`（框架）／`W = Task205278aa2a17617033c3bd76.lean`（W11b）。
全部是 `ℕ` 上的整数，没有浮点。所有字面量都能从公开源码**重算**（见 §4，无未知初值、无拟合）。

## 1 `tg`：页面局部的二次式，`>>> 48`
| 名字 | 行号 | 整数语义 | 位宽（n≈1e12） |
|---|---|---|---|
| `D` | F:111 | `10^30`，`D·log` 的定点单位 | 100 bit |
| `logIncLo A h` | F:131-134 | `q=2A+h`；`⌊2Dh/q⌋+⌊2Dh³/(3q³)⌋+⌊2Dh⁵/(5q⁵)⌋` ≤ `D·log(1+h/A)`（Taylor 前 3 项，逐项下取整） | 92 bit |
| `logIncHi A h` | F:137-139 | `logIncLo A h + ⌊2Dh⁷/(7q⁵·4A(A+h))⌋ + 4` ≥ 同一个 log | 92 bit |
| `tableEntry v k` | F:3662 | `(v >>> 128k) &&& (2^128−1)`，从打包字面量取第 k 个 128-bit 项 | 128 bit |
| `loTwo,hiTwo` | F:3625-3626 | `⌊/⌈10^30·log2⌋` 的**9 位**包络（相对宽 7e-11） | 100 bit |
| `logLowTable,logHighTable` | F:3658,3660 | 32×128-bit = `logBaseLo/Hi(k) = 5·loTwo + Σ_{j<k} logIncLo(32+j,1)`（`logBaseLo` F:3632-3634） | 32×128 bit |
| `rawBounds n` | F:3697-3700 | `b=log2 n−5, d=2^b, m=n/d, t=n%d` → `(b·loTwo+tableEntry(logLowTable,m−32)+logIncLo(md,t), 同上用 hi)`；`D·log n` 的双侧界，**绝对松 3e12**（`table_width_checked` F:3783-3786） | 105 bit |
| `lo2,hi2` | P:223-224 | 同上但**14 位**：`69314718055994/95·10^16` | 100 bit |
| `logBaseLo2/Hi2` | P:226-231 | 同 `logBaseLo`，建在 `lo2/hi2` 上 | — |
| `tabLo2,tabHi2` | P:233-234 | 32×128-bit，`=logBaseLo2/Hi2(k)`（实测逐项相等） | 32×128 bit |
| `raw2 n` | P:236-243 | 同 `rawBounds` 但用 `lo2/hi2 + tabLo2/tabHi2`；`D·log n` 的紧双侧界，**相对宽 2.63e-14**（= 旧报告里那个"3.4e-14"） | 105 bit |
| `base72 n0` | P:245-246 | `⌊2^72·(raw2 n0).1 / D⌋ + 2^43`；`+2^43 = +1/32 个 tag` 的抬升 | 77 bit |
| `lin72 n0` | P:248 | `⌊2^72/n0⌋`（`log(1+x)` 的一次项） | 32 bit |
| `quad71 n0` | P:250 | `⌈2^71/n0²⌉`（二次项；`n0>2^35.5` 时**恒为 1**，它只贡献 3.4e-5 个 tag） | 1 bit |
| `phase n0 u` | P:252-253 | `base72 n0 + lin72 n0·u − quad71 n0·u²`（`Nat.sub`，但恒不借位） | 77 bit |
| `pageLen n` | P:255-257 | `n≤24576→1`；`n≤69206016→24<<log2((n−1)/24576)`；否则 **98304**（=3·2^15） | — |
| `pageStart n` | P:259 | `1 + pageLen·⌊(n−1)/pageLen⌋` | — |
| **`tg n`** | **P:261** | **`phase (pageStart n) (n−pageStart n) >>> 48`** = `⌊(base72+lin72·u−quad71·u²)/2^48⌋` | **29 bit** |
| `c0 n0` | P:264 | `base72 n0 &&& (2^48−1)`＝页起点的 48-bit 相位（不在证书里，`prep` 现场取低位） | 48 bit |

**`tg` 到底是什么**：`P:263` 等价式由 `p6a_tg`（P:3366-3368）证过。它不是 `round`、也不是 `⌊2^24 ln n⌋`，而是
`tg n = ⌊2^24·log n + 1/32 − ε(n)⌋`，其中 `0 ≤ ε ≤ 4.4e-5`（tag 单位）是 `raw2` 下界的缺口；实测 `phase/2^72 − log n ∈ [1.860e-9,1.862e-9]`，`2^-29=1.86265e-9`。
所以 **`tg n − ⌊2^24 ln n⌋ ∈ {0,+1}`**：实测 `+1` 占 **2.84%**（[1e12,1e12+2^18] 连续 262142 个 n）／**3.20%**（[1e12,1.1e12] 随机 20000 个），理论 `1/32=3.125%`（`+1` ⟺ `frac(2^24 ln n) ≥ 31/32`）。
`P:51 TagBound` 只要求 `tg−1/32 ≤ S'log n < tg+1`，`tg` 满足它且余量最小处 1.5e-4 / 0.0313。
**相位从哪来**：页内不给每个 n 重算 `raw2`（`Nat.log2` 在核内 0.7 ms/63 bit，太贵），一页只算一次 `base72/lin72/quad71`，页内用 `base72 + lin72·u − quad71·u²` 的**二次展开**（`log(1+x) ≥ x − x²/2`）推进，`>>>48` 出 tag。一页 98304 数只跨 **1** 个 tag（实测 `phase(n0,98303)−phase(n0,0) >>> 48 = 1`），页内 `d(tg)/dn ≈ 1.68e-5`。
**表格精度**：两套网格，别混。`rawBounds`（F:3697，9 位 `loTwo/hiTwo`）绝对松 **3e12** ⇒ 相对 **7.06e-10 = 0.33 个 tag**；`raw2`（P:236，14 位 `lo2/hi2`）相对 **2.63e-14 = 1.2e-5 个 tag**。`tg` 用后者，`baseL/baseU` 用前者。

## 2 ⚠ 记录的 `l,h,u,v` **不经过 `tg`**
`make3 (prepC pageLitL) encD true code 64 a l h u v`（P:3213）→ `recordCheck3` = `slots3`（P:3162-3167）→ `slot3`（P:3147-3160）→ `slotEnd2`（P:3034-3035）：
`slotEnd2 true a l h x y r = addBounds2 a l h (mass (fastBits a)) x y`——**`Bool.rec r F true = F`，cell 循环的结果 `r` 被丢掉**。
于是每条记录终点只有一条式子（`addBounds` W:18543 ＝ `addBounds2` P:3021，`rfl`）：
```
u = l + ⌊6·(cnt·4·baseL a + mom·slopeL(a+3145728,96)) / 2^24⌋
v = h + ⌈6·(cnt·4·baseU a + (mom+cnt)·slopeU(a,96)) / 2^24⌉
```
| 量 | 行号 | 语义 |
|---|---|---|
| `cnt, mom` | `mass` W:19146 | `(Σ_j c_j, Σ_j j·c_j)`，32768 个 bin（W:5011 `stats` / 5071 `totals` / 5107 `joinMass`） |
| `c_j` | `bins` W:18472 | `#(a+96j, a+96(j+1)]` 里的 562-rough 数（`Rough` F:3425，`roughRange` F:3486） |
| `fastBits/count` | W:19249 / W:19189 | `sieve a`（`sieve_spec` W:4574）的 2^20 bit → 32-bit 字段计数（`swarK 1048576 5`） |
| `baseL,baseU` | F:8250-8251 | `⌊2^44·(rawBounds a).1/D⌋`、`⌈2^44·(rawBounds a).2/D⌉`——**E 表**，不是 `raw2` |
| `slopeL,slopeU` | W:18157-18158 | `⌊s·2^46/a⌋`、`⌈s·2^46/a⌉` |
| `pickW` | P:2536 | `5 + code 的第 i 个 4-bit nibble`——**只影响 guard，不影响 `(u,v)`** |

⇒ `tg / base72 / lin72 / quad71 / raw2 / phase / tabLo2`，以及 `pfull / pageOf / slot3` 的页句柄，
**都不在 `(l,h,u,v)` 的依赖里**。
顺带：`slot` 的页 key `k1 = (4·baseL a) >>> 22`（P:2528）也是 **E 表**给的、不是 `tg`；实测 `k1 − ⌊2^24 ln a⌋ ∈ {−1,0}`（2000 样本均值 −0.168），
所以 `handoff/page/` 拿 `⌊2^24 ln n⌋` 当 key 也偏 0/1。`(u,v)` 只需要：562-rough 轮筛 + E 对数表。`emit/REPORT.md` §6 的归因错了
（它把 `page/REPORT.md:4` 的"页区间与模块 A0 区间相对差 3.4e-14"当成了 `tg` 的误差；3.4e-14 是 `raw2` 的**区间宽度**，与 `tg` 的整数值无关）。

## 3 页那一半（`pfull / pageOf / slot3`）——只服务 guard，不产生数据
| 名字 | 行号 | 语义 |
|---|---|---|
| `certOK / pfull` | P:419 / 422 | 16-bit digit 相乘不进位（三个掩码 + 数字和校验），失败返 0 |
| `pageOf` | P:644-649 | 页值 = 6 个 8192×96-bit lane 向量经 `lowPos/lowNeg/upPos/upNeg` 拼成 2×786432 bit（`lanesN/W` P:530-533，`cutL` P:536，`pageOut` P:547-549） |
| `loD / upD` | P:3114 / 3117 | 从页句柄里 `>>> (96k − cLo/cUp)` 取 96-bit lane（`cLo/cUp` P:3108-3111） |
| `cells / cells3` | P:2496-2515 / 3139-3145 | 每 cell `l += 6c·(x>>>24)`、`h += 6c·(1+(y'>>>24))`，外加 `roomCheckUp/Lo` 两个 guard——**只有 guard 用页** |
| `slot3` | P:3147-3160 | 4 个几何 guard（`K0≤k1`、`k2≤K1`、`k2≤k1+SPAN`、`y≤x+4194304`）+ 64 cell 循环 |

## 4 字面量全部可重算（无未知初值）
实测（`src/tables.py`）：`logLowTable[k] == 5·loTwo + Σ_{j<k} logIncLo(32+j,1)` 32/32 相等；`logHighTable` 同；`tabLo2/tabHi2` 用 `lo2/hi2` 同法 32/32 相等。
即 4 张 128-bit 表都是 `loTwo/hiTwo/lo2/hi2` + `logIncLo/Hi` 的**确定性结果**，不是外来数据。

## 5 逐位复现（见 `REPORT.md` / `CHECK.tsv`）
只实现 §2 的式子即可：`walk.c`（562-rough 轮筛 → 每 slot 的 `cnt,mom`）+ `rec.py`（纯 Python 大整数）。
r0 起 249 条记录，`(u,v)` 与模块**逐字节相同**；`tg` 只在 §1 的意义上需要，且在 `(u,v)` 上是空的。
