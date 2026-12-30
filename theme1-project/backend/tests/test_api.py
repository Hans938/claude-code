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
