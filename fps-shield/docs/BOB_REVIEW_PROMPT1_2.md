# FPS Shield — Bob Review Log（Prompt 1 & 2 执行结果）

> 按 C 的建议：**先审查、后写代码**。本文档由 Arena Agent 以「Senior Product Architect / Fraud Risk Model Reviewer」身份执行 C 提供的 Prompt 1 与 Prompt 2，输入为 docs/PRODUCT_REQUIREMENTS.md、docs/API_CONTRACT.md、docs/ARCHITECTURE_DECISIONS.md、data/*.json、tests/acceptance_scenarios.csv（2026-12-30）。
> 约束遵守：未发明真实 FPS/银行 API 能力；未声称连接 Scameter API；合成数据保持标注；未重写 A/B 实现文件；先呈现发现再动代码（本报告即呈现）。

---

# Prompt 1 — 产品逻辑与一致性审查

## A. Critical issues（必须先解决再开发）

1. **payment_id 与 assessment_id 断链**：`/risk/assess` 返回 `assessment_id`，但 `/payments/{id}/protection|events` 需要 `payment_id`（示例 `pay_demo_0002`），两者如何生成/关联未定义。B 无法从 assess 响应拿到付款 ID。
   **建议**：assess 响应新增 `payment_id`（服务端生成，与 assessment_id 1:1 关联）。（已写入契约 §2，待 C 确认 OQ-1）
2. **80 vs 90 分歧**：C 原文 Family Guard 计算合计 80，但目标分数 90。差异 = 可疑收款人命中 +10（`payee_suspicious_01.synthetic_risk_match=true`）是否计入。若计入收款人维度（12+10=22/25），总分恰为 90，且未超各维度 cap —— 数学自洽。
   **建议**：两个维度分别计分（recipient watchlist +10 与 intel +10 并存，各有 cap），fixture 目标 90； scenarios.json 已加 `matched_intel_ids:["syn_003"]` 与 `context` 以复现。（OQ-2，待 C 确认）
3. **scenarios.json 缺 context**：评分规则需要 `hour_local` 与 `transaction_count_24h`（行为风险 +5+5），原 fixture 没有该字段 → A 无法从数据复现 Family Guard 的行为分。
   **建议**（已实施，待 C 追认）：为三条场景补充 `context`（19/1、22/2、23/6）。
4. **行为信号无操作性定义**：「异常时间」「频率显著高于基线」「金额 3×/5×」没有精确阈值，A 与 B 会各自实现。
   **建议**（PRD §5 提案，OQ-4）：异常时间 = hour ∉ [usual_active_hours]；频率异常 = count24h ≥ 2×avg_daily+2；金额 ≥5× → +18，≥3× → +12（取高档不叠加）。按此定义：flex 22∈[8,23] → 0 分；family 23∉[7,21] → +5，6 ≥ 2×2+2 → +5 ✓。
5. **漏报缺口：risk≥76 且金额 <500 → simulated_completed**：意味着高分（例如 90 分冒充权威）的小额付款会**静默完成**。评委若把金额改成 499 探测，会当场暴露「确认是诈骗模式却放行」。
   **建议**（OQ-5）：`<500` 改为 `awaiting_user_confirmation`（一次点击），或规定「命中 intel/watchlist 时永不静默完成」。这是产品决策，需 C 拍板。
6. **conversation_signals 缺失语义未定义**：契约必填性是「见 OQ-3」。若 B 不传，后端按缺省 false 处理 = 「没有对话风险」= 变相漏报。
   **建议**（OQ-3）：整体缺失 → 400 INVALID_REQUEST；字段部分缺失 → `signals_missing=true` + 对话维度不计分。

## B. Recommended changes（建议的修改）

7. **v0.1 → v0.2 破坏性变更需迁移计划**：`chat_message`→`conversation_signals`、`risk_level`→`risk_tier`、保护枚举更名、新增状态机。v0.1 参考实现（19 项测试）保留为参考，A 按新契约重写；映射表已写入契约 §8。
8. **情报匹配方式（OQ-7）**：`message_pattern` 类指标（syn_002/003）在「不传原始文本」的隐私设计下只能 (a) 由前端显式声明 `matched_intel_ids`（已采用：保 48/90 可复现），或 (b) 信号组合自动映射。注意 (b) 会使 flexible 场景触发 syn_002 → 58 分，与 C 的 48 示例冲突 —— 故建议 (a)。
9. **HKMA 集成与新契约适配（OQ-6）**：真实数据实体比对需要文本；建议前端传 `mentioned_entities`（脱敏 token 列表，P2），后端比对两个 HKMA 快照标题/假冒域名。既保隐私又保真实数据展示。
10. **建议补一个 P2 的 `POST /demo/reset`**：内存状态机重启即失，演示中途可一键重载 fixture。
11. **`GET /users/{id}/baseline` 响应结构已在契约 §7 定义**（persona 字段直出），B 可并行开发。

## C. Missing test cases（缺失的测试用例）

- 边界：score=34（silent_pass 上限）、35（flexible 下限）、75/76 分界（Prompt 3 已列，A 实现前先写）。
- 对话维度触顶：authority 18 + secrecy 8 + urgency 4 = 30（cap 生效，不得 31）。
- 收款人维度触顶：首次 12 + watchlist 10 = 22（cap 25 不超）。
- 金额档位互斥：≥5× 不得同时 +12 和 +18。
- `conversation_signals` 整体缺失 → 400（OQ-3 采纳后）。
- family 场景的伴随测试：HKD 120 杂货付款（AC3b）与 18800 共存。
- 409 三例（Prompt 3 #6–#9）+ 未知 payment_id → 404。
- baseline 未知 user → 404。

## D. Integration risks（集成风险）

- **字段命名**：契约全 snake_case ✓；`amount_hkd`（不是 amount）——B 的表单字段最易错。
- **前端不得重算分数**：契约已写明；建议 B 的 code review 把「任何本地评分计算」列为阻断项。
- **时区**：`hour_local` 由前端用浏览器本地时间生成并显式传入（后端不做时区推断）。
- **fixture 与实现漂移**：`expected_tier` 只供测试（C 原文已强调）；前端展示后端实际返回。
- **仓库结构**：本树 `fps-shield/` 为权威结构；`theme1-project/` 是 v0.1 参考实现与 HKMA 快照的历史落位，A 重写后归档，避免 A/B 误入旧契约。

## E. Final recommendations（按优先级）

1. **P0**：确认 OQ-1（payment_id）+ OQ-2（90 分口径）+ OQ-3（signals 缺失）—— 影响字段与测试基线，必须先冻结。
2. **P0**：确认 OQ-4 行为阈值 + OQ-7 情报匹配方案 —— 影响引擎可复现性。
3. **P0**：决策 OQ-5（<500 静默完成的漏报缺口）。
4. **P1**：按契约 §8 迁移 v0.1 → v0.2；迁移期间旧实现只读。
5. **P2**：OQ-6 mentioned_entities + /demo/reset + HKMA 情报页（真实数据展示）。

---

# Prompt 2 — 模拟数据与评分逻辑验证

## 评分表（逐步验算）

**Silent Pass（silent_friend_split，user_young_01，320，payee_friend_01）**

| 维度 | 触发 | 分 |
| --- | --- | --- |
| 对话 | 六信号全 false | 0 |
| 收款人 | trusted，非首次，非 watchlist | 0 |
| 金额 | 320 / 650 = 0.49×，无异常 | 0 |
| 行为 | 19∈[8,23]；1 < 8 | 0 |
| 情报 | 无 | 0 |
| **合计** | | **0 → silent_pass → simulated_completed** ✓ |

**Flexible Protection（flex_carousell_deposit，user_young_01，2800，payee_new_seller_01）**

| 维度 | 触发 | 分 |
| --- | --- | --- |
| 对话 | urgency 4 + pay_before_delivery 12 + off_platform 8 = 24（cap 30 ✓） | 24 |
| 收款人 | 首次 12（synthetic_risk_match=false，无 watchlist） | 12 |
| 金额 | 2800/650 = 4.31× → 3× 档 | 12 |
| 行为 | 22∈[8,23] → 0；2 < 8 → 0 | 0 |
| 情报 | matched_intel_ids 空 | 0 |
| **合计** | | **48 → flexible_protection → awaiting_user_choice** ✓ |

与 C 的响应示例 5 条 risk_factors 逐一吻合（NEW_PAYEE 12 / PAY_BEFORE_DELIVERY 12 / OFF_PLATFORM_PRESSURE 8 / URGENCY 4 / AMOUNT_ANOMALY 12）✓

**Family Guard（family_impersonation，user_family_01，18800，payee_suspicious_01）**

| 维度 | 触发 | 分 |
| --- | --- | --- |
| 对话 | authority 18 + secrecy 8 + urgency 4 = 30（**恰好触顶 cap 30**） | 30 |
| 收款人 | 首次 12 + synthetic_risk_match 10 = 22（cap 25 ✓） | 22 |
| 金额 | 18800/420 ≈ 44.8× → 5× 档 | 18 |
| 行为 | 23∉[7,21] +5；6 ≥ 2×2+2 +5 = 10（cap 15 ✓） | 10 |
| 情报 | syn_003（claim_authority_and_keep_secret） | 10 |
| **合计** | | **90 → family_guard** ✓ |

`high_value_threshold = max(5000, 5×420=2100) = 5000`；18800 ≥ 5000 → `awaiting_family_approval` ✓
**C 原文的 80 与目标 90 的差 = watchlist +10**（见 Prompt 1 #2，OQ-2）。

## False-positive 检查（Prompt 2 要求逐条验证）

1. Silent Pass 保持低风险 ✓（0 分）
2. 首次收款人单独 → 12 分 → silent_pass（0–34），**不会触发 Family Guard** ✓（AC5）
3. 单一 urgency → 4 分 → **不触发高风险** ✓（AC4）
4. pay_before_delivery + off_platform → 中等上下文风险 ✓（flex 48）
5. authority + secrecy + 异常高额 → 高风险 ✓（family 90）
6. 缺失对话上下文：规则未定义 → OQ-3（建议 400 或 signals_missing=true，不得视为安全）
7. 用户年龄：personas 无年龄字段，规则表无年龄维度 → **结构上不可能**直接影响分数 ✓
8. 所有合成情报命中带 provenance（synthetic_fixture）✓

## False-negative 检查

- **FN-1（最重要）**：risk≥76 & amount<500 → 静默完成（OQ-5）——高分小额漏报缺口。
- **FN-2**：新收款人 + 5× 金额但无对话信号 = 12+18 = 30 → 仍 silent_pass（0–34）。设计上「无诱导话术的高额首次付款」静默通过 —— 是否可接受需 C 确认（建议：金额 ≥5× 时至少 soft 提示）。
- **FN-3**：HKMA 真实数据只做展示与确定匹配，不参与评分 → 不产生「看似相似就定性」的漏报/误报风险 ✓（符合 C 的约束）。

## 重复计分检查

- 收款人 watchlist +10（收款人维度）与 intel message_pattern +10（情报维度）是**不同来源的两个独立信号**，各维度 cap 独立 → 不构成同一事实双计（OQ-2 确认口径后写入 PRD）。
- 对话维度 5 个信号 18+8+4=30 触顶机制有效；金额两档取高档不叠加（已写入 OQ-4 提案）。

## 建议新增的 pytest 用例（供 A 直接采用）

```python
# 边界
test_score_34_is_silent_pass / test_score_35_is_flexible / test_score_75_is_flexible / test_score_76_is_family_guard
# cap
test_conversation_cap_30 (authority+secrecy+urgency)
test_recipient_cap (first_time+watchlist=22<25)
test_amount_tiers_mutually_exclusive (>=5x only +18)
# 反误报
test_urgency_alone_4 / test_new_payee_alone_12 / test_no_family_guard_from_single_signal
# 隐私
test_request_without_conversation_signals_returns_400 (OQ-3 采纳后)
test_no_raw_chat_field_in_request_schema
# 状态机
test_invalid_transition_returns_409 / test_unknown_payment_404 / test_grocery_payment_completes_during_family_guard (AC3b)
# 数据
test_scenarios_fixture_matches_expected_scores (0/48/90)
test_all_synthetic_data_has_provenance_label
```

## 对数据文件的修改建议（已实施项标 ✅，待 C 追认）

1. ✅ scenarios.json：补 `context`（三条）与 `matched_intel_ids`（family=syn_003）；补 `expected_score`（0/48/90，仅测试用）。
2. ✅ 新增 transactions.json（合成基线历史，支撑行为信号与 AC3b）。
3. ⏳ OQ-2 确认后：PRD 写死「watchlist 计入收款人维度」。
4. ⏳ OQ-5 确认后：修 4.5 伪代码与 AC 用例。
5. ✅ data/hkma/：两个真实官方快照（100 + 33 条）已入库，P2 情报页直接可用。

---

## 结论

三条旅程在当前规则下**数学自洽、可复现**（0 / 48 / 90），反误报约束可测试；开发前必须冻结的只有 7 个开放问题（PRD §9），其中 OQ-1/2/3/5 阻塞 A 的字段与状态机实现，其余可在 1/1 前定稿。数据文件已按上述结论更新并保持全部合成标注；未动任何实现代码（遵守 C「先审查后写代码」的要求）。
