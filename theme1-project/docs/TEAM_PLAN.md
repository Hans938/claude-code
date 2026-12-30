# 三人分工（Theme 1 · Bob-a-Thon BMAD 工作流）

> 两人主要负责代码和 coding，一人负责整合和 one-pager 优化细化。
> 建议直接使用仓库内 `.bob/skills/` 的四角色：`/bob-pm` → `/bob-architect` → `/bob-dev` → `/bob-qa`，产物落在 docs/。

| 成员 | 角色 | 负责 | 每日产出 |
| --- | --- | --- | --- |
| C（coding） | Dev/契约 | API Contract、后端契约实现、风险模型 | backend/、contracts/、docs/API_CONTRACT.md |
| coding 成员 2 | Dev | 前端/演示页对接契约、QA 复测 | demo/ 或 frontend/、review-notes.md |
| 整合负责人 | PM/整合 | 整合两路代码、one-pager 优化细化、Theme 1 提交材料 | docs/ONE_PAGER.md、docs/requirements.md |
| @Hans938 | Owner | 权限审批、最终审核、提交 | 全仓库 review |

## 每日节奏

- 早上：对齐当天任务（看板 docs/backlog-import.csv → GitHub Projects）
- 中间：coding 组各自实现，改契约先改文档；整合负责人同步 one-pager
- 收工：更新 docs/C_TASKS.md 状态与验收对照；QA 记录 review-notes.md

## 今天（12-30）收工清单

- [ ] C 确认 docs/API_CONTRACT.md 的 6 个对齐决策点
- [ ] 三人确认 docs/TECH_STACK.md
- [ ] FinFlow 仓库推送完成（当前阻塞：Arena 授权）
- [ ] Theme 1 在 dashboard.ibmkh.tech 提交
