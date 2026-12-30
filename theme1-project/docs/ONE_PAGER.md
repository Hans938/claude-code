# FinFlow · One-Pager（Theme 1: NexGen of Banking）— 草案 v0.1

> 整合负责人按天细化本文档；今天先提交此版。

## 用户要做的决定（先回答这个）

**付款那一刻，用户必须决定：这笔钱直接转，还是用保护方式转？**
FinFlow 把这个模糊的决定变成一次可解释的选择：**直接转账 / 微托管 MICRO_ESCROW / 可逆清算 REVERSIBLE_CLEARING**。

## 目标用户

C2C 市场里的**买家**——典型场景：学生在二手平台看中一台手机，陌生卖家说「Please transfer now urgently」。
（扩展：卖家收高价值订单、任何向陌生人付款的场景）

## 痛点

转账界面只有金额和收款人，**没有任何风险信号**。催促话术 + 陌生收款人 → 转账后被拉黑或货不对板。
现在的办法：靠经验猜、问朋友、搜对方 ID——慢且不可靠。

## 功能需求（对应 requirements.md R1–R8）

1. 输入转账上下文：金额、收款人 ID、聊天记录、场景（marketplace）
2. 返回可解释的风险评估：risk_score 0–100、risk_level、风险因素（如 Unknown recipient、Urgent payment request）
3. 给出推荐保护动作与可选保护方式
4. 用户做出决定并得到确认——前后端统一契约 v0.1（docs/API_CONTRACT.md）

## 可验证的结果（给评委的演示脚本）

1. 打开演示页（预填 C 的验收样例：¥2000 / seller_001 /「Please transfer now urgently」/ marketplace）
2. 点击「评估风险」→ 显示 **68 / MEDIUM / 2 个风险因素 / 微托管←推荐**（与 C 的契约样例逐字段一致，13 项自动化契约测试锁定）
3. 选择保护方式并确认 → 显示决定记录
4. 把聊天改成「thanks, see you」→ 结果变 LOW / 直接转账——同一接口，两种决定
5. `pytest backend/tests/ -q` → 13 passed（当场可跑）

## 与 Theme 1 的关联

银行的下一代不只是「记录交易」，而是**在付款瞬间指导决定**：把风险信号和保护工具带到转账流程里，把「后悔的转账」变成「 informed 的选择」。

## 最冒险的假设（待用户访谈）

用户愿意在付款前多一步评估。验证问题：「上次你给陌生人转账前，有没有犹豫过？你当时做了什么？」
