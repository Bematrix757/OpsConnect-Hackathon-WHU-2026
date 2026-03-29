"""
Analytics routes.

GET /api/analytics/summary    – KPI summary
GET /api/analytics/fleet      – Fleet-level stats
GET /api/analytics/slack      – Slack digest lines (preview)
POST /api/analytics/slack/send – Push digest to Slack
GET /api/analytics/predictions – Predictive maintenance alerts
"""
from __future__ import annotations

from fastapi import APIRouter

from backend.database import get_analytics_summary, get_clusters, get_all_robots
from backend.services.slack_service import send_slack_digest, build_digest_payload

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/summary")
def analytics_summary():
    return get_analytics_summary()


@router.get("/fleet")
def fleet_analytics():
    """Fleet-level stats aligned to original api.json contract."""
    robots = get_all_robots()
    total = len(robots)
    active = sum(1 for r in robots if r["status"] == "active")
    avg_uptime = round(sum(r["uptime_percent"] for r in robots) / max(total, 1), 1)
    maintenance = sum(1 for r in robots if r["status"] == "maintenance")
    offline = sum(1 for r in robots if r["status"] == "offline")
    industries = len({r["industry"] for r in robots if r.get("industry")})
    avg_battery = round(sum(r.get("battery_health", 100) for r in robots) / max(total, 1), 1)

    return {
        "total_robots": total,
        "active_robots": active,
        "maintenance_robots": maintenance,
        "offline_robots": offline,
        "avg_uptime": avg_uptime,
        "avg_battery_health": avg_battery,
        "industries_served": industries,
        "incidents_this_month": get_analytics_summary().get("incidents_logged", 0),
        "maintenance_due": maintenance,
    }


@router.get("/slack")
def slack_preview():
    """Return the Slack digest lines as JSON (preview without sending)."""
    clusters = get_clusters()
    summary = get_analytics_summary()
    payload = build_digest_payload(clusters, summary)
    # Return human-readable lines
    lines = []
    for cluster in clusters[:5]:
        lines.append({
            "priority": cluster.get("priority"),
            "company": cluster.get("company_name"),
            "problem_type": cluster.get("problem_type"),
            "report_count": cluster.get("report_count"),
            "reorder_units": cluster.get("reorder_units", 0),
            "action": cluster.get("recommended_action"),
        })
    return {"digest_lines": lines, "summary": summary}


@router.post("/slack/send")
async def send_digest():
    """Trigger a Slack digest send. Returns status."""
    clusters = get_clusters()
    summary = get_analytics_summary()
    result = await send_slack_digest(clusters, summary)
    return result


@router.get("/predictions")
def maintenance_predictions():
    """Predictive maintenance alerts based on battery health and uptime."""
    robots = get_all_robots()
    predictions = []
    for robot in robots:
        battery = robot.get("battery_health", 100)
        uptime = robot.get("uptime_percent", 100)

        if battery < 70:
            urgency = "critical"
            prediction = "Battery health critical — imminent failure risk"
            action = "Replace battery module within 48 hours"
        elif battery < 80:
            urgency = "high"
            prediction = "Battery degradation detected — performance impacted"
            action = "Schedule battery inspection within 1 week"
        elif uptime < 85:
            urgency = "high"
            prediction = "Low uptime pattern suggests recurring issue"
            action = "Dispatch technician for diagnostic review"
        elif uptime < 92:
            urgency = "medium"
            prediction = "Uptime trending below target — monitor closely"
            action = "Review last 5 maintenance logs and check error codes"
        else:
            continue  # healthy — don't include in predictions

        confidence = round(
            min(0.99, 0.5 + (100 - battery) / 100 * 0.6 + (100 - uptime) / 100 * 0.4), 2
        )

        predictions.append({
            "robot_id": robot["id"],
            "robot_model": robot["model"],
            "location": robot.get("location", ""),
            "prediction": prediction,
            "confidence": confidence,
            "recommended_action": action,
            "urgency": urgency,
            "battery_health": battery,
            "uptime_percent": uptime,
        })

    return sorted(predictions, key=lambda x: ["low", "medium", "high", "critical"].index(x["urgency"]), reverse=True)
