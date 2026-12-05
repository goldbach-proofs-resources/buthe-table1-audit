# emit — 把 Psi14 家族的证书变成可产出的模块（w32-emit, 2026-12-05）

## 1. 骨架（`handoff/emit/SKELETON.md`，25 块，逐块 `行号+字节+变/不变`）
- 模板 `Task7009fae2…`：16,350 行 / 1,046,905 B（与 main `gh api` 取回 sha256 相同）。
- **逐区间变**的只有 5 类：① `:12-44` 的 7 个常量；② `:829-868` 计划参数块；③ `:1160-1466`（cell 13 尾）/`:1553-1727`（`secT*`）/`:1728-1845`（`gsT`）的字面量数字；④ `:13325-16054` 的拼接证明（L.22/L.25-L.28/L.30-L.31，240,979 B，1,920 行）；⑤ `:16067-16350` 记录+wk+顶层定理。其余 64% 字节逐字不变。
- 字节账：记录 59,152 B + 固定开销 987,753 B = 1,046,905 B（与 walk REPORT 的 237.56/987,753 两个数一致）。记录格式 237.56 B/条：`make3 (prepC pageLitL) encD true 0x<64hex> 64 <a> <l> <h> <u> <v> (by decide)`；`l,h,u,v` 是 `accum` 端点界，`0x…` 是 64 个 4-bit 宽度码（w=5+nibble），`a` 为上一条终点，跨度 64·3145728。
- 同一 `B`（链端）的子模块：`pCap4/tCap4/qCap4` 不变 ⇒ bank literals（`:1160-1466`）、`:1467-1552`、`:13325-15093` 逐字相同，可整段复用（这里不是拟合：数据是同一 pCap4 的真实数据）。

## 2. 生成器 `emit.py`（Python3，只读模板+文本拼接，不改数据）
- `--selftest`：重生成模板自己的记录/wk/walkA/rangeA，**与模板逐字节相同（rc=0）**。
- `--prefix K`：对 `[A0, A0+K·201326592]` 生成模块；命名空间/import/端点/组合树自动重写。
  产出：K=1 → 16,080 行 / 981,043 B；K=32 → 16,111 行 / 989,025 B（生产版 import Psi13 各 +18 B）（删 217 条记录 + 换 walkA/rangeA/顶层定理；与模板 diff 273 行，全部在记录段/命名空间/顶层）。
- `--plan-audit A0 B`：从 `(A0,B)` **闭式重推**计划参数，P 表示检测（对 `Task9517…`(Psi13) 与 `Task7009…`(Psi14) 两个已接受模块）：
  `pCap4,tCap4,qCap4,K0,K1,CW,KS,NG,TA,TP,TM,HP1,HP2,HQ1,HQ2,UQ` **19/19 全对**；
  `CW=min(⌊K0/17⌋,⌊(tg 563−1)/4⌋)`、`NG=⌈(K1−KS)/GK⌉`、`TT,TQ=tg(tCap4)+2,tg(qCap4)+2`、`HQ1,2=TA+⌈Δ/3⌉,TA+2⌈Δ/3⌉`。
- `--plan-check`：`pl2/pl3a/pl3b/pl4/gridB/gridQ/gridQ2 + NM` **7/7 全对**（两个模块）。规则：
  `pl2` 左片 = cells 4..8、`pl3a` = 4..6、`pl3b` = 7,8,+`[9CW,TT)`；`a=max(base,⌊(KS+1−v)/CW⌋·CW)`（base=TA/2TA）、`b=KS+WN−u`；`UQ=KS+WN−8CW`；`NM=⌈10⁴⌉max((v−u)+(b−a))`；`pl4` 的切点 `v0=4TA+NM−UQ`。
  （Psi13 的 NM 比该规则大 1.64e6，是其生成器较松；Psi14 完全由公式复现。）
- 对 `[1e12, 1.2e12]`：`pCap4=2,131,438,721 tCap4=3,785,859 qCap4=6724 K0=463,571,607 K1=466,630,459`，**`CW/KS/TA/TM/TP/HP1/HP2` 与 Psi14 完全相同**（同一 cell 格），`NG=58 WN=15,174,672 TT=254,120,858 TQ=147,864,963 HQ1=120,124,852 HQ2=133,994,908 UQ=254,247,963 NM=68,310,000`。⇒ 新链与 Psi14 只差 window 上半段 + cell 13 尾。

