"""Export helpers for dashboard and Slack demo output."""

from __future__ import annotations

import csv
import io
import json
from typing import Any


def export_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, indent=2)


def export_reports_csv(reports: list[dict[str, Any]]) -> str:
    if not reports:
        return ""

    output = io.StringIO()
    fieldnames = [
        "id",
        "company_name",
        "site_name",
        "robot_id",
        "robot_model",
        "technician_name",
        "channel",
        "normalized_problem_type",
        "priority",
        "status",
        "created_at",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for report in reports:
        writer.writerow({name: report.get(name, "") for name in fieldnames})
    return output.getvalue()


def export_slack_message(summary: dict[str, Any], digest_lines: list[str]) -> str:
    header = (
        f"*Field Ops Digest*\n"
        f"Open reports: {summary['open_reports']} | Critical: {summary['critical_reports']} | "
        f"Reorders: {summary['reorder_line_items']}"
    )
    if not digest_lines:
        return header
    return header + "\n" + "\n".join(f"- {line}" for line in digest_lines)
