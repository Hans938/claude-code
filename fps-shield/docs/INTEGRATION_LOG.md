# FPS Shield — INTEGRATION_LOG.md（C7）

> 每日记录 A/B 接口差异和问题；返工有依据。最新在前。

## 2026-12-30 · C 线 Day 1 落库 + 审查执行

**完成**
- C Day 1 全部交付物入库 `fps-shield/`：PRD、API Contract v0.2、架构决策、执行计划、5 个数据 JSON、验收 CSV、README、PROJECT_SUMMARY、bob_task.md。
- 新增 HKMA 官方快照：`data/hkma/fraudulent_bank_scams_en.json`（33 条子集，含假冒 Carousell 集群）+ 既有 `hkma_scam_alerts_en.json`（100 条）。
- 以审查者身份执行 Prompt 1 & 2 → `docs/BOB_REVIEW_PROMPT1_2.md`：三条旅程验算 0/48/90 全部自洽；7 个开放问题（OQ-1~7）待 C 确认。

**已实施的对齐修改（待 C 追认）**
- `data/scenarios.json`：补 `context`（hour_local / transaction_count_24h）与 `matched_intel_ids`（family=syn_003）与 `expected_score`（0/48/90，仅测试用）——否则引擎无法复现 C 的目标分数。
- 新增 `data/transactions.json`（合成基线历史，C 结构清单中有、内容未给，按 personas 生成）。

**记录在案的接口差异/风险（详见 BOB_REVIEW）**
1. `assessment_id` vs `payment_id` 断链（OQ-1）—— 契约已加 `payment_id` 提案。
2. Family Guard 80 vs 90：watchlist +10 口径（OQ-2）。
3. `conversation_signals` 缺失语义（OQ-3）。
4. 行为信号阈值定义（OQ-4）—— PRD §5 已给提案值。
5. risk≥76 & <500 静默完成的漏报缺口（OQ-5）。
6. HKMA 实体比对与隐私设计的适配（OQ-6，P2）。
7. 情报匹配方案 A（显式 matched_intel_ids）已采用，方案 B 会使 flex=58 与 C 的 48 冲突（OQ-7）。

**v0.1 → v0.2 迁移提示**：旧契约（chat_message/risk_level/CRITICAL 等）映射表见 API_CONTRACT.md §8；`theme1-project/` 保留为 v0.1 参考实现（19 项测试），A 重写后归档。

## 2026-12-30 · 项目更名与结构

- 产品由 FinFlow 更名 **FPS Shield**；权威目录结构按 C 建议：`fps-shield/{frontend,backend,data,docs,tests}`。
- `theme1-project/`（FinFlow，v0.1）保留：backend 参考实现 + demo 页 + HKMA scam-alert 集成 + one-pager v0.2。
- 部署阻塞未变：`Bob_Hans_FinFlow` 仓库推送仍需 Arena GitHub 授权（403）。

## 2026-12-30 · v0.1 参考实现（历史）

- FastAPI 参考实现按 C v0.1 契约完成：验收样例逐字段一致（68/MEDIUM），19 项契约测试通过。
- HKMA Scam Alert 快照接入引擎（真实数据因素 + 停用词防误报）；数据源状态端点 `/api/v1/data/scam-alerts`。
- 演示页含分层摩擦与转账后保护说明（对应 v0.2 的 R11/R13/R14 雏形）。
