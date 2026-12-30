# API Contract v0.1（C 负责 · 2026-12-30）

> **状态：初稿完成，待 C 确认标注为「提案」的条目**
> 前后端统一使用本契约。任何变更先改本文档 + `contracts/api-contract.schema.json`，再改代码。
> 后端参考实现：`backend/`（测试 `backend/tests/test_api.py` 已验证验收样例逐字段一致）。

## 端点

| 方法 | 路径 | 用途 | 状态 |
| --- | --- | --- | --- |
| GET | `/api/v1/health` | 健康检查 | 提案（C 确认路径） |
| POST | `/api/v1/risk/assess` | 提交转账上下文，返回风险评估与保护选项 | 提案（C 确认路径；请求/响应结构来自 C） |
| GET | `/api/v1/data/scam-alerts` | 数据源状态 + 最新 HKMA 官方警示列表（演示页数据源面板用） | 新增提案（不影响 assess 契约） |

## 数据层（2026-12-30 接入，团队已定混合方案）

- **真实公开警示数据**：HKMA Open API「Scam Alert」（免注册官方 JSON API）。沙盒离线用快照 `backend/data/hkma_scam_alerts_en.json`（100 条，抓取于 2026-12-30）；联网环境设 `HKMA_LIVE=1` 可刷新，失败自动回退快照。
- **本地合成数据**：Scameter 式可疑指标库 + 已知收款人白名单（`backend/data/*.json`，全部标注 SYNTHETIC；**不声称连接警方数据库**）。
- **契约影响：无**。响应结构不变，`risk_factors` 文案更丰富（新增「收款人命中本地指标库（合成）」「聊天实体命中 HKMA 官方警示」等），验收样例仍逐字段一致（测试锁定）。

## POST /api/v1/risk/assess

### 请求（C 提供，已实现）

```json
{
  "amount": 2000,
  "recipient_id": "seller_001",
  "chat_message": "Please transfer now urgently",
  "scenario": "marketplace"
}
```

| 字段 | 类型 | 必填 | 校验 | 说明 |
| --- | --- | --- | --- | --- |
| `amount` | number | 是 | > 0 | 转账金额（提案：整数/小数待定，是否含币种待定） |
| `recipient_id` | string | 是 | 非空 | 收款人标识（提案：格式/白名单机制待定） |
| `chat_message` | string \| null | 否 | — | 聊天记录原文，可空 |
| `scenario` | string | 是 | 枚举 | 当前支持 `marketplace`（**其余场景待 C 定义**） |

### 成功响应 200（C 提供，已实现，测试通过）

```json
{
  "risk_score": 68,
  "risk_level": "MEDIUM",
  "risk_factors": [
    "Unknown recipient",
    "Urgent payment request"
  ],
  "recommended_action": "MICRO_ESCROW",
  "protection_options": [
    "MICRO_ESCROW",
    "REVERSIBLE_CLEARING"
  ]
}
```

| 字段 | 类型 | 校验 | 说明 |
| --- | --- | --- | --- |
| `risk_score` | integer | 0–100 | 风险分 |
| `risk_level` | string | 枚举 `LOW \| MEDIUM \| HIGH \| CRITICAL`（**分级阈值提案**：0–39 / 40–69 / 70–84 / 85–100） | 风险等级 |
| `risk_factors` | string[] | — | 风险因素，按权重降序 |
| `recommended_action` | string | 必须属于 `protection_options` | 建议的保护动作 |
| `protection_options` | string[] | 枚举 `MICRO_ESCROW \| REVERSIBLE_CLEARING \| DIRECT_TRANSFER`（枚举全集**待 C 确认**） | 可选保护方式 |

### 错误响应 400（提案信封，待 C 确认）

```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "请求字段校验失败",
    "details": [
      { "field": "amount", "message": "Input should be greater than 0" }
    ]
  }
}
```

## 机器可读 Schema

- `contracts/api-contract.schema.json`（JSON Schema 2020-12，前后端可直接引用）

## 对齐决策点（今天必须和 C 确认）

1. 端点路径与版本号（`/api/v1/risk/assess` 为提案）
2. `scenario` 枚举全集（目前只有 `marketplace`）
3. `risk_level` 分级阈值与 `protection_options` 枚举全集
4. 错误信封结构、错误码清单、HTTP 状态码约定
5. `amount` 是否需要 `currency` 字段；金额精度（分/元）
6. 后端演示桩的打分规则（见 `backend/risk_engine.py`）由 C 替换为真实模型时，保持契约字段不变

## 当天验收对照（来自 C 的验收标准）

- [x] 契约文档 + JSON Schema + 后端参考实现 + 13 项契约测试（含验收样例逐字段断言）
- [x] 三人开发环境：`backend/README.md` 一条命令启动（含演示页）
- [ ] C 确认上文「对齐决策点」后，将 v0.1 定稿
