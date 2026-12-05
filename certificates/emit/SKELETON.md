# SKELETON — `Task7009fae2c18e45438884b677.lean` (Psi14)
模板 = `handoff/walk/_src/Task7009…lean`；`wc -c`=1,046,905 B / 16,350 行；与 main `gh api` 取回本 sha256 相同（`94d475da…`）。下列各行字节相加 = 1,046,905（逐块核过）。

| # | 块（`文件:行`） | 字节 | 随区间变？ |
|---|---|---:|---|
|1|imports+namespace+opens `:1-11` | 415 | **变**：`import` 上一链（Psi13）+ `namespace Psi14` 名 |
|2|P0a 常量 `:12-44`（`A0 B pCap4 tCap4 qCap4 S' K0 K1 SPAN`、`quadMoment`、`corr4`）| 1,443 | **7 个数变**；定义文本不变（`S'=2^24`、`SPAN=1023` 恒定）|
|3|P0a 表 `:45-117`（`TagBound`、`pairs4..quads4`、`N2/W2..N4/W4`、`lowPos/lowNeg/upPos/upNeg`、`LOW8/UP8`、`LowValid/UpValid`、两条引理）| 4,368 | 不变（只引用 #2 的 abbrev）|
|4|B.1–B.4 引擎定义 `:127-514`（`pfx/ixv/sqv/cadd/expd/tags4..tagsL`、`lo2..tabHi2/base72/lin72/quad71/phase/pageLen/pageStart/tg/c0`、`IsBank/jv/wbits/tree/pageS/rowLoop/pageH/leafH/wordH/classL/pageL/blockL/leafS/rowLeaf/leafW/segExpr/sumSeg/bankSlice`、`hiMask/selMask`）| 25,558 | 不变（`pCap4` 只在 `jv` 里以 abbrev 出现）|
|5|B.5 页/组 `:515-738`（`PB=1572864 GK=261632`、`spread96/bm96/idx96/lanesN/lanesW/cutL/pageOut/pageGuard`、`groupLoop/groupFn/digG/seqG/stLoop/groupSt/seqSt/pageOf`、`stLoopT/groupStT`）| 16,027 | 不变 |
|6|B.10 折 bank + 计划谓词 `:739-828`（`jn/ovF/unfS/unfO/partO/partC/bankPart/catP/foldLit`、`PlanOK`）| 6,102 | 不变（参数全来自 #7）|
|7|**B.7 计划参数** `:829-868`（`KS NG WN CW TA TT TQ TM TP HP1 HP2 HQ1 HQ2 UQ EX NM`、`pl2 pl3a pl3b pl4`、`gridB gridQ gridQ2`）| 2,588 | **全变**：`TA=4CW KS=17CW TP=7CW TM=9CW`、`TT=tg tCap4+2 TQ=tg qCap4+2`、`HP1,2`/`HQ1,2` 三等分、grid 是 cell 点；`CW=min(⌊K0/17⌋,⌊(tg 563−1)/4⌋)`、`NG=⌈(K1−KS)/GK⌉`、`pl*.b=KS+WN−u` 三个式子对 Psi13/Psi14 都精确复现（`a` 端另有 `vSlice`/`2TA` 修正，见 §B.7 与 `PlanOK`）|
|8|B.8 纯表达式 `:869-999`（`slV/qAA..slQ/slQ2/vals2..vals4/sec2..4/cumB..cumQ2/tot2..4/st0`、`mhi/msel`、cheap 形式、`pageLit/prepP/loP/upP`）| 8,870 | 不变（全部是 #7 的表达式）|
|9|B.9 `CfgOK/FlagsOK` + L.1 字面量机器 `:1001-1159`（`LMem/PM/natK/listK/pmK/lk1/lk2/lkp/cumTabL/stepTot/stS1/stS2/stSf/sec3f/six/tot2T..st0X`）| 7,662 | 不变（`hTA` 等字段的 `decide` 由内核验）|
|10|L.2 bank part 字面量 `:1160-1466`：261 个 `bp<c>_<i> := natK (bankPart (tree …) a n cin 16 h dl dh ok)` + `pc<c>`/`pck<c>`/`pcv<c>` | 60,273 | **仅 cell 13 尾部随 `pCap4` 变**；同一 `B`（链端）的模块逐字相同 |
|11|L.3–L.4 `:1467-1552`（`bk*`/`cumB` 读法）| 7,145 | 同上（只依赖 #10）|
|12|L.5–L.8 `:1553-1727`：`secT2/secT3/secT4` 的 `lk1` 数字表 | 13,790 | **变**：表项数 = 组覆盖的 section 数 |
|13|L.9–L.11 `:1728-1845`：`gsT` 数字表、`gsV`、`pageLitL/prepC/loC/upC` | 11,979 | **`gsT` 变**；函数文本不变 |
|14|P0b 数学 `:1853-2344`（P3、`enc_math`、`finite_identity4`、`corr4_anchor`、`scaled_psi4`、`enc_of_pages`…）| 27,137 | 4 处数值断言随区间（`by decide/norm_num` 自证）|
|15|P2 `:2345-2482`（`missedPowers 562 A B`、`powCand`、`powCandL`…）| 6,663 | 4 处数值（`A0 B pCap4`）|
|16|P3 `:2483-3225`（`loD/upD`、`slot2/slotEnd2/cell3a/cells`、`slot3/cells3/slots3/recordCheck3/make3`、`St`/`Holds`/`Step` 复用）| 42,507 | 2 处（`A0,B`）|
|17|P4 证明主体 `:3226-13010`（P6a/P6b/P6c/P6d/P6e/P5a/P5b/P5c/P4/P6f/P5d 全部分析+算术证明）| 495,239 | **不变**（本文件最大单块，占 47%）|
|18|L.20–L.21 `:13011-13324`（`tot2T_eq…st0T_eq`、数值条件）| 21,531 | 少数字面量 |
|19|L.22 bank cell 等式 `:13325-15093`（`pc4_eq … pc13_eq`，每 cell 用 ~850 个 `p6f_word … (by decide)`；`bk0…bk5_eq`）| 119,090 | **变**：word 分解随 `CW`/`pCap4` |
|20|L.25–L.28 `:15094-15642`（`secT*` 的逐项拼接等式、`slV/slQ/slQ2/vals` 的 cell 分解）| 73,690 | **变**：按 `pl*`/`secLen` |
|21|L.30–L.31 `:15643-16054`（`gsT` 拼接、`pageLitL`/`prepC` 等式、flag 检查）| 26,668 | **变**：按 `NG`/`WN` |
|22|P5 顶层注释 `:16055-16066` | 533 | 不变 |
|23|**记录** `:16067-16315`：249 × `noncomputable def r<i> := make3 (prepC pageLitL) encD true 0x<64 hex> 64 <a> <l> <h> <u> <v> (by decide)` | 59,152 | **全变**：237.56 B/条 = 4 个 accum 界 + 64 个 4-bit 宽度码（`pickW code i = 5+nibble`）；`a`=上一记录终点，跨度 `64·3145728` |
|24|`wk0…wk7` `:16316-16341`：`Step a l h b u v` 的 32 条记录二叉/五叉 `Step.comp` 组合 | 6,883 | **全变**（端点数值 + 组合树）|
|25|顶层定理 `:16342-16350`：`theorem Conjectures.Cuts.Task7009… : (∀ x, 1e11 ≤ x → x ≤ 5.5e11 → |ψ x − x| ≤ 0.94√x) := … (W11bLeaf.both.comp (Psi12.range4.comp (Psi13.range4.comp Psi14.rangeA)))` | 707 | **变**：`RangeBoth ∅` 下的 statement 数字、定理名、组合链 |

**结论**：逐区间变的只有 5 类——(i) #2 的 7 个常量；(ii) #7 整个计划参数块；(iii) #10/#12/#13 的 cell-13 尾 + `secT*`/`gsT` 数字；(iv) #19/#20/#21 的拼接证明；(v) #23–#25 数据+端点+定理。其余 ~64% 字节（#3–#6, #8, #9, #17, #22）逐字不变。
**同 `B`（链端）的子区间/子模块**：`pCap4,tCap4,qCap4` 不变 ⇒ #10/#11/#19 逐字相同；只有 #7 的 `KS/NG/WN/pl*.b`、#12/#13/#20/#21 的窗口长度、#23–#25 变。这是前缀生成器（`emit.py --prefix`）的前提。
**记录与 `Holds` 的接口**：#23 的 `l,h,u,v` 是 `accum` 在 `a`、`a+64·3145728` 处的上下界（`Holds`，P:3139–3213 `make3`），行尾 `(by decide)` 只证 `hb: 0<n ∧ A0≤a ∧ a+3145728n≤B ∧ a%6=0`；真正的内核检查是 `make3` 的默认参数 `ck : recordCheck3 … = true := by decide +kernel`。
