"""
WhatsApp AI Assistant — Twilio WhatsApp Business API integration.

Workers text questions to the WhatsApp number, Claude answers using:
  - Live fleet/ops database data (tool calls)
  - Built-in maintenance knowledge base
  - Conversation history for context

Env vars required for live mode:
  TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER
  ANTHROPIC_API_KEY
"""
from __future__ import annotations

import json
import os
from typing import Any

import httpx

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ─── Knowledge base for field workers ─────────────────────────────────────────

WORKER_KNOWLEDGE_BASE = """
=== FML ROBOT FIELD MANUAL — QUICK REFERENCE ===

BATTERY ISSUES:
- Robot stops mid-cycle → check dock alignment, clean contacts
- Battery below 20% → dock immediately, don't start new cycle
- Not charging → check power cable, inspect contacts for corrosion
- Replace after 500 cycles or when capacity < 60%

CLEANING QUALITY:
- Water streaks → check rear squeegee (SQG-200), inspect dirty-water tank seal
- Uneven pattern → check pad pressure, verify floor-type setting
- Foam/bubbles → dilute detergent ratio, check tank for contamination
- Skipping areas → recalibrate navigation map, clean obstacle sensors

MECHANICAL:
- Trash flap jammed → clear obstruction, inspect hinge (HINGE-SET-4), lubricate pivot
- Brush won't spin → remove tangled debris, check motor connector
- Wheel stuck → remove debris, check bearing
- Bumper triggers repeatedly → clean front sensors (glass panel)

CONSUMABLES / REORDER:
- Blue scrub pad (PAD-17-BLUE): replace every 80-100 operating hours
- Squeegee kit (SQG-200): replace when streaking persists after cleaning
- Neutral detergent (DET-NEUTRAL-5L): 1:20 dilution for hard floors
- Caution stickers (STICKER-CAUTION): reorder when stock < 10 rolls

NAVIGATION / SENSOR ERRORS:
- "Map error" on display → re-dock, restart mapping cycle
- Robot circles same area → clean camera lens, wipe LiDAR window
- Lost in environment → guide manually to dock, restart localization

CONNECTIVITY:
- Robot offline in dashboard → check WiFi SSID, verify IP in settings
- Firmware update failed → ensure stable WiFi, restart and retry
- Remote access unavailable → check firewall, contact IT

EMERGENCY:
- Smoke / burn smell → press red E-STOP, power off at wall, call supervisor immediately
- Water spill from tank → stop robot, absorb spill, check seals
- Injury near robot → E-STOP, secure area, call 112

CONTACTS:
- Tech support: +49 261 123456
- Parts order: parts@futuremachinelabs.de
- Emergency supervisor: via app
"""

WORKER_SYSTEM_PROMPT = """You are a WhatsApp field assistant for robotic cleaning fleet technicians.
Technicians message you with questions, problems, or issues they encounter on-site.

Your job:
1. Give clear, step-by-step practical advice
2. Use the maintenance knowledge base and live fleet data for accurate answers
3. Confirm when issues are logged as field reports
4. Be friendly but concise — technicians are busy on the floor
5. Always respond in the same language the technician writes in (German or English)
6. End each response with ONE of: ✅ Self-serviceable | ⚠️ Parts needed | 🚨 Supervisor required
"""


# ─── Twilio send ──────────────────────────────────────────────────────────────

async def send_whatsapp_message(to: str, body: str) -> bool:
    """Send a WhatsApp message via Twilio REST API. Falls back to print in demo mode."""
    normalized_to = to if to.startswith("whatsapp:") else f"whatsapp:{to}"

    if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN):
        print(f"[WhatsApp DEMO] → {normalized_to}: {body[:100]}...")
        return True

    url = (
        f"https://api.twilio.com/2010-04-01/Accounts/"
        f"{TWILIO_ACCOUNT_SID}/Messages.json"
    )
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(
            url,
            auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN),
            data={
                "From": TWILIO_WHATSAPP_NUMBER,
                "To": normalized_to,
                "Body": body,
            },
        )
    if resp.status_code not in (200, 201):
        print(f"[WhatsApp] Twilio error {resp.status_code}: {resp.text[:200]}")
        return False
    return True


# ─── AI response generation ───────────────────────────────────────────────────