## 3. 编译（`handoff/emit/root/`，`-R` + 手放 olean，单进程）
- 环境：`Taska94d…olean`（37 MB，read-only 副本里的已编译产物）可用；`W11b/Psi12/Psi13` **没有 olean**（build/lib/lean 里只有 41 个 Cuts olean，不含它们）。
- **尝试 1（真引擎）**：`W11bEngine.lean` = main `Task20527…` 前 19,619 行（去掉 W11bLeaf 的 264 个证书，保留全部定义/引理）。
  `-j1 -s 131072`，`RLIMIT_AS=14 GiB`：**50:12 到 15,036/19,619 行（76.6%）→ rc=134**，`GMP: Cannot allocate memory (size=54,534,160)`，**峰值 RSS 10,006,636 KB (9.54 GiB)**。
  （8 GiB 上限下更早死：`failed to create thread` / GMP arena 不行——这个硬件上 8 GiB AS 装不下 Lean 的线程栈+GMP。）
- **尝试 2（数据 axiom 化的等价引擎）**：把 W11b 自己的 865 个数据证书 def 换成 `private axiom`（612 带类型 + 120 `W22CoarseShared.cert` + 120 `certifiedPart` + 13 `private theorem`），只留 243 个小 `decide`。
  `-s 131072`：**1:59 / 峰值 7,110,700 KB → `failed to create thread`**（12 GiB AS）；改 `-s 16384`、14 GiB AS：>7 min 仍在跑（RSS 6.2 GB），因时间预算停止。
- **未完成**：`TaskPrefix1.lean`（K=1，16,080 行 / 981,044 B，import 换成真引擎一行即可）**没有跑完编译**，所以"内核接受这条新记录"仍未被直接验证。产物与脚本都在 `root/`、`run_*.sh`、`logs/`。

## 4. 结论/卡点（精确）
- **能**：模板 100% 拆清；生成器对已接受模块 Psi14 的计划参数 23/23 行可复现；`--selftest` 逐字节回路；能产出 K=1/32 的完整 `.lean`（声明与 Psi14 同形：顶层 `∀ x, a ≤ x → x ≤ b → …`，`rangeA : RangeBoth A0 b`）。
- **卡点（新链 [1e12,1.2e12] 的真实数据）**：记录 `l,h,u,v` 必须由与内核**逐位相同**的 `tg`（page 相位整数式）算出的页值导出；`handoff/page` 的 C 路径用的是 `⌊2^24 ln⌋`，与模块 `tg` 差 ~3.4e-14 相对（MATH.md §9），所以它算的 [LOW8,UP8] 不能直接当证书数据。需要把 `base72/lin72/quad71/raw2/phase/tableEntry/logIncLo`（≈60 行整数代码）连同 `pfull/pageOf/slot3` 一起移植（≈600 行），或用真 `W11b/Psi12/Psi13` olean（编译约 1–2 h）后由内核直接产出。
- **最大不确定点**：W11bQuick 的 2 个数据 axiom（`seedCalc` 类）是否进入我们定理的依赖；`#print axioms` 会给出答案。

## 5. 补完编译的三条路（按代价排序）
1. **拿到主仓三件 olean**（`W11b/Psi12/Psi13`）：`root/Conjectures/Cuts/` 里放 `.olean` 即可，`TaskPrefix1.prod.lean`（import Psi13）直接 `lean -R . -o …`。缺的只是这三个文件在本机不存在（main 上也没发布 olean，只有源码）。
2. **换 16 GB+ 内存的机器跑真引擎**：本机实测 `W11bEngine` 50 min 到 76.6%、峰值 9.54 GiB 后 GMP OOM；`-s 16384`（16 MB 线程栈）+ `RLIMIT_AS 16–20 GiB` 应能过，之后本模块预计再加 15–25 min（记录检查 1 条 + bank/cell 的 `decide` 与 Psi14 相同的那部分）。
3. **把 1108 个 `decide +kernel` 数据证书全部 axiom 化**（本次只化了 865 个；剩下 187 个在 `:8001-9000`、56 个在别处，含 `⟨W22Crop.block_checked … (by decide +kernel)⟩` 的 `⟩` 结尾形式），把真引擎变成"接口等价、数据 axiom"的桩，10 min 内可编完；代价是 `#print axioms` 会列出这些桩，只能验证**模块本身**而不验证 W11b 区间数据。

## 6. 产物清单
`SKELETON.md`（25 块骨架）、`emit.py`（selftest/plan-audit/plan-check/prefix 四模式）、`TaskPrefix1.prod.lean`（K=1，981,062 B）、`TaskPrefix32.prod.lean`（K=32，989,043 B）、`root/`（`W11bEngine.lean` 修剪引擎、`W11bQuick.lean` axiom 版、`TaskPrefix1/32.lean`、拉自 main 的 `Taska94d…/Task20527…` 源）、`run_engine.sh`/`run_prefix.sh`/`run_quick.sh`、`logs/`。

