# FPS Shield · One-Pager（Theme 1: NexGen of Banking）— v0.3

> 2026-12-30：按 C 的两处修正更新表述（§诚实性）；产品定义升级为 Contextual Risk Assessment + Proportional Payment Protection。

## 用户要做的决定（先回答这个）

付款那一刻，用户必须决定：**这笔钱直接转，还是用保护方式转？**
FPS Shield 把这个模糊的决定变成一次可解释、成比例的选择：**静默通过 / 24h Micro-Escrow / 15-min Reversible Window / Cancel / 家庭共同确认**。

## 目标用户

C2C 市场买家与家庭用户——学生在二手平台被陌生卖家催促付订金；家人被冒充权威的电话要求「保密并马上转账」。

## 三个核心问题 → 三条旅程

| # | 核心问题 | FPS Shield 的答案 | Demo 验收 |
| --- | --- | --- | --- |
| 1 | **上下文缺失**：银行只看得到转账信息，看不到 WhatsApp/SMS/平台上的诱导 | 融合对话信号（脱敏后的结构化布尔）、收款人历史与行为基线；展示 HKMA 官方警示真实案例 | 聊天模拟器 → 风险原因带分值逐条展示 |
| 2 | **误报与体验冲突** | 分层：0–34 静默通过（无弹窗）；35–75 三选一保护；单一信号永不触发高风险 | 正常付款直接完成；可疑付款给出原因与选择 |
| 3 | **转账后保护不足** | 交易级保护：托管（确认收货放款）/ 可撤销窗口 / 家庭共同确认——**保护交易，不冻结账户** | HKD 18,800 待家庭确认的同时，HKD 120 杂货照常支付 |

## 数据方案（真实公开警示 + 本地合成）

- **真实**：HKMA 两个官方公开 API（Scam Alert 100 条快照；Fraudulent Bank Scams 33 条快照，含假冒 Carousell 集群）——展示真实公开案例与原文链接；由后端导入/缓存，前端不直连
- **合成**：personas / recipients / scam_intel / scenarios / transactions（全部 `synthetic_demo_only` 标注）
- **边界**：无公开 Scameter API（不声称连接警方数据）；FPS/托管/撤销/家庭通知全部模拟；APIX 仅可选拓展

## 确定性风险引擎（可解释、可复现）

5 维度 13 条规则 + 维度上限（对话 30 / 收款人 25 / 金额 20 / 行为 15 / 情报 10）+ 三条反误报硬约束。
演示目标分数当场可验算：Silent 0 · Flexible 48 · Family 90（每条因素带 code/label/points/source）。

## 隐私（修正后口径）

**Privacy-preserving context processing**：原型演示在传输付款相关上下文到后端之前完成结构化信号提取与脱敏；演示后端不存储原始对话历史。

## 诚实性（修正后口径）

- Designed to keep routine, low-risk transfers uninterrupted through contextual and personalized risk assessment.（替代无数据支撑的「95%」表述）
- 不声称检测准确率/检出率；不声称连接 Scameter 或实时诈骗评分服务；合成数据始终标注。

## 可验证的结果（评委演示脚本）

1. GET /scenarios 三条旅程一键加载（fixture 驱动）
2. Silent：320 给好友 → 直接完成，零打扰
3. Flexible：2800 Carousell 订金 → 48 分、5 条原因、三选一 → 选托管 → `awaiting_user_choice → held_in_simulation`
4. Family：18800 冒充权威 → 90 分 → `awaiting_family_approval` → 模拟家庭确认；随后 120 杂货照常完成
5. 反例：单一 urgency（4 分）/ 单一新收款人（12 分）→ 均静默通过
6. 状态机约束：非法迁移 → HTTP 409 INVALID_STATE_TRANSITION
7. `pytest`：验收 CSV（三主流程 + 两反例）+ 边界/cap/409 用例

## 最冒险的假设（待用户访谈）

用户愿意在付款前接受一次成比例的干预。验证问题：「上次你给陌生人转账前，有没有犹豫过？你当时做了什么？」
