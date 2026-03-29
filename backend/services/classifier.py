"""
AI-powered report classifier.

Primary path:  Claude API (anthropic) with tool-use for structured extraction.
Fallback path: Rule-based keyword matching (works without API key).
"""
from __future__ import annotations

import json
import os
from typing import Any

# ─── Rule-based fallback ──────────────────────────────────────────────────────

PROBLEM_MAP: dict[str, str] = {
    "pad": "consumable_reorder",
    "pads": "consumable_reorder",
    "detergent": "consumable_reorder",
    "sticker": "consumable_reorder",
    "refill": "consumable_reorder",
    "reorder": "consumable_reorder",
    "water streak": "cleaning_quality_issue",
    "streak": "cleaning_quality_issue",
    "dirty water": "cleaning_quality_issue",
    "squeegee": "cleaning_quality_issue",
    "cleaning quality": "cleaning_quality_issue",
    "battery": "battery_or_power_issue",
    "charge": "battery_or_power_issue",
    "charging": "battery_or_power_issue",
    "power": "battery_or_power_issue",
    "stops before": "battery_or_power_issue",
    "jam": "mechanical_blockage",
    "jammed": "mechanical_blockage",
    "blocked": "mechanical_blockage",
    "stuck": "mechanical_blockage",
    "flap": "mechanical_blockage",
    "hinge": "mechanical_blockage",
    "sensor": "sensor_error",
    "navigation": "navigation_issue",
    "bumping": "navigation_issue",
    "wifi": "connectivity_issue",
    "connection": "connectivity_issue",
    "offline": "connectivity_issue",
}

PRIORITY_RULES = [
    (["critical", "emergency", "stopped completely", "fire", "flood", "danger"], "critical"),
    (["battery", "stops before", "cannot run", "urgent"], "critical"),
    (["again", "jammed", "blocked", "streak", "water", "repeat"], "high"),
    (["reorder", "refill", "need", "request", "pads"], "medium"),
]

REORDER_MAP = {
    "pad": {"sku": "PAD-17-BLUE", "name": "Blue scrub pad", "quantity": 12},
    "detergent": {"sku": "DET-NEUTRAL-5L", "name": "Neutral detergent 5L", "quantity": 3},
    "sticker": {"sku": "STICKER-CAUTION", "name": "Caution floor sticker roll", "quantity": 2},
    "squeegee": {"sku": "SQG-200", "name": "Rear squeegee kit", "quantity": 2},
    "hinge": {"sku": "HINGE-SET-4", "name": "Trash flap hinge set", "quantity": 1},
    "filter": {"sku": "FILTER-HEPA-1", "name": "HEPA filter replacement", "quantity": 2},
    "brush": {"sku": "BRUSH-SIDE-A", "name": "Side brush assembly", "quantity": 2},
}

RECOMMENDED_ACTIONS: dict[str, str] = {
    "consumable_reorder": "Bundle reorder with next route delivery and confirm quantity with site lead today.",
    "cleaning_quality_issue": "Inspect squeegee, water tank and cleaning path before the next shift. Dispatch tech if repeated.",
    "battery_or_power_issue": "Inspect charging dock alignment and battery health immediately. Replace battery if < 70%.",
    "mechanical_blockage": "Send technician with spare kit. Inspect debris source and lubricate affected assembly.",
    "sensor_error": "Run sensor self-diagnostic remotely. Schedule on-site calibration if error persists.",
    "navigation_issue": "Review floor map for obstacles. Re-run mapping routine or adjust path parameters.",
    "connectivity_issue": "Check local WiFi AP coverage at site. Restart robot network module remotely.",
    "general_issue": "Route to operations triage. Request photo documentation from technician.",
}


def _rule_based_classify(raw_text: str) -> dict[str, Any]:
    lowered = raw_text.lower()

    # Problem type
    problem_type = "general_issue"
    for keyword, ptype in PROBLEM_MAP.items():
        if keyword in lowered:
            problem_type = ptype
            break

    # Priority
    priority = "medium"
    for terms, p in PRIORITY_RULES:
        if any(t in lowered for t in terms):
            priority = p
            break

    # Reorder items
    reorder_items = []
    if problem_type == "consumable_reorder":
        for keyword, item in REORDER_MAP.items():
            if keyword in lowered:
                reorder_items.append(dict(item))

    return {
        "normalized_problem_type": problem_type,
        "priority": priority,
        "reorder_items": reorder_items,
        "recommended_action": RECOMMENDED_ACTIONS.get(problem_type, RECOMMENDED_ACTIONS["general_issue"]),
        "ai_summary": f"[Rule-based] {problem_type.replace('_', ' ').title()} detected via keyword analysis.",
        "confidence": 0.7,
        "method": "rule_based",
    }


# ─── Claude API path ──────────────────────────────────────────────────────────

_CLASSIFY_TOOL = {
    "name": "classify_field_report",
    "description": (
        "Classify a field technician's report from a cleaning/robotics operation. "
        "Extract structured data from the free-text report."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "normalized_problem_type": {
                "type": "string",
                "enum": [
                    "consumable_reorder", "cleaning_quality_issue",
                    "battery_or_power_issue", "mechanical_blockage",
                    "sensor_error", "navigation_issue", "connectivity_issue",
                    "general_issue"
                ],
                "description": "The standardized category that best describes the problem."
            },
            "priority": {
                "type": "string",
                "enum": ["low", "medium", "high", "critical"],
                "description": "Operational urgency of this report."
            },
            "reorder_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "sku": {"type": "string"},
                        "name": {"type": "string"},
                        "quantity": {"type": "integer"}
                    },
                    "required": ["sku", "name", "quantity"]
                },
                "description": "Parts or consumables that need to be reordered (if any)."
            },
            "recommended_action": {
                "type": "string",
                "description": "A concrete, 1-2 sentence operational recommendation."
            },
            "ai_summary": {
                "type": "string",
                "description": "A brief, professional summary of the issue for the ops dashboard."
            },
            "confidence": {
                "type": "number",
                "description": "Confidence score 0-1 for the classification."
            }
        },
        "required": [
            "normalized_problem_type", "priority", "reorder_items",
            "recommended_action", "ai_summary", "confidence"
        ]
    }
}

_SYSTEM_PROMPT = """You are an expert operations AI for a robotic cleaning fleet company.
Your job is to classify field reports from technicians (often non-technical) into structured data.
Be practical, direct, and operational. Avoid corporate language.
When in doubt about priority, err on the side of higher urgency."""


async def classify_with_claude(raw_text: str) -> dict[str, Any]:
    """Use Claude API to classify. Falls back to rule-based if key not set."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        return _rule_based_classify(raw_text)

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=1024,
            system=_SYSTEM_PROMPT,
            tools=[_CLASSIFY_TOOL],
            tool_choice={"type": "tool", "name": "classify_field_report"},
            messages=[
                {
                    "role": "user",
                    "content": f"Please classify this field report:\n\n\"{raw_text}\""
                }
            ]
        )

        for block in response.content:
            if block.type == "tool_use" and block.name == "classify_field_report":
                result = block.input
                result["method"] = "claude_ai"
                return result

    except Exception as e:
        pass  # Fall through to rule-based

    return _rule_based_classify(raw_text)


def classify_sync(raw_text: str) -> dict[str, Any]:
    """Synchronous wrapper for use outside async context."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, classify_with_claude(raw_text))
                return future.result(timeout=10)
        return loop.run_until_complete(classify_with_claude(raw_text))
    except Exception:
        return _rule_based_classify(raw_text)
