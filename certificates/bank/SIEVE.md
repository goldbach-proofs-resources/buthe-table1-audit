# `W11bPairs.sieve` 拆解：49 个周期掩码的确切定义

源（只读，main 1:1 副本）：`src/Task205278aa2a17617033c3bd76.lean`（W11b，记作 **W**）、
`src/Taska94d632967570e9e5d4aeac8.lean`（框架，记作 **F**）。`P=2^20=1048576`，`b=a/6`。

## 1 顶层（W:4403–4406）
```
sieve a := let b := a/6 ; mask := 2^P-1 ;
           mask XOR (mask AND raw b)                        -- W:4403-4406
raw b      := OR_{i<49} strikes b gro_i                     -- W:4452
strikes b g:= pat6Fast (P + 2*g.1) g.2  >>>  2*(b mod g.1)  -- W:4448-4449
```
即：**49 张 `P+2P_i` bit 的周期掩码，各自右移 `2*(b mod P_i)` 后 OR，取低 `P` bit，取补**。
前置条件 `a % 6 = 0`（`sieve_spec` W:4574-4575）；只用 `a/6`，故移位量是 49 个余数。

## 2 组 `g=(P_i,[(p,j1,j5)…])`（W:4444，49 组，100 个素数）
3 组三元组 + 45 组二元组 + 1 组单元 (251)；`P_i = ∏ 组内素数`（49/49 验证）。
100 个素数 = `smallPrimes`（W:4039）= 全部 5..562 的素数（与 `primes` W:1142 去掉 3 一致，
`small_spec` W:4041）。逐组表（P、素数、种子、行号）：**`SIEVE_GROUPS.tsv`**。

## 3 周期掩码 `pat6Fast L (p,j1,j5)`（F:3214-3226）
`per=2p`，`s0=2^j1+2^j5`，三次自重 `|<<per, |<<2per, |<<4per` 成 8 周期，再 `repK (k-3)`
倍增到 `2^k` 个周期（`n=(L+per)/per+1`），最后 `|<<((n-2^k)*per)` 补齐 n 个周期。
`pat6Fast_eq_pat6XK`（F:3228）⇒ **bit i = 1 ⟺ i mod 2p ∈ {j1,j5}，i<L**（严格周期 2p）。
移位用 `2*(b mod P_i)` 而非 `2*(b mod p)`：因 `p|P_i`，两者模 `2p` 相同。

## 4 种子 (j1,j5) 的算术含义（F:2189-2200）
`SeedOk p j1 j5 := j1偶 ∧ j5奇 ∧ j1,j5<2p ∧ p|val6 0 j1 ∧ p|val6 0 j5`（F:2189）；
`seed_dvd_iff`（F:2192）：对 `p∤6`，`p | val6 0 i ⟺ i mod 2p ∈ {j1,j5}`。
`val6 A j = A+3j+1+j%2`（F:2092）在 `A≡0 mod 6` 时逐一走过 `≡±1 mod 6` 的数。
⇒ **`p | val6 a j ⟺ (j + 2*(a/6 mod p)) mod 2p ∈ {j1,j5}`**（用 `val6_base` F:2097）。

## 5 结论（已被位级验证，见 CHECK.tsv）
`a≡0 (mod 6)`、`j<2^20` 时
> `bit j (sieve a) = 1 ⟺ 562-rough (val6 a j) ⟺ ¬∃p∈[5,562] 素数: p | val6 a j`
这就是 `sieve_spec`（W:4574）：`(sieve a).testBit j = true ↔ j<P ∧ Rough 562 (val6 a j)`，
`Rough r n := ∀d, d.Prime → d|n → r<d`（F:3425），`roughRange`（F:3486）。
用它的下游：`counts_correct`（W:18294）把每 `3·2^w` 个数的 rough 计数打进 `2^w` bit 字段
（`fieldWidth w=2^w`、`gridCell w=3·2^w`、`countMask`，F:5060-5062），`3·2^w·2^(20-w)=3145728`。

## 6 掩码规模
`m_i.val` 长 `P+2P_i` bit，49 张共 `55,933,386 bit = 6.83 MB`（`ΣP_i=2,276,581`，最大 174,743）。
但**每条记录的有效状态只有 49 个余数 = 8484 bit**（其余由内核按上式重算）。

## 7 bank 是**另一套**筛（不要与 `sieve` 混）
`W22Odd.groups`（W:6471）用 `mark`（W:6477）对**奇整数** `2(b+i)+1` 筛，周期 `P`、移位
`b mod P`，组内含 3（`P=8355=557·5·3`）；46 组覆盖全部奇素数 ≤562，落盘为
`bank12/14/16/18`（W:6488-6497，长度 4096/16384/65536/262144），供 `filterOdds`（W:6502）用。
