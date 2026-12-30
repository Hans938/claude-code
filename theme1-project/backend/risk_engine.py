"""FinFlow 风险引擎（演示桩，供 C 替换为真实模型）。

权重与阈值均为演示用提案，见 docs/design.md T2。
保证验收样例（docs/API_CONTRACT.md 例 1）输出与 C 的契约完全一致。
"""

from __future__ import annotations

# ── 提案枚举（待 C 确认）───────────────────────────────────────
SCENARIO_BASE_SCORE = {"marketplace": 30}          # 其他场景待定
URGENT_KEYWORDS = (
    "urgent", "urgently", "now", "immediately", "asap", "hurry",
    "快", "马上", "立即", "尽快", "急",
)
LARGE_AMOUNT_THRESHOLD = 5000
LARGE_AMOUNT_FACTOR = "Large amount to unverified recipient"

LEVEL_BANDS = ((40, "LOW"), (70, "MEDIUM"), (85, "HIGH"), (101, "CRITICAL"))

# 演示保护策略：MEDIUM → 先托管再清算；HIGH/CRITICAL → 只可逆清算；LOW → 直接转账
PROTECTION_POLICY = {
    "LOW": (["DIRECT_TRANSFER"], "DIRECT_TRANSFER"),
    "MEDIUM": (["MICRO_ESCROW", "REVERSIBLE_CLEARING"], "MICRO_ESCROW"),
    "HIGH": (["REVERSIBLE_CLEARING", "MICRO_ESCROW"], "REVERSIBLE_CLEARING"),
    "CRITICAL": (["REVERSIBLE_CLEARING"], "REVERSIBLE_CLEARING"),
}

# 演示用"已知收款人"名单；不在名单内 → Unknown recipient（与 C 示例一致：
# seller_001 不在名单 → 未知收款人）
KNOWN_RECIPIENTS: set[str] = {"known_001", "friend_001", "seller_verified_001"}


def _level_for(score: int) -> str:
    for upper, level in LEVEL_BANDS:
        if score < upper:
            return level
    return "CRITICAL"


def assess(amount: float, recipient_id: str, chat_message: str | None,
           scenario: str) -> dict:
    """按 C 的契约返回 risk 评估结果。"""
    if scenario not in SCENARIO_BASE_SCORE:
        raise ValueError(f"unsupported scenario: {scenario}")

    score = SCENARIO_BASE_SCORE[scenario]
    factors: list[str] = []

    if recipient_id not in KNOWN_RECIPIENTS:
        score += 22
        factors.append("Unknown recipient")

    if chat_message and any(k in chat_message.lower() for k in URGENT_KEYWORDS):
        score += 16
        factors.append("Urgent payment request")

    if recipient_id not in KNOWN_RECIPIENTS and amount >= LARGE_AMOUNT_THRESHOLD:
        score += 12
        factors.append(LARGE_AMOUNT_FACTOR)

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
