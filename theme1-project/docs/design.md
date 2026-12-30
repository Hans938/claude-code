# FinFlow — design.md（v0.1）

> 按比赛 `/bob-architect` 规范：只定会影响他人分工的决策；复用 requirements.md 的规则 ID；
> 每个任务给出检查与预期结果，含一个失败用例。

## 已定方案（今天）

```
浏览器 demo/index.html ──POST /api/v1/risk/assess──▶ FastAPI backend/main.py
        ▲ 零构建静态页（同源挂载 /）                      └─ risk_engine.py
                                                        └─ hkma_client.py（数据层）
                                                             ├─ data/hkma_scam_alerts_en.json   真实 HKMA 快照（100 条）
                                                             ├─ data/synthetic_watchlist.json   合成指标库
                                                             └─ data/known_recipients.json      合成白名单
```

- **前后端接口唯一来源**：`docs/API_CONTRACT.md` + `contracts/api-contract.schema.json`；两条实现各自独立，互不读对方代码。
- **谁拥有数据**：风险评估状态由后端计算（无库、无持久化，纯函数）；警示数据快照随仓库分发，`HKMA_LIVE=1` 时在线刷新，失败回退快照（演示永不中断）。
- **校验**：字段级校验在前后端各做一次；后端是权威（前端只做提示）。
- **错误路径**：后端统一 400 信封（R6）→ 前端 `showErr()` 展示；网络失败 → R8。

## 接口

- `POST /api/v1/risk/assess`：契约 v0.1（见 docs/API_CONTRACT.md）
- `GET /api/v1/health`：`{status, service, api_version}`
- `GET /api/v1/data/scam-alerts`：数据源状态 + 最新官方警示（演示页面板）

## 演示打分桩（T2，待 C 替换真实模型）

基分 marketplace=30；指标库命中 +40（合成）；未知收款人 +22；催促词 +16；
聊天实体命中 HKMA 官方警示 +14；未知收款人且金额 ≥5000 再 +12；封顶 100。
因素按权重降序输出。**验收样例**：30+22+16 = 68 → MEDIUM → 与 C 样例逐字段一致（测试锁定）。

## 分层摩擦（R11，前端实现）

- LOW → 一键确认（按钮注明无需额外确认）
- MEDIUM → 默认选中推荐 + 确认
- HIGH / CRITICAL → 按钮禁用，须勾选「我已了解风险」
- R12：停用词（bank/website 等通用词）不触发官方警示因素，测试锁定

## 演示打分桩（T2，待 C 替换真实模型）

基分 marketplace=30；未知收款人 +22；催促词 +16；未知收款人且金额 ≥5000 再 +12；封顶 100。
**验收样例**：30+22+16 = 68 → MEDIUM → 与 C 的样例逐字段一致（测试锁定）。

## 构建任务

| ID | 服务的规则 | 内容 | 检查（预期结果） |
| --- | --- | --- | --- |
| B1 | R1 R6 | FastAPI 端点 + 统一 400 信封 | `pytest tests/test_api.py`：验收样例逐字段一致；非法字段返回 INVALID_REQUEST |
| B2 | R2 R3 R4 R5 | risk_engine 演示桩 | 同上测试锁定 68/MEDIUM、因素顺序、recommended ∈ options |
| B3 | R1 R5 R6 R7 R8 | demo/index.html 零构建页 | 浏览器打开 → 预填样例一键出结果；确认选择显示确认文案 |
| B4 | 全部 | QA 证据 | review-notes.md 记录输入/预期/观察 |

## 失败用例（B1/B3 共用）

`amount=-5` → HTTP 400 `{"error":{"code":"INVALID_REQUEST","details":[{"field":"amount",…}]}}`；页面红条展示该信息，且此前成功结果被替换。
