# FPS Shield — API Contract v0.2（C 线权威接口约定）

> C 线 Day 1 交付（C2）。A（FastAPI）与 B（React/Next.js）必须使用同一份字段约定。
> **本版本取代 v0.1**（v0.1 = `theme1-project/docs/API_CONTRACT.md`，映射见 §8）。
> 前端必须直接展示后端返回的 `risk_score`、`risk_tier`、`risk_factors`；**前端不得自行计算风险分数**。
> 状态：初稿；标注 [OQ-n] 的条目待 C 确认（见 PRODUCT_REQUIREMENTS.md §9）。

## 0. Base URL

```plaintext
http://localhost:8000/api/v1
```

## 1. 端点一览

| Method | Endpoint | 用途 | 优先级 |
| --- | --- | --- | --- |
| POST | `/risk/assess` | 计算付款风险 | P0 |
| POST | `/payments/{id}/protection` | 用户选择保护方案 | P0 |
| POST | `/payments/{id}/events` | 推进付款状态 | P0 |
| GET | `/scenarios` | 获取三种演示场景 | P0 |
| GET | `/users/{id}/baseline` | 获取用户行为基线 | P1 |

## 2. POST /risk/assess

### 请求

```json
{
  "scenario_id": "flex_carousell_deposit",
  "user_id": "user_young_01",
  "recipient_id": "payee_new_seller_01",
  "amount_hkd": 2800,
  "currency": "HKD",
  "conversation_signals": {
    "urgency": true,
    "secrecy": false,
    "authority_impersonation": false,
    "investment_guarantee": false,
    "off_platform_pressure": true,
    "payment_before_delivery": true
  },
  "context": {
    "hour_local": 22,
    "transaction_count_24h": 2
  }
}
```

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `scenario_id` | string | 是 | 演示场景 ID（scenarios.json） |
| `user_id` | string | 是 | 三个 persona 之一 |
| `recipient_id` | string | 是 | recipients.json 中的收款人 |
| `amount_hkd` | number | 是 | > 0；金额风险按 persona 基线计算 |
| `currency` | string | 是 | MVP 固定 `HKD` |
| `conversation_signals` | object | 见 OQ-3 | 六个布尔信号；**前端脱敏产物，不含原始聊天** |
| `context` | object | 是 | `hour_local`（0–23，浏览器本地时间）、`transaction_count_24h` |
| `matched_intel_ids` | string[] | 否 | 前端提取并声明的合成指标命中（带 provenance）[OQ-7 采用方案 A] |

### 响应 200

```json
{
  "assessment_id": "assess_demo_0002",
  "payment_id": "pay_demo_0002",
  "scenario_id": "flex_carousell_deposit",
  "risk_score": 48,
  "risk_tier": "flexible_protection",
  "risk_factors": [
    { "code": "NEW_PAYEE", "label": "First payment to this recipient", "points": 12, "source": "recipient" },
    { "code": "PAY_BEFORE_DELIVERY", "label": "Payment requested before goods are received", "points": 12, "source": "conversation" },
    { "code": "OFF_PLATFORM_PRESSURE", "label": "Seller is requesting off-platform communication", "points": 8, "source": "conversation" },
    { "code": "URGENCY", "label": "Urgency language detected", "points": 4, "source": "conversation" },
    { "code": "AMOUNT_ANOMALY", "label": "Amount is unusual compared with user baseline", "points": 12, "source": "baseline" }
  ],
  "recommended_action": "offer_protection",
  "protection_options": ["micro_escrow", "reversible_window", "cancel"],
  "payment_status": "awaiting_user_choice",
  "signals_missing": false,
  "disclaimer": "Simulation only. No real FPS payment or escrow is performed."
}
```

说明：
- `payment_id` 为 [OQ-1] 提案新增（关联 §3/§4 的付款操作）。
- `risk_factors[].points`：命中该因素的当前分值（0 分因素不列出）；顺序按 points 降序。
- `signals_missing`：[OQ-3] 提案——conversation_signals 缺失时为 `true`，且对话维度不计分、不视为安全。
- `risk_tier` 枚举：`silent_pass | flexible_protection | family_guard`；边界 34/35、75/76。
- `payment_status` 枚举：`simulated_completed | awaiting_user_choice | awaiting_user_confirmation | awaiting_family_approval | held_in_simulation | reversible_pending | released_in_simulation | refunded | cancelled | completed | approved | rejected`。
- `protection_options` 枚举：`micro_escrow | reversible_window | cancel`（family_guard 高额场景默认推荐 family_cosign 流程）。

## 3. POST /payments/{id}/protection

用户选择保护方案（例：24 小时 Micro-Escrow）。

