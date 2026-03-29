"""
WhatsApp routes — webhook receiver + conversation viewer endpoints.

Endpoints:
  POST /api/whatsapp/webhook      — Twilio webhook (receives worker messages, sends AI reply)
  GET  /api/whatsapp/conversations — List all conversations (for ops dashboard)
  GET  /api/whatsapp/conversations/{phone} — Full message thread for one contact
  GET  /api/whatsapp/number        — Return the configured WhatsApp business number
"""
from __future__ import annotations

import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse, Response

from backend.database import (
    insert_whatsapp_message,
    get_whatsapp_conversations,
    get_whatsapp_thread,
)
from backend.services.whatsapp_service import generate_ai_response, send_whatsapp_message

router = APIRouter(prefix="/api/whatsapp", tags=["WhatsApp"])


# ─── Twilio webhook ────────────────────────────────────────────────────────────

@router.post("/webhook")
async def whatsapp_webhook(request: Request):
    """
    Receives inbound WhatsApp messages from Twilio.
    Twilio sends form-encoded POST bodies.
    Generates an AI reply and sends it back via Twilio REST API.
    Returns empty TwiML so Twilio doesn't send a duplicate message.
    """
    form = await request.form()

    # Parse Twilio payload
    body = str(form.get("Body", "")).strip()
    from_number = str(form.get("From", "")).strip()   # e.g. "whatsapp:+4915123456789"
    profile_name = str(form.get("ProfileName", "")).strip()
    num_media = int(form.get("NumMedia", 0))

    if not body and num_media == 0:
        return Response(content="<Response/>", media_type="application/xml")

    # Normalise phone: strip "whatsapp:" prefix for storage
    phone = from_number.removeprefix("whatsapp:")

    # 1 — Persist inbound message
    now = datetime.utcnow().isoformat()
    inbound_msg = {
        "id": f"wa-{uuid.uuid4().hex[:10]}",
        "phone": phone,
        "profile_name": profile_name,
        "direction": "inbound",
        "body": body or f"[{num_media} media file(s)]",
        "created_at": now,
    }
    insert_whatsapp_message(inbound_msg)

    # 2 — Load conversation history for context
    history = get_whatsapp_thread(phone)

    # 3 — Generate AI reply
    ai_reply = await generate_ai_response(body, history)

    # 4 — Persist outbound message
    outbound_msg = {
        "id": f"wa-{uuid.uuid4().hex[:10]}",
        "phone": phone,
        "profile_name": "OpsBot",
        "direction": "outbound",
        "body": ai_reply,
        "created_at": datetime.utcnow().isoformat(),
    }
    insert_whatsapp_message(outbound_msg)

    # 5 — Send via Twilio REST API
    await send_whatsapp_message(from_number, ai_reply)

    # 6 — Return empty TwiML (avoids duplicate send from Twilio)
    return Response(content="<Response/>", media_type="application/xml")


# ─── Dashboard read endpoints ─────────────────────────────────────────────────

@router.get("/conversations")
def list_conversations():
    """
    Return all WhatsApp conversations, one entry per phone number,
    ordered by most recent activity. Used by the ops dashboard.
    """
    return get_whatsapp_conversations()


@router.get("/conversations/{phone:path}")
def get_conversation_thread(phone: str):
    """
    Return the full message thread for a single phone number.
    Use URL-encoding for + signs: %2B4915...
    """
    messages = get_whatsapp_thread(phone)
    if not messages:
        return JSONResponse({"error": "No conversation found"}, status_code=404)
    profile = messages[0].get("profile_name", "") or messages[-1].get("profile_name", "")
    return {
        "phone": phone,
        "profile_name": profile,
        "messages": messages,
    }


@router.get("/number")
def get_whatsapp_number():
    """Return the configured WhatsApp business number for the 'Add to WhatsApp' button."""
    raw = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
    number = raw.removeprefix("whatsapp:")
    sandbox_mode = not bool(os.getenv("TWILIO_ACCOUNT_SID", ""))
    return {
        "number": number,
        "display": number,
        "sandbox_mode": sandbox_mode,
        "wa_link": f"https://wa.me/{number.lstrip('+').replace(' ', '')}",
        "instructions": (
            "Sandbox: save this number and send 'join <sandbox-keyword>' first"
            if sandbox_mode
            else "Send any message to start chatting with the OpsBot assistant"
        ),
    }
