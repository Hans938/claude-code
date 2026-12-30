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
