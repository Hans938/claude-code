# FPS Shield — PRODUCT_REQUIREMENTS.md

> C 线 Day 1 交付（C1）。产品定义：**Contextual Risk Assessment + Proportional Payment Protection**（先判断风险，再决定采取多大程度的保护）。
> 状态：初稿，含 6 个待 C 确认的开放问题（见 §9）。所有分数均为比赛原型的初始假设，不是经真实银行交易训练或验证的模型；评审时不声称任何检测准确率。

## 1. 一句话定义

FPS Shield 在付款那一刻评估上下文风险，并按风险等级提供**成比例**的保护：低风险静默通过、中风险给用户选择、高风险做交易级保护（而不是冻结账户）。

## 2. 用户要做的决定

付款那一刻，用户必须决定：这笔钱**直接转**，还是**用保护方式转**（托管 / 可撤销 / 取消）。FPS Shield 把这个模糊决定变成一次可解释的选择。

## 3. 三个场景（用户旅程）

### 场景 1 · Silent Pass — 避免误报和用户疲劳（低风险 · 不打扰）

- **例子**：给经常转账的朋友分摊晚餐费用（HKD 320，信任名单内，正常时间，无诱导）。
- **方案**：检查收款人熟悉度 → 对比历史金额与时间 → 判断对话有无诈骗线索 → 风险分 0–34 → 后台静默通过。**用户不需要看到警告弹窗，也不应被迫回答额外问题。**
- **Demo 验收**：用户输入正常付款后直接显示完成状态；不弹出诈骗警告。

### 场景 2 · Flexible Protection — 避免只凭一个可疑特征就冻结付款（中风险 · 给用户选择）

- **例子**：Carousell 陌生卖家要求先付订金再交付电子产品（HKD 2,800，首次付款，要求先付款、脱离平台沟通）。
- **方案**：不直接冻结，而是把风险原因明确展示（First-time recipient / Payment before delivery / Off-platform pressure），随后提供三个选择：
  1. **24-hour Micro-Escrow**：模拟托管，款项待释放，确认收货后模拟放款；
  2. **15-minute Reversible Window**：模拟可撤销窗口，付款待确认，窗口内可取消；
  3. **Cancel Payment**：取消本次付款。
- **注意**：这些是产品原型内的模拟状态，不是真实银行托管或真实 FPS 撤销。
- **Demo 验收**：用户能看懂风险原因，能选择保护方式，能看到状态由 `awaiting_user_choice` 变为 `held_in_simulation` 或 `reversible_pending`。

### 场景 3 · Family Guard — 避免高风险付款影响正常生活（高风险 · 精准保护）

- **例子**：冒充政府/银行工作人员，要求保密并马上转账（HKD 18,800，陌生收款人）。
- **方案**：风险达到高等级时：标记为 `awaiting_family_approval` → 展示具体风险原因 → 提供模拟家庭成员共同确认 → **不冻结整个账户** → 同一用户仍能支付 HKD 120 的日常杂货。
- **关键设计**：**保护对象是有风险的交易，而不是整个用户账户。**
- **Demo 验收**：HKD 18,800 进入待共同确认状态，但 HKD 120 杂货付款仍正常完成。
- **边界**：家庭共同确认只使用 Demo 按钮模拟，不发送真实通知，不声称完成身份认证。

## 4. 风险评分规则（MVP：可解释的确定性规则）

第一版**不让大模型直接决定是否冻结付款**：结果可复现、易测试、便于向评委解释。

### 4.1 评分维度

