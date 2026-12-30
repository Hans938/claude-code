# 技术栈决策（今天需三人确认）

> 验收标准要求「前后端技术栈确定」。以下为提案，确认后划掉「待确认」。

## 提案

| 层 | 选择 | 理由 | 成本 |
| --- | --- | --- | --- |
| 后端 | **Python 3.11 + FastAPI + uvicorn** | 契约示例是 JSON；自动 OpenAPI 文档；Pydantic 校验即契约；三人中最易上手 | 需 pip install |
| 前端（今天） | **零构建静态页 `demo/index.html`**（原生 HTML/JS，由后端同源挂载） | 一条命令跑通全栈，三人今天必能运行 | 明天迁移 React 需半天 |
| 前端（明天可选） | React + Vite（待 C / coding 组确认） | 组件化、评委演示观感 | 多一层构建 |
| 测试 | pytest + httpx（契约测试 13 项） | 验收样例锁定为回归测试 | — |
| 打分引擎 | 纯函数演示桩（risk_engine.py） | 今天无数据库依赖；C 明天替换真实模型，契约字段不变 | — |

## 运行方式（今天，一条命令）

```bash
# 后端 + 演示页
cd backend && pip install -r requirements.txt && uvicorn main:app --reload --port 8000
# 测试
cd backend && pip install -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -q
```

浏览器打开 http://localhost:8000 → 演示页。

## 已定约束

- 前后端唯一接口来源：docs/API_CONTRACT.md v0.1 + contracts/api-contract.schema.json
- CORS 开发期放开（allow_origins=["*"]）；上生产/评审前收敛
- 相对路径调用 API（`fetch('/api/v1/...')`），便于同源部署与反代
- 无数据库、无持久化：今天全部状态在请求内计算

## 数据源策略（团队 2026-12-30 定：真实公开警示 + 本地合成 + 模拟查询）

| 数据源 | 现状 | 本项目用法 | 风险控制 |
| --- | --- | --- | --- |
| **HKMA Scam Alert API**（api.hkma.gov.hk/public/scam-alert） | 公开 JSON API，免注册，字段 title/link/date | **真实接入**：快照 100 条（2026-12-30）+ `HKMA_LIVE=1` 在线刷新，聊天实体比对官方警示标题 | 沙盒出网受限→快照兜底，演示永不中断 |
| **香港警方 Scameter**（cyberdefender.hk） | 无公开查询 API | **本地合成** Scameter 式指标库（收款人/电话/网址），UI 明确标注 SYNTHETIC | 不声称连接警方数据库 |
| **HK FPS** | 24/7 支付基础设施，非开放支付 API | **只模拟**付款、拦截、保护状态（托管/可逆清算），不发起真实转账 | 无真实资金流 |
| **APIX Sandbox**（apix.com.hk） | 需注册 TSP 账户 | **可选拓展**，不阻塞 MVP | 短周期不依赖注册流程 |

数据文件：`backend/data/hkma_scam_alerts_en.json`（真实快照）、`synthetic_watchlist.json`、`known_recipients.json`（合成）；数据访问层 `backend/hkma_client.py`。
