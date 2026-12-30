# Theme 1 — 团队协作项目

> 状态：**待初始化到 GitHub 私有仓库**（当前为本地暂存脚手架，尚未推送）
> 负责人：@Hans938（仓库所有者）

## 项目定位

按 Theme 1 方向推进的团队协作仓库，用于集中管理：

1. **C 的工作成果**（今天 2026-12-30 与明天 2026-12-31 的任务产出，完成后放入本仓库）
2. **API Contract**（接口契约文档与对应的对接实现）
3. **三人分工的整合与 one-pager 细化材料**

## 访问权限（所有者审批制）

- 仓库为 **Private（私有）**，任何队友默认无法访问。
- 只有仓库所有者 @Hans938 可以邀请队友成为 Collaborator；未经授权不得共享、fork 或公开。
- `.github/CODEOWNERS` 规定所有文件的变更需 @Hans938 审核。
- 详见 [docs/ACCESS_POLICY.md](docs/ACCESS_POLICY.md)。

## 目录结构

```text
theme1-project/
├── README.md                       # 项目说明与准入规则
├── contracts/                      # API Contract 源文件（待补充）
├── docs/
│   ├── API_CONTRACT.md             # 接口契约整理（待补充）
│   ├── ACCESS_POLICY.md            # 权限与共享规则
│   ├── TEAM_PLAN.md                # 三人分工与每日安排（Theme 1）
│   └── C_TASKS.md                  # C 今天 / 明天的任务清单与产出登记
├── src/                            # 代码产出（C 的任务完成后放入）
└── .github/
    ├── CODEOWNERS                  # 全仓库需所有者审核
    └── PULL_REQUEST_TEMPLATE.md    # PR 模板
```

## 任务看板

- GitHub Projects 看板：https://github.com/users/Hans938/projects/1/views/1?system_template=team_planning
- 可导入的待办清单：[docs/backlog-import.csv](docs/backlog-import.csv)（Projects → Add item → Import from CSV）

## 待补充材料（阻塞项）

- [ ] C 的工作内容与 API Contract 原文（ChatGPT 分享链接中的上传文件未能加载，工作区与现有仓库中也未找到）
- [ ] 队友的 GitHub 用户名（由所有者审批后邀请）
- [ ] 私有代码仓库（当前脚手架暂存在 `Hans938/claude-code` 的 `arena/c46d83f0-claude-code` 分支，该仓库为 Public，不满足仅所有者授权共享的要求）

补齐后即可把 C 今天与明天的任务产出提交到对应目录，并按权限规则共享给队友。