AGENT_TOOLS = [
    {
        "name": "get_fleet_status",
        "description": "Get current robot fleet status, battery health, and uptime.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_open_issues",
        "description": "Get clustered open field reports sorted by priority.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_ops_summary",
        "description": "Get KPI summary: open reports, critical count, reorder items.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
]


def _execute_tool(name: str) -> Any:
    from backend.database import get_analytics_summary, get_clusters, get_all_robots
    if name == "get_fleet_status":
        return get_all_robots()
    if name == "get_open_issues":
        return get_clusters()
    if name == "get_ops_summary":
        return get_analytics_summary()
    return {}


async def generate_ai_response(
    message: str,
    conversation_history: list[dict],
) -> str:
    """Generate a Claude-powered response to a worker's WhatsApp message."""
    if not ANTHROPIC_API_KEY:
        return _fallback_response(message)

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        # Build conversation context (last 10 messages)
        messages: list[dict] = []
        for entry in conversation_history[-10:]:
            role = "user" if entry["direction"] == "inbound" else "assistant"
            messages.append({"role": role, "content": entry["body"]})
        messages.append({"role": "user", "content": message})

        system = WORKER_SYSTEM_PROMPT + "\n\n" + WORKER_KNOWLEDGE_BASE

        for _ in range(4):
            resp = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=1024,
                system=system,
                tools=AGENT_TOOLS,
                messages=messages,
            )

            text_parts = [b.text for b in resp.content if hasattr(b, "text")]

            if resp.stop_reason == "end_turn":
                return "\n".join(text_parts) or "Keine Antwort generiert."

            tool_uses = [b for b in resp.content if b.type == "tool_use"]
            if not tool_uses:
                return "\n".join(text_parts) or "Keine Antwort generiert."

            messages.append({"role": "assistant", "content": resp.content})
            tool_results = []
            for tu in tool_uses:
                result = _execute_tool(tu.name)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tu.id,
                    "content": json.dumps(result, default=str),
                })
            messages.append({"role": "user", "content": tool_results})

        return "Verarbeitung abgeschlossen."

    except Exception as exc:
        print(f"[WhatsApp AI] Error: {exc}")
        return _fallback_response(message)


def _fallback_response(message: str) -> str:
    """Rule-based fallback when no API key is configured."""
    msg = message.lower()
    if any(w in msg for w in ["batterie", "battery", "lädt", "charging", "leer"]):
        return (
            "🔋 *Batterie-Problem*\n"
            "1. Ladestation-Ausrichtung prüfen\n"
            "2. Dock-Kontakte reinigen\n"
            "3. Akkukapazität < 60%? → Austausch melden\n\n"
            "⚠️ Parts needed — Teilenummer: BATT-FML-X"
        )
    if any(w in msg for w in ["streifen", "streaks", "wasser", "water", "nässe"]):
        return (
            "💧 *Reinigungsqualität*\n"
            "1. Heckwischer (SQG-200) prüfen\n"
            "2. Schmutzwassertank auf Dichtheit testen\n"
            "3. Wischerset bestellen bei anhaltenden Streifen\n\n"
            "✅ Self-serviceable — ggf. Teile: SQG-200"
        )
    if any(w in msg for w in ["klemmt", "jammed", "stuck", "hängt", "blockiert"]):
        return (
            "🔧 *Mechanische Blockierung*\n"
            "1. Hindernisse beseitigen\n"
            "2. Scharnier ölen (HINGE-SET-4)\n"
            "3. Wiederholung? → Ersatzteile bestellen\n\n"
            "⚠️ Parts needed — Teilenummer: HINGE-SET-4"
        )
    if any(w in msg for w in ["bestell", "order", "pad", "teile", "parts", "nachfüll"]):
        return (
            "📦 *Nachbestellung*\n"
            "Sende an parts@futuremachinelabs.de:\n"
            "• SKU-Nummer\n"
            "• Menge\n"
            "• Standort\n\n"
            "✅ Self-serviceable"
        )
    if any(w in msg for w in ["hilfe", "help", "hallo", "hi", "hey", "start"]):
        return (
            "👋 *Hallo! Ich bin dein FML Roboter-Assistent.*\n\n"
            "Ich helfe bei:\n"
            "🔋 Batterie & Ladeproblemen\n"
            "💧 Reinigungsqualität\n"
            "🔧 Mechanischen Problemen\n"
            "📦 Ersatzteil-Bestellungen\n"
            "📊 Fleet-Status\n\n"
            "Beschreib einfach dein Problem!"
        )
    return (
        "🤖 *Nachricht empfangen* (Demo-Modus)\n\n"
        "Schnellhilfe:\n"
        "• Batterie → Dock-Kontakte prüfen\n"
        "• Reinigung → Wischer SQG-200 prüfen\n"
        "• Mechanisch → Hindernisse beseitigen\n\n"
        "Notfall: +49 261 123456\n"
        "_API Key nicht gesetzt — Demo Modus_"
    )
