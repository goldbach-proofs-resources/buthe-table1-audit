# corr4 —— 语义、每项对应的求和、在证书里的位置（逐条给 `文件:行号`）

`P = Task7009fae2c18e45438884b677.lean`（Psi14，[A0,B]），`W = Task205278aa2a17617033c3bd76.lean`（W11b，[A,1e11]），
`F = Taska94d632967570e9e5d4aeac8.lean`（框架）。`S = 2^22`（W:302），`S' = 2^24 = 4S`（P:26）。

## 1 对象与定义

| 名字 | 定义 | 行号 |
|---|---|---|
| 原子 | `atoms b = roughRange 562 1 b = {a: 1<a≤b, 无 ≤562 素因子}` | W:2823，成员刻画 W:2824 |
| 标签 | `tg n`：`tg n − 1/32 ≤ S'·ln n < tg n + 1`（`TagBound`）；实现 `tg n = phase(pageStart,n−·) >>> 48` | P:48-52，P:263 |
| 对/三/四矩 | `pairMoment b n = Σ_{a,c∈atoms b, ac≤n} ln(ac)`；三、四元组同型 | W:2940，W:2942，P:37-39 |
| count/weight | `count s t k = #{x∈s: t x≤k}`，`weight s t k = Σ t x` | W:3390-3391 |
| 容量 | `pCap4=⌊B/563⌋`，`tCap4=⌊B/563²⌋`，`qCap4=⌊B/563³⌋`（=1776203961/3154891/5603） | P:22-24 |
## 2 corr4 的定义、修正的是什么

```
corr4 n = 3S·pairMoment pCap4 n − 2S·tripleMoment tCap4 n + (3/2)S·quadMoment qCap4 n      (P:42-43)
6S·ψ n  = accum n − corr4 n + 6S·missedPowers 562 A n                                       (P:2239 scaled_psi4)
accum n = 6S·(ψ A + Σ_{A<j≤n, rough} ln j) + correction A                                  (W:17906)
```
**修正的不是素数幂、也不是对数线性化误差，而是"rough 合数"（≥2 个大素因子）的容斥。**
`mang = clip 562 vonMangoldt`（W:2747）只留 rough 的 Λ；`atom = clip 562 ζ − 1`（W:2745）是 rough 指示；
`atomLog : mang*(1+atom) = mass`（W:2748，`mass = clip 562 log`，W:2746）。把 `mang = mass/(1+atom)` 展成 Neumann 级数、按"≥4 个 rough 因子的乘积 > 563^5"截断：

```
finite_identity4 : mang = mass − mass*atom + mass*atom² − mass*atom³ ,   n < 56564242339043 = 563^5   (P:2062)
```
逐项求和，用 `trim_pair/triple/quad`（W:2886、W:2897、P:2074）与 `pair_prefix : 2Σ(mass*atom)=pairMoment`（W:2944）、
`triple_prefix : 3Σ=tripleMoment`（W:2965）、四元组的同型（`quad_eval` P:2098）得

```
Σ_{j≤n} mang(j) = Σ_{rough j≤n} ln j − (1/2)·P2 + (1/3)·P3 − (1/4)·P4 ,   再 + missedPowers 才等于 ψ
```
乘 6S、移项即 P:42 的系数：`3S=6S·½`、`2S=6S·⅓`、`1.5S=6S·¼`。逐项对应：

| 项 | 修正的求和 |
|---|---|
| `−(1/2)P2` | 两个大素数之积 `p·q`：`ln n` 在 rough 对数和里计一次、有序对计两次 ⇒ 净 −1 |
| `+(1/3)P3` | 三个大素因子 `p·q·r` 的 rough 合数 |
| `−(1/4)P4` | 四个大素因子；`n ≥ 563^4 = 1.0053e11` 才非零 ⇒ W11b（≤1e11）无此项，Psi14 必须有 |
| `+6S·missedPowers` | 小素数幂 `p^k (p≤562, k≥2)`（不是 rough，被对数和漏掉）；**不属于 corr4**（P:2355 起） |
`corr4_anchor : corr4 A = correction A`（P:2224）：`A=10001334288 < 563^4` ⇒ `quadMoment = 0`，且 `n=A` 处容量都不 binding
（`A/563 < pCap`、`A/563² < tCap`）。`correction n = 3S·P2(pCap) − 2S·P3(tCap)`（W:5622）是三项老版本。

