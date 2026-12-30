"""FinFlow 后端入口 — 实现 docs/API_CONTRACT.md v0.1。

运行： cd backend && ../.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --reload
（无 venv 时： pip install -r requirements.txt && uvicorn main:app ...）
"""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from risk_engine import assess

API_VERSION = "v0.1"
SUPPORTED_SCENARIOS = ("marketplace",)

app = FastAPI(title="FinFlow API", version=API_VERSION,
              description="付款风险评估契约实现 — Bob-a-Thon Theme 1")

# 开发期放开跨域（演示环境）；上线前收敛（见 docs/TECH_STACK.md）
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


class AssessRequest(BaseModel):
    amount: float = Field(gt=0, description="转账金额，> 0")
    recipient_id: str = Field(min_length=1, description="收款人标识")
    chat_message: str | None = Field(default=None, description="聊天记录，可空")
    scenario: str = Field(description=f"场景枚举，当前支持 {SUPPORTED_SCENARIOS}")

    @field_validator("scenario")
    @classmethod
    def scenario_supported(cls, v: str) -> str:
        if v not in SUPPORTED_SCENARIOS:
            raise ValueError(f"scenario must be one of {SUPPORTED_SCENARIOS}")
        return v

    model_config = {"json_schema_extra": {
        "examples": [{
            "amount": 2000,
            "recipient_id": "seller_001",
            "chat_message": "Please transfer now urgently",
            "scenario": "marketplace",
        }]
    }}


@app.exception_handler(RequestValidationError)
async def unified_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """统一错误信封（提案，待 C 确认）：422 → 400 INVALID_REQUEST。"""
    details = [{"field": ".".join(str(p) for p in e.get("loc", ())[1:]) or "body",
                "message": e.get("msg", "")} for e in exc.errors()]
    return JSONResponse(status_code=400, content={"error": {
        "code": "INVALID_REQUEST", "message": "请求字段校验失败", "details": details,
    }})


@app.get("/api/v1/health")
def health() -> dict:
    return {"status": "ok", "service": "finflow-backend", "api_version": API_VERSION}


@app.get("/api/v1/data/scam-alerts")
def scam_alerts() -> dict:
    """数据源状态与最新警示（真实 HKMA 快照 + 合成库，供演示页数据源面板）。"""
    from hkma_client import data_sources_status, load_hkma_alerts

    status = data_sources_status()
    return {
        "sources": status,
        "latest_alerts": load_hkma_alerts()["records"][:10],
    }


@app.post("/api/v1/risk/assess")
def risk_assess(req: AssessRequest) -> dict:
    return assess(req.amount, req.recipient_id, req.chat_message, req.scenario)


# 零构建演示页（demo/index.html），与后端同源，浏览器直接可跑
_DEMO_DIR = Path(__file__).resolve().parents[1] / "demo"
app.mount("/", StaticFiles(directory=str(_DEMO_DIR), html=True), name="demo")
