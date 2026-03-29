"""Normalization helpers for low-tech intake channels."""

from __future__ import annotations

from typing import Any


PROBLEM_MAP = {
    "pad": "consumable_reorder",
    "detergent": "consumable_reorder",
    "sticker": "consumable_reorder",
    "water": "cleaning_quality_issue",
    "streak": "cleaning_quality_issue",
    "battery": "battery_or_power_issue",
    "charge": "battery_or_power_issue",
    "jam": "mechanical_blockage",
    "blocked": "mechanical_blockage",
}


def normalize_message(raw_text: str, channel: str, company_name: str, technician_name: str) -> dict[str, Any]:
    lowered = raw_text.lower()
    normalized_problem_type = "general_issue"
    for term, normalized in PROBLEM_MAP.items():
        if term in lowered:
            normalized_problem_type = normalized
            break

    priority = "medium"
    if any(term in lowered for term in ("urgent", "stopped", "stop", "battery", "cannot run")):
        priority = "critical"
    elif any(term in lowered for term in ("again", "jam", "blocked", "water", "streak")):
        priority = "high"
    elif any(term in lowered for term in ("need", "reorder", "refill")):
        priority = "low" if normalized_problem_type == "consumable_reorder" else "medium"

    reorder_items = []
    if normalized_problem_type == "consumable_reorder":
        if "pad" in lowered:
            reorder_items.append({"sku": "PAD-17-BLUE", "name": "Blue scrub pad", "quantity": 6})
        if "detergent" in lowered:
            reorder_items.append({"sku": "DET-NEUTRAL-5L", "name": "Neutral detergent 5L", "quantity": 2})

    recommended_action = {
        "consumable_reorder": "Merge into the next delivery batch and confirm quantity with the site lead.",
        "cleaning_quality_issue": "Check cleaning path, squeegee, and tank condition before the next shift.",
        "battery_or_power_issue": "Inspect dock position and battery health immediately.",
        "mechanical_blockage": "Review the affected mechanical assembly and dispatch a spare kit if repeated.",
        "general_issue": "Route to operations triage for manual review.",
    }[normalized_problem_type]

    return {
        "channel": channel,
        "company_name": company_name,
        "technician_name": technician_name,
        "raw_text": raw_text,
        "normalized_problem_type": normalized_problem_type,
        "priority": priority,
        "reorder_items": reorder_items,
        "recommended_action": recommended_action,
        "ai_summary": f"{technician_name} reported a {normalized_problem_type.replace('_', ' ')} via {channel}.",
    }


def build_dashboard_rows(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for report in reports:
        rows.append(
            {
                "company": report["company_name"],
                "technician": report["technician_name"],
                "robot": report["robot_model"],
                "issue": report["normalized_problem_type"],
                "priority": report["priority"],
                "status": report["status"],
                "channel": report["channel"],
                "timestamp": report["created_at"],
            }
        )
    return rows
