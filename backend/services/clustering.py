"""
Report clustering and deduplication logic.
Groups reports by company + problem_type, detects near-duplicates.
"""
from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any


PRIORITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}


def build_group_key(company_id: str, problem_type: str) -> str:
    """Canonical key for grouping similar reports."""
    return f"{company_id}::{problem_type}"


def is_near_duplicate(text_a: str, text_b: str, threshold: float = 0.72) -> bool:
    """Fuzzy similarity check – catches rephrased duplicates."""
    ratio = SequenceMatcher(None, text_a.lower(), text_b.lower()).ratio()
    return ratio >= threshold


def cluster_reports(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Group a flat list of field_reports by duplicate_group_key.
    Returns sorted cluster summaries (highest priority first).
    """
    groups: dict[str, list[dict]] = {}
    for report in reports:
        key = report.get("duplicate_group_key") or build_group_key(
            report.get("company_id", "unknown"),
            report.get("normalized_problem_type", "general_issue")
        )
        groups.setdefault(key, []).append(report)

    clusters = []
    for key, items in groups.items():
        # pick the item with highest priority as representative
        top = max(items, key=lambda r: PRIORITY_RANK.get(r.get("priority", "low"), 0))
        total_units = sum(
            sum(i.get("quantity", 0) for i in r.get("reorder_items", []))
            for r in items
        )
        latest = max((r.get("created_at", "") for r in items), default="")
        clusters.append({
            "cluster_key": key,
            "company_name": top.get("company_name", ""),
            "problem_type": top.get("normalized_problem_type", ""),
            "priority": top.get("priority", "medium"),
            "report_count": len(items),
            "site_names": sorted({r.get("site_name", "") for r in items}),
            "robot_ids": sorted({r.get("robot_id", "") for r in items if r.get("robot_id")}),
            "reorder_units": total_units,
            "recommended_action": top.get("recommended_action", ""),
            "latest_report_at": latest,
        })

    return sorted(
        clusters,
        key=lambda c: (PRIORITY_RANK.get(c["priority"], 0), c["report_count"]),
        reverse=True
    )


def find_duplicates_in_db(new_text: str, new_group_key: str, existing_reports: list[dict]) -> list[str]:
    """
    Given a new report's text and group key, return IDs of existing
    reports that are likely duplicates.
    """
    same_group = [r for r in existing_reports if r.get("duplicate_group_key") == new_group_key]
    dupe_ids = []
    for r in same_group:
        if is_near_duplicate(new_text, r.get("raw_text", "")):
            dupe_ids.append(r["id"])
    return dupe_ids
