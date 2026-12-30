"""契约测试：验收样例必须与 docs/API_CONTRACT.md 逐字段一致。"""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

C_EXAMPLE_REQUEST = {
    "amount": 2000,
    "recipient_id": "seller_001",
    "chat_message": "Please transfer now urgently",
    "scenario": "marketplace",
}
C_EXAMPLE_RESPONSE = {
    "risk_score": 68,
    "risk_level": "MEDIUM",
    "risk_factors": ["Unknown recipient", "Urgent payment request"],
    "recommended_action": "MICRO_ESCROW",
    "protection_options": ["MICRO_ESCROW", "REVERSIBLE_CLEARING"],
}


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_c_canonical_example_exact_match():
    """R-AC1：C 的验收样例返回必须逐字段一致。"""
    r = client.post("/api/v1/risk/assess", json=C_EXAMPLE_REQUEST)
    assert r.status_code == 200
    assert r.json() == C_EXAMPLE_RESPONSE


def test_known_recipient_no_factors_low():
    r = client.post("/api/v1/risk/assess", json={
        "amount": 50, "recipient_id": "known_001",
        "chat_message": "thanks, see you", "scenario": "marketplace",
    })
    body = r.json()
    assert body["risk_level"] == "LOW"
    assert body["risk_factors"] == []
    assert body["recommended_action"] == "DIRECT_TRANSFER"


def test_urgent_only_factor():
    r = client.post("/api/v1/risk/assess", json={
        "amount": 100, "recipient_id": "known_001",
        "chat_message": "please pay asap", "scenario": "marketplace",
    })
    body = r.json()
    assert body["risk_factors"] == ["Urgent payment request"]
    assert body["risk_score"] == 46
    assert body["risk_level"] == "MEDIUM"


def test_large_amount_adds_factor():
    r = client.post("/api/v1/risk/assess", json={
        "amount": 8000, "recipient_id": "seller_002",
        "chat_message": None, "scenario": "marketplace",
    })
    body = r.json()
    assert "Large amount to unverified recipient" in body["risk_factors"]


def test_recommended_action_always_in_options():
    """R-AC2：recommended_action 必须属于 protection_options。"""
    payloads = [
        {"amount": 20, "recipient_id": "known_001", "chat_message": None, "scenario": "marketplace"},
        C_EXAMPLE_REQUEST,
        {"amount": 9000, "recipient_id": "seller_002", "chat_message": "do it now", "scenario": "marketplace"},
    ]
    for p in payloads:
        body = client.post("/api/v1/risk/assess", json=p).json()
        assert body["recommended_action"] in body["protection_options"]
        assert 0 <= body["risk_score"] <= 100


@pytest.mark.parametrize("bad_field,bad_value", [
    ("amount", -5), ("amount", 0), ("recipient_id", ""),
    ("scenario", "crypto"), ("scenario", "unknown"),
])
def test_unified_error_envelope(bad_field, bad_value):
    """R-AC3：非法请求返回统一 400 错误信封。"""
    payload = dict(C_EXAMPLE_REQUEST, **{bad_field: bad_value})
    r = client.post("/api/v1/risk/assess", json=payload)
    assert r.status_code == 400
    err = r.json()["error"]
    assert err["code"] == "INVALID_REQUEST"
    assert any(d["field"] == bad_field for d in err["details"])


def test_missing_field_in_error_details():
    r = client.post("/api/v1/risk/assess", json={"amount": 100, "scenario": "marketplace"})
    assert r.status_code == 400
    assert any(d["field"] == "recipient_id" for d in r.json()["error"]["details"])


def test_demo_page_served():
    r = client.get("/")
    assert r.status_code == 200
    assert "FinFlow" in r.text


def test_watchlist_recipient_hits_critical():
    """本地合成指标库命中的收款人 → 高分 + 专属因素（合成数据，明确标注）。"""
    r = client.post("/api/v1/risk/assess", json={
        "amount": 300, "recipient_id": "scammer_666",
        "chat_message": None, "scenario": "marketplace",
    })
    body = r.json()
    assert body["risk_level"] == "CRITICAL"
    assert any("local watchlist" in f and "synthetic" in f for f in body["risk_factors"])
    assert body["recommended_action"] == "REVERSIBLE_CLEARING"


def test_chat_entity_matches_real_hkma_alert():
    """聊天提到出现在 HKMA 官方警示中的实体（如 PayPal）→ 真实数据因素。"""
    r = client.post("/api/v1/risk/assess", json={
        "amount": 100, "recipient_id": "known_001",
        "chat_message": "pay through the PayPal link i sent", "scenario": "marketplace",
    })
    body = r.json()
    hk = [f for f in body["risk_factors"] if "HKMA scam alert" in f]
    assert hk and "PayPal" in hk[0]
    assert body["recommended_action"] in body["protection_options"]


def test_hkma_generic_words_do_not_match():
    """停用词不产生误报：普通聊天提到 bank/website 不触发 HKMA 因素（核心问题 2）。"""
    r = client.post("/api/v1/risk/assess", json={
        "amount": 100, "recipient_id": "known_001",
        "chat_message": "checking my bank website first, looks safe", "scenario": "marketplace",
    })
    body = r.json()
    assert not any("HKMA scam alert" in f for f in body["risk_factors"])
    assert body["risk_factors"] == []


def test_factor_ordering_by_weight():
    """因素按影响降序：指标库 > 未知收款人 > 催促 > HKMA > 大额。"""
    r = client.post("/api/v1/risk/assess", json={
        "amount": 9000, "recipient_id": "scammer_888",
        "chat_message": "send paypal now", "scenario": "marketplace",
    })
    factors = r.json()["risk_factors"]
    assert factors[0].startswith("Recipient flagged")
    assert factors[1] == "Unknown recipient"
    assert factors[2] == "Urgent payment request"
    assert "HKMA" in factors[3]


def test_data_sources_endpoint():
    r = client.get("/api/v1/data/scam-alerts")
    assert r.status_code == 200
    body = r.json()
    hk = body["sources"]["hkma_scam_alert"]
    assert hk["records"] >= 50
    assert hk["snapshot_fetched_at"] == "2026-12-30"
    assert body["sources"]["synthetic_watchlist"]["recipients"] >= 1
    assert len(body["latest_alerts"]) >= 5


def test_canonical_example_still_exact_after_data_layer():
    """接入数据层后，C 的验收样例仍逐字段一致（契约不破坏）。"""
    r = client.post("/api/v1/risk/assess", json=C_EXAMPLE_REQUEST)
    assert r.json() == C_EXAMPLE_RESPONSE
