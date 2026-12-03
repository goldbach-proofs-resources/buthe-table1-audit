# REVERIFY — 54 条冻结陈述对着 2026-12-04 API 的复核

**结论：54/54 MATCH（空白归一化后逐字相同），0 DIFF，0 缺 statement。**
今天这 54 条**没有一条** `proved=true` 或 `claims_closed=true`（`claims_closed_reason` 全为 `null`，没有出现 `cut_inactive`）。
其中 **3 条当前不可领取**（2 条被 active claim 占着、1 条卡在 pending verification）；其余 **51 条可领取，今日分值合计 109,836**。

## 1. 方法（可复现）

| 项 | 值 |
|---|---|
| 端点 | `https://www.goldbach.tech/api/task?lemma=<id>` |
| 抓取时间 | 2026-12-04 **03:14:23–03:15:14 +0800**（54 条；另 03:16–03:17 补抓 3 条新题） |
| 节流 | 每条间隔 ≥ 0.7 s，429 指数退避（最长 30 s） |
| 结果 | 54/54 HTTP 200，**无 429**，无重试 |
| 原始记录 | `handoff/leanproof/reverify_api/json/<task-id>.json`（54 个） |
| 抓取脚本 | `handoff/leanproof/reverify_api/fetch.py`（ids 来自 `pub/.../lean/COVERAGE.tsv`，存为 `ids.txt`） |
| 比对脚本 | `handoff/leanproof/reverify_api/compare.py` |
| 归一化 | `re.sub(r"\s+", " ", s).strip()` 后 `==`（只动空白，不动任何 token） |
| Lean 侧来源 | `Buthe2a_Full.lean`（37 条）+ `Bmobr.lean`（17 条）的 `theorem task_<hex> : ... := by` 类型 |
| 产物 | `REVERIFY.tsv`（54 行，列：`task_id, points_now, proved, claims_closed, reason, stmt_match, note`） |

比对是**真的逐字**：例 `cc06…` API 与 Lean 归一化后都是 102 字符、`49562f…` 都是 100 字符，完全相等；
脚本对每条在不等时还会打印首个差异字符位置（本次一次都没触发）。

## 2. 汇总（按**今天**的分值）

| 指标 | 数值 |
|---|---:|
| 总条数 | **54** |
| `stmt_match = MATCH` | **54**（100%） |
| `DIFF / API 无 statement / 无 theorem` | 0 / 0 / 0 |
| `proved = true` | **0** |
| `claims_closed = true` | **0**（`reason` 全 `null`） |
| 当前有 active claim | **2** |
| 当前 pending verification | **1** |
| 可立即领取 | **51** 条 |
| 54 条今日分值合计 | **116,476** |
| 51 条可领取分值合计 | **109,836** |
| 3 条当前锁住的分值 | 6,640 |

因此从"还能不能解锁收益"看：**这 54 条全部仍是未证明、未关闭的开放题**（没有 `cut_inactive`、没有已接受提交），
只是其中 3 条眼下被别人占着/在审。若那 3 条释放，54 条合计仍是 **116,476**。

## 3. 被占住的 3 条（唯一需要盯的）

| task_id | 今日分值 | 状态 | 说明（API 字段） |
|---|---:|---|---|
| `L-goldbach-cut-cc06f2117ef76f499077bcc3` | 2,228 | active claim | `active_claims=1, active_claimers=1, pending=0`；`claim_history`: 11 claims / 10 released / 0 accepted |
| `L-goldbach-cut-dc020fe256f426af9c414594` | 2,215 | active claim | 同上（11 claims / 10 released / 0 accepted） |
| `L-goldbach-cut-d0a8995041e206fe36cb9c8a` | 2,197 | pending verification | `active_claims=0, pending_verifications=1, active_claimers=1`；`claim_history`: 8 claims, **7 rejected**, 0 accepted |

其余 51 条的 `claim_history` 与状态均为 `active_claims=0, pending=0, proved=false, claims_closed=false`。

## 4. 分值漂移（相对旧快照）

| 对照 | 54 条合计 | 逐条差 |
|---|---:|---|
| **今日 API（2026-12-04 03:14）** | **116,476** | — |
| `COVERAGE.tsv` 的 `points`（2026-12-04 02:24 池扫描） | 114,812 | **每条 +29…+32**（共 +1,664） |
| `COVERAGE.tsv` 的 `points_snapshot`（2026-12-03 16:34 冻结陈述快照） | 104,857 | 每条 +213…+217（共 +11,619） |

也就是说，平台在今天凌晨把全部 54 条的分值统一上调了约 30 分；这不是我们哪条陈述变了
（54/54 陈述逐字未变），只是计分漂移。`REVERIFY.tsv` 的 `points_now` 用今日值，不含 3 条新题。

## 5. 逐条状态

见 `REVERIFY.tsv`。三列判定摘要：

- `stmt_match`：54×`MATCH`；
- `proved` / `claims_closed`：54×`no`；
- `note`：标注 Lean 文件来源 + 上面 3 条的占用标记，其余为空（没有 `DIFF` 备注）。

`REVERIFY.tsv` 之外，`reverify_api/summary.json` 是同一套统计的机器可读版本。

## 6. 这 54 条对应的公理（编译层面，未变）

- 37 条 ψ：`buthe_theorem_2a`（Büthe 2018 Thm 2(a)，`11 < x ≤ 10^19`，`|ψ−x| ≤ 0.94√x`）；
- 17 条 AP-ψ：`bmobr_thm1_1_blanket`（BMOBR Thm 1.1 小模数推论，`q ≤ 10^4`，`x ≥ 8e9`，`1/840`）；
- 两个文件均 rc=0，`#print axioms` 只含各自公理 + `propext/Classical.choice/Quot.sound`（见 `axioms_full.txt`、`axioms_bmobr.txt`）。

新增的 3 条（6,420 分）见 `STMT_EXTRA.md` / `Extra.lean`：Büthe Thm 2(b)(c) 2 条 + BKLNW 附表 1 条。
