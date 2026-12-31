# FPS Shield

> **Contextual Risk Assessment + Proportional Payment Protection**
> Simulation-only banking anti-scam prototype · Bob-a-Thon HK 2026 · Theme 1（NexGen of Banking）
> 团队：A（Backend）· B（Frontend）· C（产品/契约/数据/整合）· @Hans938（Owner）

## 这是什么

FPS Shield 在付款那一刻评估上下文风险，按风险等级提供**成比例**的保护：

| 风险 | 旅程 | 用户看到 |
| --- | --- | --- |
| 0–34 | **Silent Pass** | 静默通过，无弹窗无打扰 |
| 35–75 | **Flexible Protection** | 可解释的风险原因 + 三选一：24h Micro-Escrow / 15-min Reversible Window / Cancel |
| 76–100 | **Family Guard** | 交易级保护：高额付款待家庭共同确认（`awaiting_family_approval`），**不冻结账户**——同一用户的 HKD 120 杂货照常支付 |

## 当前状态（2026-12-30，C 线 Day 1 完成）

| 模块 | 状态 |
| --- | --- |
| docs/（PRD、API Contract v0.2、架构决策、计划、集成日志） | ✅ 已完成 |
| data/（personas、recipients、scam_intel、scenarios、transactions + 两个 HKMA 官方快照） | ✅ 已完成 |
| tests/acceptance_scenarios.csv（三主流程 + 两反例） | ✅ 已完成 |
| Bob 审查（Prompt 1 & 2） | ✅ 已执行 → docs/BOB_REVIEW_PROMPT1_2.md（7 个开放问题待 C 确认） |
| backend/（A 按契约 v0.2 实现） | ⏳ 计划 12/31–1/3；v0.1 参考实现见 `../theme1-project/backend/` |
| frontend/（B 的 Next.js） | ⏳ 计划 12/31–1/3 |

## 目录结构

```plaintext
fps-shield/
├── frontend/            # B：React/Next.js（待建）
├── backend/             # A：FastAPI（待建；契约唯一来源 docs/API_CONTRACT.md）
├── data/
│   ├── personas.json    # 三个 demo persona（基线：典型金额/活跃时段/日频次）
│   ├── recipients.json  # 收款人（含 synthetic_risk_match 标记）
│   ├── scam_intel.json  # 合成诈骗指标（synthetic_demo_only）
│   ├── scenarios.json   # 三条演示场景（含 context 与 matched_intel_ids）
│   ├── transactions.json# 合成历史交易（支撑行为基线）
│   └── hkma/            # 真实官方数据快照（100 + 33 条，2026-12-30）
├── docs/                # PRODUCT_REQUIREMENTS / API_CONTRACT / ARCHITECTURE_DECISIONS / UPDATED_PLAN / INTEGRATION_LOG / BOB_REVIEW_PROMPT1_2
├── tests/acceptance_scenarios.csv
├── README.md · PROJECT_SUMMARY.md · bob_task.md
```

## 快速开始（A/B 的骨架完成后此节更新）

```bash
# 后端（A 实现后）
cd backend && pip install -r requirements.txt && uvicorn main:app --reload --port 8000
# 前端（B 实现后）
cd frontend && npm install && npm run dev
# 测试（验收场景驱动）
cd backend && pytest
```

当前可用参考：`../theme1-project/backend/`（v0.1 契约的 FastAPI 参考实现 + 零构建演示页，含 19 项测试；**契约以 fps-shield v0.2 为准**）。

## Demo 限制（诚实性）

- 仅模拟：无真实 FPS 支付、托管、撤销或家庭通知；`is_real_money: false`。
- 合成数据全部标注 `synthetic_demo_only`；不声称连接警方 Scameter API。
- HKMA 数据为官方公开警示（免注册 API 快照），仅用于展示与确定匹配，**不能识别某 FPS 收款人是否骗子**。
- 不声称任何检测准确率；文档与演示遵守 docs/PRODUCT_REQUIREMENTS.md §8 的表述规则。

## 权限

私有仓库（待推送 `Bob_Hans_FinFlow`）；仅 @Hans938 邀请协作者；变更经 CODEOWNERS 审核。见 `../theme1-project/docs/ACCESS_POLICY.md`。
