"""FinFlow 风险引擎（演示桩，供 C 替换为真实模型）。

数据来源（用户已定的混合方案）：
  - 真实公开警示数据：HKMA Scam Alert 官方 API 快照 → 聊天实体匹配（hkma_client.match_hkma_alerts）
  - 本地合成数据：Scameter 式可疑指标库 / 已知收款人白名单（全标注 synthetic）
权重与阈值均为演示用提案，见 docs/design.md T2。
保证验收样例（docs/API_CONTRACT.md 例 1）输出与 C 的契约完全一致。
"""

from __future__ import annotations

from hkma_client import check_recipient_watchlist, load_known, match_hkma_alerts

# ── 提案枚举（待 C 确认）───────────────────────────────────────
SCENARIO_BASE_SCORE = {"marketplace": 30}          # 其他场景待定
URGENT_KEYWORDS = (
    "urgent", "urgently", "now", "immediately", "asap", "hurry",
    "快", "马上", "立即", "尽快", "急",
)
LARGE_AMOUNT_THRESHOLD = 5000

LEVEL_BANDS = ((40, "LOW"), (70, "MEDIUM"), (85, "HIGH"), (101, "CRITICAL"))

# 演示保护策略：MEDIUM → 先托管再清算；HIGH/CRITICAL → 只可逆清算；LOW → 直接转账
PROTECTION_POLICY = {
    "LOW": (["DIRECT_TRANSFER"], "DIRECT_TRANSFER"),
    "MEDIUM": (["MICRO_ESCROW", "REVERSIBLE_CLEARING"], "MICRO_ESCROW"),
    "HIGH": (["REVERSIBLE_CLEARING", "MICRO_ESCROW"], "REVERSIBLE_CLEARING"),
    "CRITICAL": (["REVERSIBLE_CLEARING"], "REVERSIBLE_CLEARING"),
}

# ── 风险因素权重（用于排序；顺序：影响大 → 影响小）──────────────
W_WATCHLIST = 40    # 收款人命中本地可疑指标库（合成）
W_UNKNOWN = 22      # 未知收款人
W_URGENT = 16       # 催促话术
W_HKMA = 14         # 聊天内容命中 HKMA 官方警示标题实体
W_LARGE = 12        # 大额 + 未知收款人

KNOWN_RECIPIENTS: set[str] = set(load_known())


def _level_for(score: int) -> str:
    for upper, level in LEVEL_BANDS:
        if score < upper:
            return level
    return "CRITICAL"


def assess(amount: float, recipient_id: str, chat_message: str | None,
           scenario: str) -> dict:
    """按 C 的契约返回 risk 评估结果（响应结构不变，只丰富 risk_factors）。"""
    if scenario not in SCENARIO_BASE_SCORE:
        raise ValueError(f"unsupported scenario: {scenario}")

    score = SCENARIO_BASE_SCORE[scenario]
    weighted: list[tuple[int, str]] = []

    watch_hit = check_recipient_watchlist(recipient_id)
    if watch_hit:
        score += W_WATCHLIST
        weighted.append((W_WATCHLIST,
                         f"Recipient flagged in local watchlist ({watch_hit['category']}, "
                         f"synthetic data via {watch_hit['channel']})"))

    if recipient_id not in KNOWN_RECIPIENTS:
        score += W_UNKNOWN
        weighted.append((W_UNKNOWN, "Unknown recipient"))

    if chat_message and any(k in chat_message.lower() for k in URGENT_KEYWORDS):
        score += W_URGENT
        weighted.append((W_URGENT, "Urgent payment request"))

    for hit in match_hkma_alerts(chat_message):
        score += W_HKMA
        weighted.append((W_HKMA,
                         f"Chat mentions '{hit['token']}' \u2014 entity in HKMA scam alert "
                         f"({hit['date']})"))

    if recipient_id not in KNOWN_RECIPIENTS and amount >= LARGE_AMOUNT_THRESHOLD:
        score += W_LARGE
        weighted.append((W_LARGE, "Large amount to unverified recipient"))

    factors = [text for _, text in sorted(weighted, key=lambda p: -p[0])]
    score = min(score, 100)
    level = _level_for(score)
    options, recommended = PROTECTION_POLICY[level]

    return {
        "risk_score": score,
        "risk_level": level,
        "risk_factors": factors,
        "recommended_action": recommended,
        "protection_options": options,
    }