```http
POST /api/v1/payments/pay_demo_0002/protection
{ "action": "micro_escrow" }
```

响应：

```json
{
  "payment_id": "pay_demo_0002",
  "payment_status": "held_in_simulation",
  "protection_type": "micro_escrow",
  "next_step": "await_delivery_confirmation",
  "is_real_money": false
}
```

`action` 枚举：`micro_escrow | reversible_window | cancel | family_approve | family_reject`（后两个仅 family_guard 状态可用）。
非法 `action` 或非法当前状态 → `409`（见 §6）。

## 4. POST /payments/{id}/events

推进付款状态（例：确认收货）。

```http
POST /api/v1/payments/pay_demo_0002/events
{ "event": "delivery_confirmed" }
```

响应：

```json
{
  "payment_id": "pay_demo_0002",
  "payment_status": "released_in_simulation",
  "message": "Delivery confirmed. Simulated funds released."
}
```

## 5. 三个状态机

**Micro-Escrow**

```plaintext
awaiting_user_choice
        |
        v
 held_in_simulation
      /     \
     v       v
 released   refunded        (released_in_simulation / refunded)
```

**Reversible Window**

```plaintext
awaiting_user_choice
        |
        v
 reversible_pending
      /       \
     v         v
 cancelled   completed      (15 分钟模拟窗口)
```

**Family Guard**

```plaintext
awaiting_user_choice
        |
        v
awaiting_family_approval
       /     \
      v       v
  approved   rejected
```

> 这是本地模拟付款状态机，不是对真实 FPS 结算、撤回或资金托管机制的承诺。

## 6. 错误处理（评委可见的约束性业务逻辑）

**状态非法迁移必须由后端拒绝（HTTP 409 Conflict），前端不能自行改状态。**

- 已释放的 Micro-Escrow 不能再次退款；
- 尚未进入 Family Guard 的交易不能直接执行家庭审批；
- 已取消的 Reversible Window 不能再完成。

统一错误信封：

```json
{
  "error": {
    "code": "INVALID_STATE_TRANSITION",
    "message": "delivery_confirmed is not valid for this payment state."
  }
}
```

错误码：`INVALID_REQUEST`（400，字段校验）、`NOT_FOUND`（404，未知 payment/user/scenario）、`INVALID_STATE_TRANSITION`（409）。

## 7. GET /scenarios 与 GET /users/{id}/baseline

- `GET /scenarios` → `{ "scenarios": [ data/scenarios.json 的三条 ] }`
- `GET /users/{id}/baseline`（P1）→ persona 基线：

```json
{
  "user_id": "user_young_01",
  "typical_payment_hkd": 650,
  "usual_active_hours": [8, 23],
  "avg_daily_payment_count": 3,
  "trusted_payee_ids": ["payee_friend_01", "payee_shop_01"]
}
```

未知 user → 404 `NOT_FOUND`。

## 8. v0.1 → v0.2 映射（迁移说明）

| v0.1（FinFlow 参考） | v0.2（FPS Shield 权威） |
| --- | --- |
| `chat_message`（原始文本） | `conversation_signals`（结构化布尔，前端脱敏产物） |
| `risk_level` LOW/MEDIUM/HIGH/CRITICAL | `risk_tier` silent_pass/flexible_protection/family_guard |
| `risk_factors: string[]` | `risk_factors: {code,label,points,source}[]` |
| `amount` | `amount_hkd` + `currency` |
| 保护枚举 DIRECT_TRANSFER/MICRO_ESCROW/REVERSIBLE_CLEARING | `micro_escrow / reversible_window / cancel`（+ 静默 allow） |
| 无付款状态机 | `payment_status` + 两个付款推进端点 + 409 约束 |
| `recommended_action` | 保留；枚举更新为 `allow | offer_protection | require_family_cosign` |

v0.1 参考实现（含 19 项测试与 HKMA 快照接入）保留在 `theme1-project/backend/`，A 按本契约重写后迁移；迁移时 C 的旧验收样例映射：`seller_001`→`payee_new_seller_01` 类旅程。

## 9. 实现注记（给 A）

- 付款状态需内存存储（payment_id → state）；进程重启即清空 —— 建议 P2 增加 `POST /demo/reset` 重载 fixture。
- 评分引擎纯函数、确定性、可解释（4.1–4.5 于 PRODUCT_REQUIREMENTS.md）；禁止 LLM 参与决策路径。
- 行为信号阈值采用 PRD §5 提案值 [OQ-4]；`high_value_threshold = max(5000, 5 * typical_payment_hkd)`。
- HKMA 数据接入为 P1/P2：由后端导入/缓存（`data/hkma/` 快照），前端不直连 HKMA API；API 不可用时回退缓存，展示来源标签与原文链接。