| 维度 | 触发条件 | 分值 |
| --- | --- | --- |
| 对话风险 | 一般性催促（urgency） | +4 |
| 对话风险 | 冒充政府、银行或权威人士 | +18 |
| 对话风险 | 要求保密（secrecy） | +8 |
| 对话风险 | 先付款后交货 | +12 |
| 对话风险 | 要求离开正规平台交易 | +8 |
| 对话风险 | 保证高回报或无风险投资 | +16 |
| 收款人风险 | 首次向该收款人付款 | +12 |
| 收款人风险 | 命中合成测试数据中的可疑收款人 | +10 |
| 金额风险 | 金额超过个人典型金额 3 倍 | +12 |
| 金额风险 | 金额超过个人典型金额 5 倍 | +18 |
| 行为风险 | 异常时间转账 | +5 |
| 行为风险 | 24 小时交易频率显著高于基线 | +5 |
| 情报风险 | 命中明确标记的合成诈骗指标 | +10 |

### 4.2 维度上限（防重复计算与单一因素误报）

| 维度 | 上限 |
| --- | --- |
| 对话风险 | 30 |
| 收款人风险 | 25 |
| 金额风险 | 20 |
| 行为风险 | 15 |
| 情报风险 | 10 |
| **总分** | **100** |

### 4.3 必须写进代码的三条限制

1. 单独出现 `urgency=true` 只加 4 分，不能直接触发高风险。
2. 首次向陌生收款人付款最多只加 12 分，不能单独触发 Family Guard。
3. 缺少聊天内容时，不加聊天风险分，也不能把「无法判断」理解为「没有诈骗风险」（响应须带 `signals_missing=true`，见契约开放问题 OQ-3）。

### 4.4 等级边界与后续行为

| 分数 | risk_tier | 后续行为 | payment_status |
| --- | --- | --- | --- |
| 0–34 | `silent_pass` | 静默通过（allow） | `simulated_completed` |
| 35–75 | `flexible_protection` | offer_protection（三选一） | `awaiting_user_choice` |
| 76–100 | `family_guard` | 交易级保护（见 4.5） | 按 4.5 分流 |

### 4.5 Family Guard 交易级保护条件（原型假设，非香港银行实际规则）

```plaintext
IF risk_score >= 76:
    IF amount_hkd >= high_value_threshold:
        payment_status = "awaiting_family_approval"
    ELSE IF amount_hkd < 500:
        payment_status = "simulated_completed"
    ELSE:
        payment_status = "awaiting_user_confirmation"
```

```plaintext
high_value_threshold = max(5000, 5 * typical_payment_hkd)   # 可配置
```

保证演示效果：即使有一笔高度可疑的 HKD 18,800 转账待家庭确认，HKD 120 日常杂货仍能支付。
⚠️ `amount >= high_value_threshold` 分支的 `< 500 → 静默完成` 规则存在漏报风险（见 §9 OQ-5），待 C 决策。

## 5. 目标评分与计算示例

| 场景 | 分值 | 级别 | 后续行为 |
| --- | --- | --- | --- |
| Silent Pass | 0 | silent_pass | 静默通过 |
| Flexible Protection | 48 | flexible_protection | 托管/可撤销/取消三选一 |
| Family Guard | 90 | family_guard | 高额付款待家庭共同确认 |

**Carousell 陌生卖家（48）**：首次付款 12 + 先付款后交货 12 + 脱离平台 8 + 催促 4 + 金额 >3×基线 12 = 48 → Flexible Protection。
（2800 / typical 650 = 4.3× → 落在 3 倍档）

**冒充权威（90）**：冒充权威 18 + 保密 8 + 催促 4（对话维度合计 30，恰好触顶）+ 新收款人 12 + 命中合成可疑收款人 10（收款人维度 22/25）+ 金额 >5×基线 18 + 异常时间 5 + 频率 5（行为维度 10/15）+ 命中合成情报 syn_003 10 = **90** → Family Guard。
（18800 / typical 420 ≈ 44.8× → 5 倍档；23 时不在 [7,21]；24h 6 笔 ≥ 2×2+2）

> 注：C 原文按 80 计算（未含可疑收款人 +10），fixture 通过 `synthetic_risk_match` 收款人命中补足到 90 —— 两种口径的差异已在审查报告（docs/BOB_REVIEW_PROMPT1_2.md）中说明，待 C 确认（OQ-2）。

