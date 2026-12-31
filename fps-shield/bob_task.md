# FPS Shield — Bob Evidence Log（C8）

> 用途：追踪 IBM Bob 的建议与团队决策（评分项：Effective Use of Bob）。
> 使用方式：在 IBM Bob 新开会话，附上下列文件，粘贴对应 Prompt；把关键输出摘录回本表。
> 约束（全部 Prompt 共享）：不发明真实 FPS/银行 API 能力；不声称连接 Scameter API；合成数据保持标注；不重写 A/B 实现文件；先呈现发现再做修改。

## 涉及文件（路径保持一致）

```plaintext
docs/PRODUCT_REQUIREMENTS.md
docs/API_CONTRACT.md
docs/ARCHITECTURE_DECISIONS.md
data/personas.json
data/recipients.json
data/scam_intel.json
data/scenarios.json
tests/acceptance_scenarios.csv
```

## Prompt 1 — 产品逻辑审查（现在执行）

```text
You are the Senior Product Architect and Integration Engineer
for FPS Shield, a simulation-only banking anti-scam prototype.

Please inspect the following files:
1. docs/PRODUCT_REQUIREMENTS.md
2. docs/API_CONTRACT.md
3. docs/ARCHITECTURE_DECISIONS.md
4. data/personas.json
5. data/recipients.json
6. data/scam_intel.json
7. data/scenarios.json
8. tests/acceptance_scenarios.csv

Your tasks:
1. Identify contradictions between product requirements, risk-scoring rules, scenarios and API contract.
2. Check whether the three user journeys can work end-to-end: Silent Pass / Flexible Protection / Family Guard.
3. Identify false-positive and false-negative risks.
4. Check whether one generic urgency signal or one new payee could incorrectly trigger Family Guard.
5. Check whether Family Guard can hold a high-value payment without blocking an unrelated HKD 120 grocery payment.
6. Review the privacy design: raw chat data must not be stored or logged.
7. Identify any implementation dependencies that could delay the MVP.

Constraints:
- Do not invent real FPS or banking API capabilities.
- Do not claim access to a live Scameter API.
- Synthetic data must remain clearly labelled.
- Do not rewrite frontend or backend implementation files.
- Do not make changes before presenting your findings.

Output:
A. Critical issues
B. Recommended changes
C. Missing test cases
D. Integration risks
E. Final recommendations ranked by priority.
```

## Prompt 2 — 数据与评分验证（现在执行）

```text
Act as a Fraud Risk Model Reviewer for FPS Shield.

Inspect: data/personas.json, data/recipients.json, data/scam_intel.json,
data/scenarios.json, docs/PRODUCT_REQUIREMENTS.md

Required checks:
1. Silent Pass must remain low-risk.
2. A first-time recipient alone must not trigger Family Guard.
3. Generic urgency alone must not trigger Family Guard.
4. Payment-before-delivery and off-platform pressure should create moderate contextual risk.
5. Authority impersonation, secrecy and an anomalous high-value payment should create high risk.
6. A missing conversation context must not be treated as positive evidence of fraud.
7. User age must never directly increase the risk score.
8. All synthetic intelligence matches must have an explicit provenance label.

For each scenario, calculate the risk score step by step.
Identify any duplicated scoring factors.
Do not fabricate model accuracy or detection rates.

Return:
- Scoring table
- Scenario-by-scenario calculation
- False-positive cases
- False-negative cases
- Additional pytest cases
- Recommended changes to the data files
```

## Prompt 3 — 契约一致性 QA（等 A 的后端出来之后）

```text
You are the QA and API Contract Engineer for FPS Shield.

Inspect: docs/API_CONTRACT.md, api/openapi.yaml, backend/main.py,
backend/risk_engine.py, backend/escrow_service.py, backend/family_guard.py

Compare the real FastAPI implementation against the agreed API contract.
Do not rewrite production code.

Please create automated pytest contract tests covering:
1. Risk assessment response schema.
2. Score boundaries: 34/35 and 75/76.
3. Generic urgency alone cannot trigger high risk.
4. New payee alone cannot trigger Family Guard.
5. Invalid protection action.
6. Invalid payment state transition returns HTTP 409.
7. Micro-Escrow state transition.
8. Reversible Window state transition.
9. Family Guard state transition.
10. Family Guard does not block a separate HKD 120 payment.

Report the exact test command and actual output.
Never claim tests passed if you did not execute them.
```

## Prompt 4 — 前后端集成 QA（等 A、B 接通之后）

```text
Act as the Integration QA Engineer.

Inspect the frontend API client and backend FastAPI routes.
Compare all request and response fields against: docs/API_CONTRACT.md

Focus on:
- Field name mismatches
- Incorrect response handling
- CORS and API connection issues
- Loading states
- Error states
- Invalid user input
- Payment state synchronization
- Scenario switching

Do not replace either frontend or backend architecture.
Recommend the smallest possible code changes.
Then provide an end-to-end test report for all three FPS Shield scenarios.
Include exact test commands and actual results.
```

## 执行日志

| # | Prompt | 执行者 | 日期 | 结果摘要 | 采纳的修改 |
| --- | --- | --- | --- | --- | --- |
| 1 | Prompt 1 | Arena Agent（代 Bob 审查位） | 2026-12-30 | 6 项 Critical / 5 项建议 / 8+ 缺失测试 / 5 项集成风险 / 5 条优先级建议 | 7 个 OQ 列入 PRD §9；契约补 payment_id；scenarios.json 补 context+matched_intel_ids |
| 2 | Prompt 2 | Arena Agent（代 Bob 审查位） | 2026-12-30 | 0/48/90 全部验算自洽；FN-1（<500 静默）为最关键漏报缺口；年龄结构上不可影响分数 | 行为阈值提案（OQ-4）；OQ-2/5/7 待 C 决策；pytest 清单 14 条 |
| 3 | Prompt 3 | ⏳ 待 A 后端 | 1/2 后 | — | — |
| 4 | Prompt 4 | ⏳ 待 A+B 接通 | 1/3 后 | — | — |

> 注：Prompt 1/2 由 Arena Agent 以独立审查者身份先行执行（结果见 docs/BOB_REVIEW_PROMPT1_2.md），供 C 在 IBM Bob 中复跑对照；复跑差异记入本表。
