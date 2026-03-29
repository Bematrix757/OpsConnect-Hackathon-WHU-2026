"""
AI Agent – Claude-powered conversational interface for operations queries.
Supports the POST /api/agent/chat endpoint.

Uses Claude tool-use to query live DB data and generate operational insights.
Falls back to a simple prompt if ANTHROPIC_API_KEY is not set.
"""
from __future__ import annotations

import json
import os
from typing import Any

from backend.database import (
    get_analytics_summary, get_clusters, get_all_reports,
    get_all_robots, get_all_incidents,
)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ─── Tools exposed to the agent ──────────────────────────────────────────────

TOOLS = [
    {
        "name": "get_ops_summary",
        "description": "Return a high-level operations summary: open reports, critical issues, reorder items, uptime.",
        "input_schema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "get_problem_clusters",
        "description": "Return clustered/grouped field report summaries, ordered by priority.",
        "input_schema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "get_open_critical_reports",
        "description": "Return all open reports with critical or high priority.",
        "input_schema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "get_robot_fleet_status",
        "description": "Return status of all robots in the fleet including battery health and uptime.",
        "input_schema": {"type": "object", "properties": {}, "required": []}
    },
    {
        "name": "get_reorder_list",
        "description": "Compile a consolidated list of all parts/consumables that need to be reordered across all open reports.",
        "input_schema": {"type": "object", "properties": {}, "required": []}
    },
]


def _execute_tool(name: str, _input: dict) -> Any:
    if name == "get_ops_summary":
        return get_analytics_summary()
    if name == "get_problem_clusters":
        return get_clusters()
    if name == "get_open_critical_reports":
        return get_all_reports(status="open", priority="critical") + get_all_reports(status="open", priority="high")
    if name == "get_robot_fleet_status":
        return get_all_robots()
    if name == "get_reorder_list":
        reports = get_all_reports()
        consolidated: dict[str, dict] = {}
        for r in reports:
            for item in r.get("reorder_items", []):
                sku = item.get("sku", "UNKNOWN")
                if sku in consolidated:
                    consolidated[sku]["total_quantity"] += item.get("quantity", 0)
                    consolidated[sku]["site_count"] += 1
                else:
                    consolidated[sku] = {
                        "sku": sku,
                        "name": item.get("name", ""),
                        "total_quantity": item.get("quantity", 0),
                        "site_count": 1,
                    }
        return sorted(consolidated.values(), key=lambda x: x["total_quantity"], reverse=True)
    return {"error": f"Unknown tool: {name}"}


SYSTEM_PROMPT = """You are OpsBot, an AI operations assistant for a robotic cleaning fleet company.
You help operations managers understand the state of their fleet, prioritize work, and make decisions.

Be concise, direct and operational. Use bullet points. Numbers matter.
When you use a tool, interpret the results and give actionable insights — not just raw data.
Respond in the same language the user writes in (German or English)."""


async def chat(message: str, context: str = "operations") -> dict[str, Any]:
    """Run the agent and return reply + actions taken + suggestions."""
    if not ANTHROPIC_API_KEY:
        return _fallback_chat(message)

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        messages = [{"role": "user", "content": message}]
        actions_taken = []
        final_reply = ""

        # Agentic loop (max 5 iterations)
        for _ in range(5):
            resp = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=2048,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

            # Collect text content
            text_parts = [b.text for b in resp.content if hasattr(b, "text")]
            if text_parts:
                final_reply = "\n".join(text_parts)

            # If no tool calls, we're done
            if resp.stop_reason == "end_turn":
                break

            # Process tool calls
            tool_uses = [b for b in resp.content if b.type == "tool_use"]
            if not tool_uses:
                break

            messages.append({"role": "assistant", "content": resp.content})
            tool_results = []
            for tool_use in tool_uses:
                result = _execute_tool(tool_use.name, tool_use.input)
                actions_taken.append(f"Called {tool_use.name}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result, default=str)
                })
            messages.append({"role": "user", "content": tool_results})

        # Generate suggestions based on context
        suggestions = _build_suggestions(message, final_reply)

        return {
            "reply": final_reply or "Ich konnte keine Antwort generieren.",
            "actions_taken": actions_taken,
            "suggestions": suggestions,
        }

    except Exception as e:
        return {"reply": f"Agent error: {e}", "actions_taken": [], "suggestions": []}


def _fallback_chat(message: str) -> dict:
    """Demo-mode response when no API key is available."""
    summary = get_analytics_summary()
    clusters = get_clusters()

    top_cluster = clusters[0] if clusters else {}
    reply_lines = [
        f"**Aktuelle Lage (Demo-Modus — kein API Key):**",
        f"- Offene Meldungen: **{summary['open_reports']}**",
        f"- Kritisch: **{summary['critical_reports']}**",
        f"- Nachbestellungen: **{summary['reorder_line_items']} Positionen**",
        f"- Ø Uptime: **{summary['avg_robot_uptime']}%**",
    ]
    if top_cluster:
        reply_lines.append(
            f"\nDringlichstes Cluster: **{top_cluster.get('problem_type', '').replace('_', ' ')}** "
            f"bei {top_cluster.get('company_name', '')} ({top_cluster.get('report_count', 1)} Meldungen)"
        )
    reply_lines.append(
        f"\n_Setze ANTHROPIC_API_KEY für echte KI-Antworten._"
    )

    return {
        "reply": "\n".join(reply_lines),
        "actions_taken": ["get_ops_summary (local)", "get_problem_clusters (local)"],
        "suggestions": [
            "Jetzt kritische Meldungen dispatchen",
            "Nachbestellliste an Lager senden",
            "Slack-Digest auslösen",
        ]
    }


def _build_suggestions(message: str, reply: str) -> list[str]:
    suggestions = []
    msg = message.lower()
    if any(w in msg for w in ["reorder", "bestell", "nachbestell", "parts", "teile"]):
        suggestions.append("Consolidated reorder list → export to CSV or send to supplier")
    if any(w in msg for w in ["slack", "notify", "benachrichtig"]):
        suggestions.append("Trigger Slack digest now via POST /api/analytics/slack/send")
    if any(w in msg for w in ["critical", "kritisch", "urgent", "dringend"]):
        suggestions.append("Dispatch technician to critical sites immediately")
    if not suggestions:
        suggestions = [
            "Check predictive maintenance alerts at /api/analytics/predictions",
            "Review clusters at /api/reports/clusters",
        ]
    return suggestions
