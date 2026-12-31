# C 的任务与产出登记

> ⚠️ **C 线 Day 1（FPS Shield）交付已落库 `fps-shield/`**：C1–C8 全部完成 + Prompt 1/2 审查已执行（见 `fps-shield/docs/BOB_REVIEW_PROMPT1_2.md`，7 个开放问题待 C 确认）。下表保留 v0.1 阶段记录。

> 规则：C 今天（2026-12-30）和明天（2026-12-31）的任务完成后，产出统一放入本仓库，代码放 `backend/`、`frontend/`，契约放 `contracts/`，说明放 `docs/`。

## 今天 — 2026-12-30（验收标准：见下）

| 编号 | 任务 | 状态 | 产出路径 |
| --- | --- | --- | --- |
| C-1 | **API Contract**（前后端统一数据格式） | 初稿完成，**待 C 确认 6 个对齐决策点** | docs/API_CONTRACT.md + contracts/api-contract.schema.json |
| C-2 | 后端参考实现（按契约） | 完成待验收 | backend/main.py, backend/risk_engine.py |
| C-3 | 三人开发环境可运行 | 完成（一条命令，见 docs/TECH_STACK.md） | backend/requirements.txt |
| C-4 | Theme 1 提交材料 | one-pager v0.2 完成（含三个核心问题） | docs/ONE_PAGER.md |
| C-9 | 数据层：HKMA 真实警示快照 + 合成指标库接入引擎 | 完成（19 项测试全过，契约样例不变） | backend/hkma_client.py, backend/data/, tests/test_api.py |

**当天验收标准对照**

- [x] 三个人都能运行自己的开发环境（后端一条命令 + 演示页同源，无需前端构建）
- [ ] GitHub Repository 可以正常使用 —— **阻塞：`Bob_Hans_FinFlow` 的 Arena 授权未覆盖，无法推送**（脚手架在 `claude-code` 分支 + `finflow-handoff.zip` 手动上传兜底）
- [x] 前后端技术栈确定（提案已写明，待三人确认 → docs/TECH_STACK.md）
- [x] API 格式统一（契约 v0.1 + JSON Schema + 19 项契约测试，验收样例逐字段一致）
- [ ] Theme 1 已提交（one-pager v0.2 就绪；提交动作需在 dashboard.ibmkh.tech 由你执行）

## 明天 — 2026-12-31（初拟，待 C 确认）

| 编号 | 任务 | 状态 |
| --- | --- | --- |
| C-5 | 契约定稿 v1.0（吸收今天对齐结果） | 待开始 |
| C-6 | 演示桩替换为真实风险模型（契约字段不变） | 待开始 |
| C-7 | 前端按契约定稿对接（React+Vite 或继续零构建） | 待开始 |
| C-8 | demo 数据集与评委演示脚本排练 | 待开始 |

## 提交要求

- 提交信息注明任务编号（如 `feat(C-2): risk engine stub`）
- 改契约先改 docs/API_CONTRACT.md + schema，PR 由 @Hans938 审核
