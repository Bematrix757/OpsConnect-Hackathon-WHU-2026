"""Generate realistic mock datasets for the field-ops demo.

This module stays self-contained so the backend can import it directly later.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from random import Random
from typing import Any


SEED = 20260329


def _iso_hours_ago(hours: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).replace(microsecond=0).isoformat()


def build_mock_dataset(seed: int = SEED) -> dict[str, Any]:
    rng = Random(seed)

    companies = [
        {"id": "company-001", "name": "Sparkle Facilities GmbH", "segment": "Office Cleaning", "slack_channel": "#sparkle-ops"},
        {"id": "company-002", "name": "MediClean Services", "segment": "Healthcare", "slack_channel": "#mediclean-hotline"},
        {"id": "company-003", "name": "RetailShine Nord", "segment": "Retail", "slack_channel": "#retailshine-alerts"},
    ]

    users = [
        {"id": "user-001", "name": "Ralf M.", "role": "Technician", "company_id": "company-001", "preferred_channel": "qr"},
        {"id": "user-002", "name": "Aylin K.", "role": "Area Lead", "company_id": "company-001", "preferred_channel": "app"},
        {"id": "user-003", "name": "Thomas B.", "role": "Technician", "company_id": "company-002", "preferred_channel": "whatsapp"},
        {"id": "user-004", "name": "Julia S.", "role": "Ops Manager", "company_id": "company-003", "preferred_channel": "dashboard"},
    ]

    robots = [
        {
            "id": "robot-001",
            "model": "FML-S300",
            "firmware_version": "2.4.1",
            "deployment_id": "deployment-001",
            "status": "maintenance",
            "industry": "office",
            "location": "Cologne, Germany",
            "uptime_percent": 91.2,
            "last_maintenance": _iso_hours_ago(240),
            "installed_date": "2025-09-03T08:00:00+00:00",
            "sensor_count": 12,
            "battery_health": 86.1,
        },
        {
            "id": "robot-002",
            "model": "FML-X200",
            "firmware_version": "3.0.2",
            "deployment_id": "deployment-002",
            "status": "active",
            "industry": "healthcare",
            "location": "Bonn, Germany",
            "uptime_percent": 97.8,
            "last_maintenance": _iso_hours_ago(144),
            "installed_date": "2025-11-22T08:00:00+00:00",
            "sensor_count": 16,
            "battery_health": 92.5,
        },
        {
            "id": "robot-003",
            "model": "FML-A100",
            "firmware_version": "1.9.9",
            "deployment_id": "deployment-003",
            "status": "offline",
            "industry": "retail",
            "location": "Dusseldorf, Germany",
            "uptime_percent": 82.4,
            "last_maintenance": _iso_hours_ago(330),
            "installed_date": "2025-05-13T08:00:00+00:00",
            "sensor_count": 10,
            "battery_health": 78.3,
        },
    ]

    deployments = [
        {
            "id": "deployment-001",
            "client_name": "Sparkle Facilities GmbH",
            "client_industry": "office",
            "location": "Cologne HQ",
            "robot_count": 11,
            "start_date": "2025-09-01T08:00:00+00:00",
            "contract_end": "2027-09-01T08:00:00+00:00",
            "status": "active",
            "monthly_revenue": 18200.0,
        },
        {
            "id": "deployment-002",
            "client_name": "MediClean Services",
            "client_industry": "healthcare",
            "location": "Bonn Klinikverbund",
            "robot_count": 7,
            "start_date": "2025-11-15T08:00:00+00:00",
            "contract_end": "2027-11-15T08:00:00+00:00",
            "status": "active",
            "monthly_revenue": 12750.0,
        },
        {
            "id": "deployment-003",
            "client_name": "RetailShine Nord",
            "client_industry": "retail",
            "location": "Dusseldorf Arcaden",
            "robot_count": 14,
            "start_date": "2025-04-22T08:00:00+00:00",
            "contract_end": "2027-04-22T08:00:00+00:00",
            "status": "active",
            "monthly_revenue": 22100.0,
        },
    ]

    report_templates = [
        {
            "summary": "Pads are worn out, need reorder",
            "normalized_problem_type": "consumable_reorder",
            "priority": "medium",
            "recommended_action": "Bundle reorder with next route and confirm quantity today.",
            "reorder_items": [{"sku": "PAD-17-BLUE", "name": "Blue scrub pad", "quantity": 12}],
            "channel": "qr",
        },
        {
            "summary": "Robot leaves water streaks after lobby run",
            "normalized_problem_type": "cleaning_quality_issue",
            "priority": "high",
            "recommended_action": "Check squeegee and dirty water tank, dispatch maintenance if repeated.",
            "reorder_items": [{"sku": "SQG-200", "name": "Rear squeegee kit", "quantity": 2}],
            "channel": "whatsapp",
        },
        {
            "summary": "Battery warning, robot stops before floor is done",
            "normalized_problem_type": "battery_or_power_issue",
            "priority": "critical",
            "recommended_action": "Inspect charging dock alignment and battery health immediately.",
            "reorder_items": [],
            "channel": "app",
        },
        {
            "summary": "Trash flap jammed again on unit near entrance",
            "normalized_problem_type": "mechanical_blockage",
            "priority": "high",
            "recommended_action": "Send technician with hinge kit and inspect debris source at site.",
            "reorder_items": [{"sku": "HINGE-SET-4", "name": "Trash flap hinge set", "quantity": 1}],
            "channel": "whatsapp",
        },
        {
            "summary": "Need detergent refill and warning sticker roll",
            "normalized_problem_type": "consumable_reorder",
            "priority": "low",
            "recommended_action": "Include in weekly route restock.",
            "reorder_items": [
                {"sku": "DET-NEUTRAL-5L", "name": "Neutral detergent 5L", "quantity": 3},
                {"sku": "STICKER-CAUTION", "name": "Caution floor sticker roll", "quantity": 2},
            ],
            "channel": "qr",
        },
    ]

    incidents = []
    maintenance_logs = []
    field_reports = []

    for index in range(9):
        template = report_templates[index % len(report_templates)]
        company = companies[index % len(companies)]
        robot = robots[index % len(robots)]
        user = users[index % len(users)]
        created_hours = 3 + index * 7
        report_id = f"report-{index + 1:03d}"
        duplicates = 1 + (1 if template["normalized_problem_type"] == "consumable_reorder" and index % 2 == 0 else 0)
        field_reports.append(
            {
                "id": report_id,
                "company_id": company["id"],
                "company_name": company["name"],
                "site_name": deployments[index % len(deployments)]["location"],
                "robot_id": robot["id"],
                "robot_model": robot["model"],
                "user_id": user["id"],
                "technician_name": user["name"],
                "channel": template["channel"],
                "raw_text": template["summary"],
                "normalized_problem_type": template["normalized_problem_type"],
                "priority": template["priority"],
                "status": "open" if index < 6 else "triaged",
                "photo_urls": [f"https://example.com/demo/{report_id}.jpg"] if template["channel"] != "qr" else [],
                "reorder_items": template["reorder_items"],
                "recommended_action": template["recommended_action"],
                "duplicate_group_key": f"{company['id']}::{template['normalized_problem_type']}",
                "duplicate_count": duplicates,
                "ai_summary": f"{template['summary']}. AI standardized the issue for routing and stock planning.",
                "created_at": _iso_hours_ago(created_hours),
                "last_update_at": _iso_hours_ago(created_hours - 1),
            }
        )
        incidents.append(
            {
                "id": f"incident-{index + 1:03d}",
                "robot_id": robot["id"],
                "severity": template["priority"] if template["priority"] != "low" else "medium",
                "description": template["summary"],
                "resolution": None if index < 5 else "Scheduled site visit",
                "created_at": _iso_hours_ago(created_hours),
                "resolved_at": None if index < 5 else _iso_hours_ago(created_hours - 2),
                "downtime_hours": round(rng.uniform(0.5, 7.0), 1),
            }
        )
        maintenance_logs.append(
            {
                "id": f"maint-{index + 1:03d}",
                "robot_id": robot["id"],
                "type": "corrective" if template["priority"] in {"high", "critical"} else "preventive",
                "description": template["summary"],
                "cost": round(rng.uniform(40, 420), 2),
                "duration_hours": round(rng.uniform(0.3, 2.5), 1),
                "date": _iso_hours_ago(created_hours - 4),
                "technician": user["name"],
            }
        )

    return {
        "users": users,
        "companies": companies,
        "robots": robots,
        "deployments": deployments,
        "maintenance_logs": maintenance_logs,
        "incidents": incidents,
        "field_reports": field_reports,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(build_mock_dataset(), indent=2))
