# FPS Shield — UPDATED_PLAN.md（执行计划，C 线 Day 1 调整版）

> 目标：1 月 3 日前完成三条完整演示流程，而不是先做不影响演示的高级功能。
> 评分权重导向：Working Product/Usability 25 分 + Effective Use of Bob 25 分 + Engineering/Reproducibility 20 分 → 端到端旅程 + 测试 + 可复现 > 外部接口接入。

## 每日计划

| 日期 | A：Backend | B：Frontend | C：你负责的部分 | 当日结果 |
| --- | --- | --- | --- | --- |
| 12/31 | 确定风险计算函数和 FastAPI 结构 | 确定 Next.js 项目和 UI 框架 | 完成 PRD、数据、API Contract、Bob 审查 | 统一开发标准 |
| 1/1 | 完成评分引擎和模拟数据读取 | 完成 Dashboard、Chat Simulator、Payment Form | 建立 API 测试清单，检查接口字段 | 前后端骨架完成 |
| 1/2 | 完成 /risk/assess 和基线逻辑 | 连接 API 并显示评分、风险原因 | 执行 API Contract 审查，发现并记录字段冲突 | 三个场景都能计算风险 |
| 1/3 | 完成三种保护状态机 | 完成三条用户旅程 UI | 完成端到端测试、Demo 流程脚本 | MVP 完成 |
| 1/4 | 可选 HKMA API / MCP 接入 | Dashboard 美化 | 数据来源说明、Bob Evidence | 核心功能稳定 |
| 1/5 | pytest、异常处理 | UX、交互细节和加载状态 | 完整验收、Proposal 校对 | Release Candidate |
| 1/6 | 修复问题 | 修复问题 | One-page Proposal 正式提交，截止 23:59 | Proposal 完成 |
| 1/7 | Clean Install | Clean Install | README、PROJECT_SUMMARY、bob_task.md、ZIP 审核 | 可复现版本 |
| 1/8 | Code Freeze | Code Freeze | 最终压缩、秘密信息检查、Fresh-folder 测试 | Phase 1 ZIP 提交，截止 23:59 |

## 优先级与砍功能决策

| 功能 | 优先级 | 决策 |
| --- | --- | --- |
| 三个完整风险场景 | P0 | 必须完成 |
| 确定性风险引擎 | P0 | 必须完成 |
| 三种保护状态机 | P0 | 必须完成 |
| 模拟用户行为基线 | P0 | 必须完成 |
| 真实 HKMA 公开数据接入 | P2 | 有余力再做 |
| 自定义 MCP Server | P2 | 有余力再做 |
| LLM 实时聊天风险分析 | P2 | 暂不作为核心依赖 |
| 真实 FPS 或银行接口 | 不在 MVP 范围 | 不做 |
| 真实家庭成员通知 | 不在 MVP 范围 | 不做 |

## C 线 Day 1 已完成（本仓库落位）

| 任务 | 完成标准 | 落位 |
| --- | --- | --- |
| C1 产品需求文档 | 三场景、边界、验收条件明确 | docs/PRODUCT_REQUIREMENTS.md |
| C2 API Contract | A、B 使用相同字段 | docs/API_CONTRACT.md（v0.2） |
| C3 模拟数据 | 三种 persona 和 scenario 可读取 | data/*.json |
| C4 验收测试 | 三主流程 + 两反例 | tests/acceptance_scenarios.csv |
| C5 架构说明 | 数据来源、隐私和技术边界 | docs/ARCHITECTURE_DECISIONS.md |
| C6 项目 README | 新成员能看懂 | fps-shield/README.md |
| C7 Integration Log | 返工有依据 | docs/INTEGRATION_LOG.md |
| C8 Bob Evidence | 可追踪 | bob_task.md + docs/BOB_REVIEW_PROMPT1_2.md |

## One-Pager 两处修正（C 指出）

1. 「95% Routine Transfers」无真实数据支撑 → 改为：*Designed to keep routine, low-risk transfers uninterrupted through contextual and personalized risk assessment.*
2. 「On-device Redaction」不能声称完整设备端 NLP → 改为：*Privacy-preserving context processing: the prototype demonstrates structured signal extraction and redaction before transmitting payment-related context to the backend. Raw conversation history is not stored in the demo backend.*
