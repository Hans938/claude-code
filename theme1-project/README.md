# FinFlow · 付款风险助手 — Bob-a-Thon Theme 1（NexGen of Banking）

> ⚠️ **2026-12-30 起项目升级为 FPS Shield**（C 线 Day 1 权威方案）：产品定义、契约 v0.2、数据文件与执行计划已迁移至 **[`fps-shield/`](../fps-shield/README.md)** —— A/B 请以 `fps-shield/docs/API_CONTRACT.md` 为唯一契约来源。
> 本目录保留为 **v0.1 参考实现**（FastAPI + 演示页 + HKMA 快照接入，19 项测试），供迁移对照，不再演进。

> 用户在付款那一刻要做的决定：**这笔钱直接转，还是用保护方式转？**
> 团队：3 人（2 coding + 1 整合/one-pager） · 仓库所有者：@Hans938 · 契约负责人：C
> 状态：脚手架 + 契约 v0.1 完成；**推送至 `Bob_Hans_FinFlow` 待授权**

## 快速开始（三人今天都能跑）

```bash
# 1) 后端 + 演示页（一条命令）
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 2) 浏览器打开 http://localhost:8000 —— 演示页已预填 C 的验收样例
# 3) 契约测试（19 项）
pip install -r requirements-dev.txt
PYTHONPATH=. pytest tests/ -q     # 19 passed
```

## 仓库结构

```text
├── README.md                        # 本文件
├── backend/                         # FastAPI 实现（契约 v0.1 参考实现）
│   ├── main.py                      # 端点 + 统一错误信封
│   ├── risk_engine.py               # 演示打分桩（C 明天替换真实模型）
│   ├── hkma_client.py               # 数据层：HKMA 真实警示快照 + 合成指标库
│   ├── data/                        # hkma_scam_alerts_en.json（真实快照 100 条）+ 合成数据
│   ├── requirements*.txt
│   └── tests/test_api.py            # 19 项契约测试（验收样例逐字段锁定）
├── demo/index.html                  # 零构建演示页（用户决策点交互）
├── contracts/api-contract.schema.json   # JSON Schema（机器可读契约）
├── docs/
│   ├── API_CONTRACT.md              # ★ C 今天任务：契约 v0.1
│   ├── requirements.md              # /bob-pm 产出：R1–R8
│   ├── design.md                    # /bob-architect 产出：B1–B4
│   ├── ONE_PAGER.md                 # Theme 1 提交材料（草案）
│   ├── TECH_STACK.md                # 技术栈提案（今天需确认）
│   ├── C_TASKS.md                   # C 今天/明天任务与验收对照
│   ├── TEAM_PLAN.md                 # 三人分工
│   ├── ACCESS_POLICY.md             # 仓库权限规则
│   └── backlog-import.csv           # 看板导入（GitHub Projects）
└── .bob/skills/                     # 比赛 BMAD 四角色 skill（/bob-pm 等）
```

## 访问权限（所有者审批制）

- 目标仓库 `Hans938/Bob_Hans_FinFlow`：**Private**，仅 @Hans938 邀请队友后可访问，详见 docs/ACCESS_POLICY.md
- `.github/CODEOWNERS`：所有变更需 @Hans938 审核

## 今日验收（12-30）

| 标准 | 状态 |
| --- | --- |
| 三人都能运行开发环境 | ✅ 一条命令 + 演示页零构建 |
| GitHub Repository 可以正常使用 | ⚠️ Arena 授权未覆盖 FinFlow，待授权/手动上传 |
| 前后端技术栈确定 | ✅ 提案见 docs/TECH_STACK.md（待三人确认） |
| API 格式统一 | ✅ 契约 v0.1 + Schema + 19 项测试，验收样例逐字段一致 |
| Theme 1 已提交 | ✅ 材料就绪 docs/ONE_PAGER.md（提交动作在 dashboard 由你执行） |
