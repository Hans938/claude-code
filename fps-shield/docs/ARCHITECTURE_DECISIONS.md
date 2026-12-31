# FPS Shield — ARCHITECTURE_DECISIONS.md

> C 线 Day 1 交付（C5）。记录数据来源、隐私设计和技术边界。

## 1. 总体架构

```plaintext
                    HKMA Public APIs（真实公开警示）
                           |
                           v
                 FastAPI Data Importer（P1/P2，后端负责）
                           |
                           v                 快照缓存: data/hkma/*.json
                 Normalize / Cache Data
                           |
              +------------+------------+
              v                         v
       HKMA Public Alerts        Synthetic Scam Data (data/*.json)
              |                         |
              +------------+------------+
                           v
                 Local Risk Engine（确定性规则，纯函数）
                           |
                           v
                  Risk Assessment API（/api/v1）
                           |
                           v
              React Frontend（只渲染，不计算风险）
```

**前端不直接调用 HKMA API**：由后端读取公开数据、转换字段并缓存，便于控制格式、错误处理与演示稳定性。HKMA 接入为 P1/P2，不是 MVP 依赖；API 不可用时回退本地缓存，核心演示永不失败。

## 2. 数据来源（两层）

| 数据层 | 来源 | 用途 | 约束 |
| --- | --- | --- | --- |
| **Public Intelligence**（真实） | HKMA Scam Alert API（title/link/date）；HKMA Fraudulent Bank Scams API（issue_date/alleged_name/scam_type/pr_url/fraud_website_address） | 展示真实公开案例，提取假冒银行、钓鱼网站等类型；情报页展示 | 免注册、受 HKMA 条款约束；**不能识别某个 FPS 收款人是否骗子**；只在确定匹配时使用，不因「看起来相似」定性 |
| **Synthetic Scam Intelligence**（合成） | data/personas.json、recipients.json、scam_intel.json、scenarios.json、transactions.json | 驱动三条用户旅程与风险引擎测试 | 全部 `synthetic_demo_only` 标注；不对外称为真实客户数据、警方情报或 HKMA 案例 |

已有快照（2026-12-30 抓取）：`data/hkma/hkma_scam_alerts_en.json`（100 条）、`data/hkma/fraudulent_bank_scams_en.json`（33 条子集，含假冒 Carousell 集群）。

**Scameter 边界**：警方 Scameter 支持公众查询，但无公开的第三方 API 文档 → 不能假设可把 FPS 收款账户传给官方 API 取实时分数。我们只用本地合成指标库模拟该能力，UI 明确标注。

## 3. 隐私设计

- **Privacy-preserving context processing**：原型在把付款相关上下文传给后端之前完成结构化信号提取与脱敏；演示后端不存储原始对话。
- 前端把聊天转为 `conversation_signals` 布尔信号（可选 `matched_intel_ids`）；原始文本不出前端。
- 后端无原始聊天字段、无落盘、日志只含结构化信号。
- 缺失聊天 ≠ 安全（响应带 `signals_missing=true`）。
- P2 提案：如需 HKMA 实体比对，前端只传提取的实体 token（`mentioned_entities`），不传全文。

## 4. 风险引擎

- **确定性规则**（PRODUCT_REQUIREMENTS.md §4）：可复现、可测试、可解释；不用 LLM 决定冻结/放行。
- 每维度设上限（30/25/20/15/10），防重复计算与单一因素误报。
- 三条硬约束写进代码：单一 urgency 不得触发高风险；单一新收款人不得触发 Family Guard；缺聊天不等于安全。
- **交易级保护**：Family Guard 只保护单笔异常交易（`awaiting_family_approval`），不冻结账户；`high_value_threshold = max(5000, 5×typical)` 为可配置原型假设。

## 5. 技术栈

| 层 | 选择 | 理由 |
| --- | --- | --- |
| 后端 | Python + FastAPI（A 负责） | 自动 OpenAPI、Pydantic 校验即契约、确定性引擎易测 |
| 前端 | React + Next.js（B 负责） | 评委演示观感、组件化；只渲染后端结果 |
| 测试 | pytest + acceptance_scenarios.csv 驱动的场景测试 | 三主流程 + 两反例 + 状态机 409 用例 |
| 状态 | 内存 payment store（demo 级） | 重启清空；P2 加 /demo/reset |

## 6. 诚实性边界（对外表述规则）

- 仅模拟：无真实 FPS 支付、托管、撤销或家庭通知；响应带 `is_real_money: false` 与 disclaimer。
- 不声称检测准确率/检出率；不使用无依据比例（如「95%」）。
- 不声称连接警方 Scameter API 或任何实时诈骗评分服务。
- Bob 的使用边界见 bob_task.md：先审查（Prompt 1/2），后端出来后再做契约一致性 QA（Prompt 3/4）。
