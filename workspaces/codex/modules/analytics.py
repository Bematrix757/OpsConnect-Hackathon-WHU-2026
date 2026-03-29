"""Analytics helpers for the field-ops pilot dashboard."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def summarize_field_operations(dataset: dict[str, Any]) -> dict[str, Any]:
    reports = dataset.get("field_reports", [])
    robots = dataset.get("robots", [])
    incidents = dataset.get("incidents", [])

    by_priority = Counter(report["priority"] for report in reports)
    open_reports = [report for report in reports if report["status"] != "resolved"]
    reorders = sum(len(report.get("reorder_items", [])) for report in reports)
    avg_uptime = round(sum(robot["uptime_percent"] for robot in robots) / max(len(robots), 1), 1)

    return {
        "total_reports": len(reports),
        "open_reports": len(open_reports),
        "critical_reports": by_priority.get("critical", 0),
        "high_priority_reports": by_priority.get("high", 0),
        "reorder_line_items": reorders,
        "avg_robot_uptime": avg_uptime,
        "active_sites": len({report["site_name"] for report in reports}),
        "incidents_logged": len(incidents),
    }


def cluster_reports(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for report in dataset.get("field_reports", []):
        groups[report["duplicate_group_key"]].append(report)

    clusters = []
    priority_rank = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    for key, items in groups.items():
        top_priority = sorted(items, key=lambda item: priority_rank.get(item["priority"], 0), reverse=True)[0]["priority"]
        reorder_units = sum(sum(line["quantity"] for line in item.get("reorder_items", [])) for item in items)
        clusters.append(
            {
                "cluster_key": key,
                "company_name": items[0]["company_name"],
                "problem_type": items[0]["normalized_problem_type"],
                "priority": top_priority,
                "report_count": len(items),
                "site_names": sorted({item["site_name"] for item in items}),
                "robot_ids": sorted({item["robot_id"] for item in items}),
                "reorder_units": reorder_units,
                "recommended_action": items[0]["recommended_action"],
            }
        )
    return sorted(clusters, key=lambda item: (priority_rank.get(item["priority"], 0), item["report_count"]), reverse=True)


def slack_digest(dataset: dict[str, Any]) -> list[str]:
    clusters = cluster_reports(dataset)[:5]
    lines = []
    for cluster in clusters:
        lines.append(
            f"[{cluster['priority'].upper()}] {cluster['company_name']} - {cluster['problem_type']} "
            f"({cluster['report_count']} reports / {cluster['reorder_units']} units)"
        )
    return lines
