"""
Slack notification service.
Sends digest messages to company-specific Slack channels.
Uses webhook URL from SLACK_WEBHOOK_URL env var (optional).
Falls back to logging the message so the demo works without real Slack.
"""
from __future__ import annotations

import json
import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

PRIORITY_EMOJI = {
    "critical": "🔴",
    "high": "🟠",
    "medium": "🟡",
    "low": "🟢",
}

CHANNEL_EMOJI = {
    "qr": "📷",
    "whatsapp": "💬",
    "app": "📱",
    "dashboard": "🖥️",
    "api": "🔌",
}


def _format_cluster_block(cluster: dict[str, Any]) -> dict:
    """Build a Slack Block Kit section for a single cluster."""
    emoji = PRIORITY_EMOJI.get(cluster.get("priority", "medium"), "⚪")
    ptype = cluster.get("problem_type", "").replace("_", " ").title()
    company = cluster.get("company_name", "Unknown")
    count = cluster.get("report_count", 1)
    units = cluster.get("reorder_units", 0)
    sites = ", ".join(cluster.get("site_names", []))
    action = cluster.get("recommended_action", "")

    text = (
        f"{emoji} *{company}* — {ptype}\n"
        f"  • Reports: *{count}*  |  Reorder units: *{units}*\n"
        f"  • Sites: {sites}\n"
        f"  • Action: _{action}_"
    )
    return {"type": "section", "text": {"type": "mrkdwn", "text": text}}


def build_digest_payload(clusters: list[dict[str, Any]], summary: dict[str, Any]) -> dict:
    """Build a Slack Block Kit message payload from cluster data."""
    blocks: list[dict] = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "🤖 FieldReport — Daily Ops Digest"}
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Open Reports:* {summary.get('open_reports', 0)}"},
                {"type": "mrkdwn", "text": f"*Critical:* {summary.get('critical_reports', 0)}"},
                {"type": "mrkdwn", "text": f"*High Priority:* {summary.get('high_priority_reports', 0)}"},
                {"type": "mrkdwn", "text": f"*Reorder Items:* {summary.get('reorder_line_items', 0)}"},
                {"type": "mrkdwn", "text": f"*Avg Uptime:* {summary.get('avg_robot_uptime', 0)}%"},
                {"type": "mrkdwn", "text": f"*Active Sites:* {summary.get('active_sites', 0)}"},
            ]
        },
        {"type": "divider"},
    ]

    for cluster in clusters[:5]:  # top 5 clusters
        blocks.append(_format_cluster_block(cluster))
        blocks.append({"type": "divider"})

    blocks.append({
        "type": "context",
        "elements": [{"type": "mrkdwn", "text": "View full dashboard → http://localhost:8000/docs"}]
    })

    return {"blocks": blocks}


async def send_slack_digest(clusters: list[dict[str, Any]], summary: dict[str, Any]) -> dict[str, Any]:
    """Send a digest to Slack. Returns status dict."""
    payload = build_digest_payload(clusters, summary)

    if not SLACK_WEBHOOK_URL:
        # Demo mode: log and return simulated success
        text_lines = []
        for cluster in clusters[:5]:
            emoji = PRIORITY_EMOJI.get(cluster.get("priority", "medium"), "⚪")
            text_lines.append(
                f"{emoji} [{cluster.get('priority', '').upper()}] "
                f"{cluster.get('company_name')} – {cluster.get('problem_type')} "
                f"({cluster.get('report_count')} reports)"
            )
        logger.info("SLACK DIGEST (demo mode):\n" + "\n".join(text_lines))
        return {
            "status": "demo",
            "message": "Slack not configured — digest logged to console",
            "lines": text_lines,
        }

    try:
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                SLACK_WEBHOOK_URL,
                content=json.dumps(payload),
                headers={"Content-Type": "application/json"},
                timeout=5.0
            )
            resp.raise_for_status()
        return {"status": "sent", "message": "Digest delivered to Slack"}
    except Exception as e:
        logger.error(f"Slack delivery failed: {e}")
        return {"status": "error", "message": str(e)}


def format_single_report_alert(report: dict[str, Any]) -> str:
    """One-line alert text for a single high-priority report."""
    emoji = PRIORITY_EMOJI.get(report.get("priority", "medium"), "⚪")
    channel_e = CHANNEL_EMOJI.get(report.get("channel", "api"), "")
    return (
        f"{emoji} {channel_e} *{report.get('company_name')}* | "
        f"{report.get('technician_name')} | "
        f"{report.get('normalized_problem_type', '').replace('_', ' ').title()} | "
        f"{report.get('site_name')} | _{report.get('ai_summary', '')}_"
    )
