"""
Intake routes – the main inbound surface for field reports.

POST /api/intake          – universal intake (any channel)
GET  /intake/qr           – QR code landing page (browser-friendly HTML)
POST /api/intake/whatsapp – simulated WhatsApp webhook
GET  /api/qr              – generate QR code PNG (base64)
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Query
from fastapi.responses import HTMLResponse

from backend.database import (
    insert_report, get_all_reports,
    count_duplicate_group, get_company_by_id,
)
from backend.models import IntakeRequest, IntakeChannel
from backend.services.classifier import classify_with_claude, _rule_based_classify
from backend.services.clustering import build_group_key, find_duplicates_in_db
from backend.services.qr_generator import make_qr_response
from backend.services.slack_service import format_single_report_alert

router = APIRouter(tags=["Intake"])


# ─── Core report creation helper ─────────────────────────────────────────────

async def _process_intake(req: IntakeRequest) -> dict:
    """Classify, cluster, persist and return a FieldReport dict."""
    # 1. AI classification
    classification = await classify_with_claude(req.raw_text)

    problem_type = classification.get("normalized_problem_type", "general_issue")
    priority = classification.get("priority", "medium")
    reorder_items = classification.get("reorder_items", [])
    recommended_action = classification.get("recommended_action", "")
    ai_summary = classification.get("ai_summary", req.raw_text[:120])

    # 2. Build group key and count duplicates
    company_id = req.company_id or "unknown"
    group_key = build_group_key(company_id, problem_type)
    existing_count = count_duplicate_group(group_key)

    # 3. Build report dict
    now = datetime.now(timezone.utc).isoformat()
    report_id = f"report-{uuid.uuid4().hex[:8]}"
    report = {
        "id": report_id,
        "company_id": company_id,
        "company_name": req.company_name or "Unknown",
        "site_name": req.site_name or "Unknown",
        "robot_id": req.robot_id,
        "robot_model": req.robot_model,
        "user_id": req.user_id,
        "technician_name": req.technician_name or "Unknown",
        "channel": req.channel.value if hasattr(req.channel, "value") else req.channel,
        "raw_text": req.raw_text,
        "normalized_problem_type": problem_type,
        "priority": priority,
        "status": "open",
        "photo_urls": req.photo_urls,
        "reorder_items": reorder_items,
        "recommended_action": recommended_action,
        "duplicate_group_key": group_key,
        "duplicate_count": existing_count + 1,
        "ai_summary": ai_summary,
        "created_at": now,
        "last_update_at": now,
    }

    # 4. Persist
    insert_report(report)

    # 5. Log Slack alert for high/critical
    if priority in ("high", "critical"):
        alert = format_single_report_alert(report)
        print(f"[SLACK ALERT] {alert}")

    return report


# ─── Universal intake endpoint ────────────────────────────────────────────────

@router.post("/api/intake")
async def universal_intake(req: IntakeRequest):
    """
    Accept a field report from any channel (QR, WhatsApp, app, API).
    Runs AI classification and returns the enriched report.
    """
    report = await _process_intake(req)
    return {
        "success": True,
        "report_id": report["id"],
        "classification": {
            "problem_type": report["normalized_problem_type"],
            "priority": report["priority"],
            "duplicate_count": report["duplicate_count"],
        },
        "recommended_action": report["recommended_action"],
        "report": report,
    }


# ─── WhatsApp webhook simulation ──────────────────────────────────────────────

@router.post("/api/intake/whatsapp")
async def whatsapp_webhook(payload: dict):
    """
    Simulates a WhatsApp Business API webhook callback.
    Twilio / 360Dialog send a similar JSON shape.
    """
    # Parse message from WhatsApp-style payload
    message_body = (
        payload.get("Body")                          # Twilio
        or payload.get("message", {}).get("text", {}).get("body", "")  # 360dialog
        or payload.get("text", "")                  # Generic
        or ""
    )
    from_number = payload.get("From") or payload.get("from", "unknown")
    profile_name = payload.get("ProfileName") or payload.get("profile_name", "WhatsApp User")

    if not message_body:
        return {"status": "ignored", "reason": "No message body found"}

    req = IntakeRequest(
        raw_text=message_body,
        channel=IntakeChannel.whatsapp,
        technician_name=profile_name,
        company_name=payload.get("company_name", "Unknown via WhatsApp"),
        site_name=payload.get("site_name", "Unknown Site"),
        company_id=payload.get("company_id"),
    )
    report = await _process_intake(req)
    return {
        "status": "received",
        "report_id": report["id"],
        "priority": report["priority"],
        "ai_summary": report["ai_summary"],
    }


# ─── QR code landing page ─────────────────────────────────────────────────────

@router.get("/intake/qr", response_class=HTMLResponse)
async def qr_landing(
    company_id: str = Query("unknown"),
    site: str = Query("Unknown Site"),
    robot_id: str = Query(""),
):
    """
    Mobile-optimised HTML form that pops up when a technician scans a QR code.
    Designed for non-technical users: big buttons, minimal fields.
    """
    company = get_company_by_id(company_id)
    company_name = company["name"] if company else company_id

    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
  <title>Problem melden – {site}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #f0f4f8;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 20px 16px;
    }}
    .logo {{ font-size: 28px; margin-bottom: 6px; }}
    h1 {{ font-size: 22px; color: #1e293b; margin-bottom: 4px; text-align: center; }}
    .subtitle {{ font-size: 14px; color: #64748b; margin-bottom: 24px; text-align: center; }}
    .card {{
      background: white;
      border-radius: 16px;
      padding: 24px;
      width: 100%;
      max-width: 420px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
      margin-bottom: 16px;
    }}
    label {{ display: block; font-size: 14px; color: #374151; font-weight: 600; margin-bottom: 6px; }}
    input, textarea, select {{
      width: 100%;
      padding: 14px;
      border: 2px solid #e2e8f0;
      border-radius: 12px;
      font-size: 16px;
      margin-bottom: 16px;
      outline: none;
      -webkit-appearance: none;
    }}
    input:focus, textarea:focus, select:focus {{ border-color: #3b82f6; }}
    textarea {{ resize: none; height: 100px; }}
    .quick-btns {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px; }}
    .quick-btn {{
      padding: 14px 8px;
      border: 2px solid #e2e8f0;
      border-radius: 12px;
      background: white;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      color: #374151;
      transition: all 0.15s;
    }}
    .quick-btn:active, .quick-btn.selected {{
      background: #3b82f6;
      border-color: #3b82f6;
      color: white;
    }}
    .submit-btn {{
      width: 100%;
      padding: 18px;
      background: #3b82f6;
      color: white;
      border: none;
      border-radius: 14px;
      font-size: 18px;
      font-weight: 700;
      cursor: pointer;
      margin-top: 8px;
    }}
    .submit-btn:active {{ background: #2563eb; }}
    .success {{
      display: none;
      text-align: center;
      padding: 32px;
    }}
    .success .icon {{ font-size: 56px; margin-bottom: 16px; }}
    .success h2 {{ font-size: 22px; color: #16a34a; margin-bottom: 8px; }}
    .success p {{ color: #64748b; font-size: 15px; }}
    .site-badge {{
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 13px;
      color: #3b82f6;
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
  </style>
</head>
<body>
  <div class="logo">🤖</div>
  <h1>Problem melden</h1>
  <p class="subtitle">FieldReport — {company_name}</p>

  <div class="card" id="form-card">
    <div class="site-badge">📍 {site}{f' &nbsp;·&nbsp; Roboter: {robot_id}' if robot_id else ''}</div>

    <label>Ihr Name</label>
    <input type="text" id="tech-name" placeholder="z.B. Ralf M." autocomplete="name">

    <label>Was ist das Problem?</label>
    <div class="quick-btns">
      <button class="quick-btn" onclick="selectQuick(this, 'Pads verbraucht – bitte nachbestellen')">🧽 Pads leer</button>
      <button class="quick-btn" onclick="selectQuick(this, 'Roboter hinterlässt Wasserstreifen')">💧 Streifen</button>
      <button class="quick-btn" onclick="selectQuick(this, 'Batterie-Warnung, Roboter stoppt zu früh')">🔋 Batterie</button>
      <button class="quick-btn" onclick="selectQuick(this, 'Klappe / Mechanik klemmt')">🔧 Klemmt</button>
      <button class="quick-btn" onclick="selectQuick(this, 'Reinigungsmittel leer')">🧴 Mittel leer</button>
      <button class="quick-btn" onclick="selectQuick(this, '')">✏️ Sonstiges</button>
    </div>

    <label>Beschreibung (optional)</label>
    <textarea id="description" placeholder="Was genau ist passiert?"></textarea>

    <button class="submit-btn" onclick="submitReport()">📤 Meldung absenden</button>
  </div>

  <div class="card success" id="success-card">
    <div class="icon">✅</div>
    <h2>Meldung eingegangen!</h2>
    <p>Ihre Meldung wurde erfasst und wird sofort bearbeitet.<br>Vielen Dank!</p>
    <p id="priority-hint" style="margin-top:12px;font-weight:600;color:#3b82f6;"></p>
  </div>

  <script>
    let selectedText = '';
    function selectQuick(btn, text) {{
      document.querySelectorAll('.quick-btn').forEach(b => b.classList.remove('selected'));
      btn.classList.add('selected');
      selectedText = text;
      if (text) document.getElementById('description').value = text;
    }}
    async function submitReport() {{
      const name = document.getElementById('tech-name').value.trim() || 'Unbekannt';
      const desc = document.getElementById('description').value.trim() || selectedText;
      if (!desc) {{ alert('Bitte beschreiben Sie das Problem.'); return; }}
      try {{
        const resp = await fetch('/api/intake', {{
          method: 'POST',
          headers: {{'Content-Type': 'application/json'}},
          body: JSON.stringify({{
            raw_text: desc,
            channel: 'qr',
            company_id: '{company_id}',
            company_name: '{company_name}',
            site_name: '{site}',
            robot_id: '{robot_id}' || null,
            technician_name: name,
          }})
        }});
        const data = await resp.json();
        document.getElementById('form-card').style.display = 'none';
        document.getElementById('success-card').style.display = 'block';
        const p = data.classification?.priority || 'medium';
        const hints = {{
          critical: '🔴 Kritisch – wird sofort bearbeitet',
          high: '🟠 Hohe Priorität – heute noch',
          medium: '🟡 Mittlere Priorität – dieser Woche',
          low: '🟢 Niedrige Priorität – nächste Route'
        }};
        document.getElementById('priority-hint').textContent = hints[p] || '';
      }} catch(e) {{
        alert('Fehler beim Senden. Bitte nochmal versuchen.');
      }}
    }}
  </script>
</body>
</html>"""
    return HTMLResponse(content=html)


# ─── QR code generation endpoint ─────────────────────────────────────────────

@router.get("/api/qr")
def get_qr_code(
    company_id: str = Query(...),
    site_name: str = Query(...),
    robot_id: str = Query(""),
):
    """Generate a QR code (base64 PNG) for a specific site/company/robot."""
    return make_qr_response(company_id, site_name, robot_id)