### 行为信号的可操作定义（提案，待 C 确认，OQ-4）

- **异常时间**：`hour_local` 不在 `usual_active_hours` 区间内（含边界）→ +5。
- **频率异常**：`transaction_count_24h >= 2 × avg_daily_payment_count + 2` → +5。
- **金额异常**：`amount_hkd / typical_payment_hkd >= 5` → +18；`>= 3` → +12（取高档，不叠加）。

## 6. 必须防范的四种产品设计错误

| 潜在问题 | 容易出现的错误 | 解决办法 |
| --- | --- | --- |
| 误报 | 只因为陌生收款人就拦截 | 单一新收款人不能触发 Family Guard |
| 漏报 | 只检查银行数据，不看聊天上下文 | 融合对话信号、收款人和行为基线 |
| 隐私泄露 | 将完整 WhatsApp 对话传到后端 | 前端脱敏，只传结构化风险信号 |
| 过度拦截 | 一笔高风险付款导致账户全部冻结 | 对单笔异常交易采取分级保护 |

## 7. 隐私设计（按 C 的修正口径表述）

**Privacy-preserving context processing**：原型演示在传输付款相关上下文到后端之前完成结构化信号提取与脱敏；演示后端不存储原始对话记录。
- 前端把聊天内容转换为 `conversation_signals` 布尔信号（可选附 `matched_intel_ids`），**原始文本不出前端**。
- 后端不落盘、不打印原始聊天；日志只含结构化信号。
- （P2 提案，OQ-6）如需 HKMA 实体比对：前端只传提取出的实体 token（如 `mentioned_entities: ["PayPal"]`），不传全文。

## 8. 明确的非目标与诚实性规则

- 不接入真实 FPS/银行接口；不发起真实转账；不做真实家庭成员通知。
- 不声称连接警方 Scameter API（无公开 API）；HKMA 数据只做公开警示展示与确定匹配，不用于给收款账户定性。
- 合成数据始终带 `synthetic_demo_only` 标注。
- **评审时不声称模型达到任何准确率/检出率**；不使用无依据的比例表述（如「95% 日常转账」→ 改为定性描述：*Designed to keep routine, low-risk transfers uninterrupted through contextual and personalized risk assessment.*）。

## 9. 开放问题（待 C 确认后冻结规则）

| 编号 | 问题 | 建议 |
| --- | --- | --- |
| OQ-1 | `/risk/assess` 返回 `assessment_id`，但 `/payments/{id}/*` 用 `payment_id` —— 两者关联未定义 | assess 响应增加 `payment_id` 字段 |
| OQ-2 | 可疑收款人 +10 计入收款人维度（→90）还是与情报维度同一命中只计一次（→80）？ | 两个维度分别计分（各维度有 cap），fixture 目标 90 |
| OQ-3 | `conversation_signals` 整体缺失时的行为 | 返回 400 INVALID_REQUEST 或 `signals_missing=true` 并按中性处理（不加对话分、不视为安全） |
| OQ-4 | 行为信号阈值（异常时间/频率）的操作性定义 | 见 §5 提案 |
| OQ-5 | risk≥76 且金额 <500 → `simulated_completed`：高分小额（如 499 给可疑收款人）会静默完成 | 建议 `<500` 也至少 `awaiting_user_confirmation`；或「命中情报/指标库时永不静默」 |
| OQ-6 | 新契约不再传原始聊天 → HKMA 实体比对如何适配 | 前端提取 `mentioned_entities`（脱敏 token）作为可选字段 |
| OQ-7 | 情报匹配 `message_pattern` 类指标（syn_002/003）的触发方式 | 方案 A：fixture 显式给 `matched_intel_ids`（已采用，保 48/90 可复现）；方案 B：信号组合自动映射（需定义映射表，会使 flexible 场景 +10 变 58，与 C 的 48 示例冲突） |
