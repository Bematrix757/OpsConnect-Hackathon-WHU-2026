"""
FieldReport Backend — FastAPI Application Entry Point
=====================================================
Tracks, classifies and aggregates field reports from cleaning / robotics operations.

Run with:
    cd backend
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

Or from repo root:
    uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

load_dotenv()

from backend.database import init_db, db_total_records
from backend.models import HealthResponse
from backend.routes.reports import router as reports_router
from backend.routes.intake import router as intake_router
from backend.routes.analytics import router as analytics_router
from backend.routes.robots import router as robots_router
from backend.routes.whatsapp import router as whatsapp_router
from backend import agent as agent_module


# ─── Lifespan (startup / shutdown) ───────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 FieldReport Backend starting up...")
    init_db()
    n = db_total_records()
    print(f"✅ Database ready — {n} records loaded")
    print(f"🤖 AI classification: {'Claude API' if os.getenv('ANTHROPIC_API_KEY') else 'Rule-based (no API key)'}")
    print(f"💬 Slack: {'configured' if os.getenv('SLACK_WEBHOOK_URL') else 'demo mode'}")
    twilio_ok = bool(os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"))
    wa_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
    print(f"📱 WhatsApp: {'Twilio live — ' + wa_number if twilio_ok else 'demo mode (set TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN)'}")
    print("📋 Docs: http://localhost:8000/docs")
    yield
    # Shutdown
    print("👋 FieldReport Backend shutting down")


# ─── App factory ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="FieldReport API",
    description=(
        "Operational backend for robotic cleaning fleet management.\n\n"
        "Accepts field reports via QR code, WhatsApp, mobile app or API.\n"
        "Classifies, clusters and surfaces issues for the ops dashboard."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow frontend (Antigravity/Lovable) and local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Register routers ─────────────────────────────────────────────────────────

app.include_router(reports_router)
app.include_router(intake_router)
app.include_router(analytics_router)
app.include_router(robots_router)
app.include_router(whatsapp_router)


# ─── Core endpoints ───────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version="1.0.0",
        db_records=db_total_records(),
        ai_enabled=bool(os.getenv("ANTHROPIC_API_KEY")),
    )


@app.post("/api/agent/chat", tags=["Agent"])
async def agent_chat(body: dict):
    """
    Chat with the OpsBot AI agent.
    Supports tool-use to query live DB data and generate operational insights.
    """
    message = body.get("message", "")
    context = body.get("context", "operations")
    if not message:
        return JSONResponse({"error": "message field is required"}, status_code=422)
    result = await agent_module.chat(message, context)
    return result


# ─── Global error handler ─────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "path": str(request.url)}
    )


# ─── Dev runner ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