## 3 8·corr4 的整数编码（页 lane）

`8corr4 = 6(S'P2) − 4(S'P3) + 3(S'P4)`（P:80）。用"`t − j/32 ≤ S'ln(积) < t + j`"把"积 ≤ n"翻成"tag 和 ≤ key"（`kx≤S'ln n<ky+1`，`ky≤kx+1`，P:1959）：

```
lowPos k = 6W2(k−2) + 3W4(k−4)                              (P:89)
lowNeg k = 4W3(k+2) + 12N3(k+2) + N2(k−2) + N4(k−4)         (P:90-91)   ← 1/32 半宽: 6·2+3·4 = 24/32
upPos  k = 6W2(k+1)+3W4(k+1)+12(N2+N4)(k+1)+N3(k−4)         (P:92-93)
upNeg  k = 4W3(k−4)                                         (P:94)
LOW8 = lowPos−lowNeg , UP8 = upPos−upNeg                     (P:97,99)
LowValid tg k v := v + lowNeg k ≤ lowPos k ;  UpValid 对偶   (P:102,104)   ← 无借位的界
enc_math: 任何 LowValid 的 v 满足 v ≤ 8corr4 n；任何 UpValid 的 v 满足 8corr4 n ≤ v   (P:1959)
```
页：`PB = 1572864`、`GK = 261632`（P:517-518）；每页 8192 lane × 96 bit、**自有 key 8176 个**（lane 8..8183，两侧各 8 边距），
lane 由 16-bit digit 经 `spread96 = widen 16 96 13` 展开（digit < 2^13）。页值
`pageOut = (lowPosV − lowNegV) + (upPosV − upNegV) << 786432`（P:547）：lane 0..8175 = `LOW8(kf+8+t)`、
lane 8192..16367 = `UP8(kf+8+t)`（P:10533 `p4_pageT`）；`lowPosV/lowNegV/upPosV/upNegV`（P:539-545）就是上面四式，
用 `cutL ... 6/4/10/4/9` 做 k±{2,4,1} 平移；`pageGuard`（P:549）保证两次减法不借位（页级 LowValid/UpValid）。

## 4 corr4 在证书里的两个入口

1. **常数 `correction A` 进 accum**（W:17906）：记录里的 4 个 `accum` 端点 `l h u v` 只含这个**常数**；
   任意两点之差 `accum b − accum a = 6S·Σ_{a<j≤b, rough} ln j` 与 corr4 无关（W:17912 `accum_diff`）。
2. **`8·corr4` 的界进 cell**：`cell4`（P:2696）用 `lowCorr: cl ≤ 8corr4 b`、`highCorr: 8corr4 a ≤ cu`，
   再经 `roomCheckUp a ((8(h'+PAD)−cl+95)/96)`、`roomCheckLo b ((8l−cu)/96)`（F:8141/8147）把 ψ 卡进 `±0.94√x`；
   `cl/cu` 就是页 lane 的 `LOW8/UP8`（`prepC` P:15778、`pageLit(L)` P:970/1837）。`PAD = 13204820309`（P:2347）。
   页不是数据：`groupVal` 只是规格（P:965），内核算；文件里只有 345 条 `bankPart` 计划（P:1162-1167 等）。

## 5 等价形式（本目录实现的就是这些）

```
P2 = Σ_{a≤n/563} 2·ln a·A(⌊n/a⌋) ;  P3 = 3·Σ_{a,c: ac≤n/563} ln a·A3(⌊n/(ac)⌋) ;  P4 = Σ_{p=ac≤n/563²} [ln p·A2(⌊n/p⌋)+M2(⌊n/p⌋)]
A(X)=#atoms≤X（A3 截到 tCap4，A2/M2 = 有序原子对的计数/对数和）；n<563^4 ⇒ P4=0；四元组因子 ≤ n/563³ = 2802
```