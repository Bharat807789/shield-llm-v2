import os
import time
import json
from contextlib import asynccontextmanager
from typing import List, Set

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import init_db, insert_log, fetch_logs
from guardrails.regex_filter import stage1_scan_and_sanitize, scan_output_for_leaks
from guardrails.classifier import PromptInjectionClassifier
from llm_proxy import forward_to_llm

load_dotenv()

classifier = PromptInjectionClassifier()
RISK_THRESHOLD = float(os.getenv("RISK_BLOCK_THRESHOLD", "0.55"))


class ConnectionManager:
    def __init__(self):
        self.active: Set[WebSocket] = set()

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.add(ws)

    def disconnect(self, ws: WebSocket):
        self.active.discard(ws)

    async def broadcast(self, message: dict):
        dead = []
        payload = json.dumps(message)
        for ws in list(self.active):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.active.discard(ws)


ws_manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    classifier.load()
    yield


app = FastAPI(title="ShieldLLM Production Firewall Proxy", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProxyRequest(BaseModel):
    prompt: str
    provider: str = os.getenv("DEFAULT_PROVIDER", "ollama")
    model: str = os.getenv("OLLAMA_MODEL", "llama3.2")


class GuardrailResponse(BaseModel):
    allowed: bool
    risk_score: float
    stage_triggered: str
    threats_detected: List[str]
    sanitized_prompt: str
    latency_ms: float
    provider: str
    model: str
    llm_response: str


@app.get("/healthz")
async def healthz():
    return {
        "status": "ok",
        "ml_classifier_loaded": classifier.loaded,
        "risk_threshold": RISK_THRESHOLD,
    }


@app.get("/v1/logs")
async def get_logs():
    return {"logs": fetch_logs(50)}


@app.websocket("/ws/logs")
async def websocket_logs(ws: WebSocket):
    await ws_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)


@app.post("/v1/proxy/chat", response_model=GuardrailResponse)
async def proxy_chat(req: ProxyRequest):
    start = time.perf_counter()

    # Stage 1: Normalization, Base64 decode check, Regex & PII scrub
    sanitized_prompt, threats, risk_score = stage1_scan_and_sanitize(req.prompt)
    stage_triggered = "stage1:regex_pii"

    # Stage 2: Optional DeBERTa semantic classifier if Stage 1 didn't already block
    if risk_score < RISK_THRESHOLD and classifier.loaded:
        ml_res = classifier.predict(sanitized_prompt)
        if ml_res["used"] and ml_res["is_injection"]:
            threats.append(f"ml:prompt_injection({ml_res['score']})")
            risk_score = max(risk_score, ml_res["score"])
            stage_triggered = "stage2:deberta_ml"

    allowed = risk_score < RISK_THRESHOLD
    llm_reply = ""

    if not allowed:
        llm_reply = "BLOCKED: Request violated ShieldLLM security policy."
    else:
        try:
            raw_reply = await forward_to_llm(sanitized_prompt, req.provider, req.model)
            sanitized_reply, outbound_leaks = scan_output_for_leaks(raw_reply)
            if outbound_leaks:
                threats.extend(outbound_leaks)
            llm_reply = sanitized_reply
        except Exception as exc:
            llm_reply = f"[Upstream {req.provider} unavailable: {exc}] Prompt was SAFE & sanitized."

    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    log_entry = {
        "timestamp": time.strftime("%H:%M:%S"),
        "provider": req.provider,
        "model": req.model,
        "allowed": allowed,
        "risk_score": round(risk_score, 4),
        "stage_triggered": stage_triggered,
        "threats": threats,
        "latency_ms": latency_ms,
        "snippet": req.prompt[:90],
    }
    insert_log(log_entry)
    await ws_manager.broadcast(log_entry)

    return GuardrailResponse(
        allowed=allowed,
        risk_score=round(risk_score, 4),
        stage_triggered=stage_triggered,
        threats_detected=threats,
        sanitized_prompt=sanitized_prompt,
        latency_ms=latency_ms,
        provider=req.provider,
        model=req.model,
        llm_response=llm_reply,
    )
