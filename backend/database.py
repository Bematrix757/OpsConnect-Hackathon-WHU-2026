"""
SQLite database layer for the FieldReport backend.
Seeds itself from shared/data/mock_data.json on first run.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Optional

# ─── Paths ────────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent
REPO_ROOT = BASE_DIR.parent
DB_PATH = BASE_DIR / "fieldreport.db"
MOCK_DATA_PATH = REPO_ROOT / "workspaces" / "codex" / "modules" / "mock_data.json"


# ─── Connection helper ────────────────────────────────────────────────────────

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


# ─── Schema creation ──────────────────────────────────────────────────────────

DDL = """
CREATE TABLE IF NOT EXISTS companies (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    segment     TEXT,
    slack_channel TEXT
);

CREATE TABLE IF NOT EXISTS users (
    id                TEXT PRIMARY KEY,
    name              TEXT NOT NULL,
    role              TEXT,
    company_id        TEXT,
    preferred_channel TEXT,
    FOREIGN KEY (company_id) REFERENCES companies(id)
);

CREATE TABLE IF NOT EXISTS robots (
    id                TEXT PRIMARY KEY,
    model             TEXT NOT NULL,
    firmware_version  TEXT,
    deployment_id     TEXT,
    status            TEXT DEFAULT 'active',
    industry          TEXT,
    location          TEXT,
    uptime_percent    REAL DEFAULT 99.0,
    last_maintenance  TEXT,
    installed_date    TEXT,
    sensor_count      INTEGER DEFAULT 8,
    battery_health    REAL DEFAULT 100.0
);

CREATE TABLE IF NOT EXISTS deployments (
    id               TEXT PRIMARY KEY,
    client_name      TEXT NOT NULL,
    client_industry  TEXT,
    location         TEXT,
    robot_count      INTEGER DEFAULT 1,
    start_date       TEXT,
    contract_end     TEXT,
    status           TEXT DEFAULT 'active',
    monthly_revenue  REAL DEFAULT 0.0
);

CREATE TABLE IF NOT EXISTS maintenance_logs (
    id             TEXT PRIMARY KEY,
    robot_id       TEXT NOT NULL,
    type           TEXT,
    description    TEXT,
    cost           REAL DEFAULT 0.0,
    duration_hours REAL DEFAULT 0.0,
    date           TEXT,
    technician     TEXT,
    FOREIGN KEY (robot_id) REFERENCES robots(id)
);

CREATE TABLE IF NOT EXISTS incidents (
    id             TEXT PRIMARY KEY,
    robot_id       TEXT NOT NULL,
    severity       TEXT,
    description    TEXT,
    resolution     TEXT,
    created_at     TEXT,
    resolved_at    TEXT,
    downtime_hours REAL DEFAULT 0.0,
    FOREIGN KEY (robot_id) REFERENCES robots(id)
);

CREATE TABLE IF NOT EXISTS field_reports (
    id                     TEXT PRIMARY KEY,
    company_id             TEXT,
    company_name           TEXT,
    site_name              TEXT,
    robot_id               TEXT,
    robot_model            TEXT,
    user_id                TEXT,
    technician_name        TEXT,
    channel                TEXT,
    raw_text               TEXT,
    normalized_problem_type TEXT DEFAULT 'general_issue',
    priority               TEXT DEFAULT 'medium',
    status                 TEXT DEFAULT 'open',
    photo_urls             TEXT DEFAULT '[]',
    reorder_items          TEXT DEFAULT '[]',
    recommended_action     TEXT DEFAULT '',
    duplicate_group_key    TEXT DEFAULT '',
    duplicate_count        INTEGER DEFAULT 1,
    ai_summary             TEXT DEFAULT '',
    created_at             TEXT,
    last_update_at         TEXT
);

CREATE INDEX IF NOT EXISTS idx_reports_status   ON field_reports(status);
CREATE INDEX IF NOT EXISTS idx_reports_priority ON field_reports(priority);
CREATE INDEX IF NOT EXISTS idx_reports_company  ON field_reports(company_id);
CREATE INDEX IF NOT EXISTS idx_reports_channel  ON field_reports(channel);
CREATE INDEX IF NOT EXISTS idx_reports_dup_key  ON field_reports(duplicate_group_key);

CREATE TABLE IF NOT EXISTS whatsapp_messages (
    id           TEXT PRIMARY KEY,
    phone        TEXT NOT NULL,
    profile_name TEXT DEFAULT '',
    direction    TEXT NOT NULL CHECK(direction IN ('inbound', 'outbound')),
    body         TEXT NOT NULL,
    created_at   TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_wa_phone      ON whatsapp_messages(phone);
CREATE INDEX IF NOT EXISTS idx_wa_created_at ON whatsapp_messages(created_at);
"""


def init_db() -> None:
    """Create tables and seed from mock data if the DB is fresh."""
    conn = get_conn()
    conn.executescript(DDL)
    conn.commit()

    # seed only if field_reports table is empty
    cur = conn.execute("SELECT COUNT(*) FROM field_reports")
    if cur.fetchone()[0] == 0:
        _seed(conn)

    conn.close()


def _seed(conn: sqlite3.Connection) -> None:
    """Load mock_data.json into the DB."""
    if not MOCK_DATA_PATH.exists():
        return

    with open(MOCK_DATA_PATH) as f:
        data = json.load(f)

    # Companies
    for item in data.get("companies", []):
        conn.execute(
            "INSERT OR IGNORE INTO companies VALUES (?,?,?,?)",
            (item["id"], item["name"], item["segment"], item["slack_channel"])
        )

    # Users
    for item in data.get("users", []):
        conn.execute(
            "INSERT OR IGNORE INTO users VALUES (?,?,?,?,?)",
            (item["id"], item["name"], item["role"], item["company_id"], item["preferred_channel"])
        )

    # Robots
    for item in data.get("robots", []):
        conn.execute(
            "INSERT OR IGNORE INTO robots VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                item["id"], item["model"], item.get("firmware_version", "1.0.0"),
                item.get("deployment_id"), item.get("status", "active"),
                item.get("industry", ""), item.get("location", ""),
                item.get("uptime_percent", 99.0), item.get("last_maintenance"),
                item.get("installed_date"), item.get("sensor_count", 8),
                item.get("battery_health", 100.0)
            )
        )

    # Deployments
    for item in data.get("deployments", []):
        conn.execute(
            "INSERT OR IGNORE INTO deployments VALUES (?,?,?,?,?,?,?,?,?)",
            (
                item["id"], item["client_name"], item.get("client_industry", ""),
                item.get("location", ""), item.get("robot_count", 1),
                item.get("start_date"), item.get("contract_end"),
                item.get("status", "active"), item.get("monthly_revenue", 0.0)
            )
        )

    # Maintenance logs
    for item in data.get("maintenance_logs", []):
        conn.execute(
            "INSERT OR IGNORE INTO maintenance_logs VALUES (?,?,?,?,?,?,?,?)",
            (
                item["id"], item["robot_id"], item["type"], item["description"],
                item.get("cost", 0.0), item.get("duration_hours", 0.0),
                item.get("date", ""), item.get("technician", "")
            )
        )

    # Incidents
    for item in data.get("incidents", []):
        conn.execute(
            "INSERT OR IGNORE INTO incidents VALUES (?,?,?,?,?,?,?,?)",
            (
                item["id"], item["robot_id"], item["severity"], item["description"],
                item.get("resolution"), item.get("created_at", ""),
                item.get("resolved_at"), item.get("downtime_hours", 0.0)
            )
        )

    # Field reports
    for item in data.get("field_reports", []):
        conn.execute(
            """INSERT OR IGNORE INTO field_reports VALUES
               (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                item["id"], item["company_id"], item["company_name"],
                item["site_name"], item.get("robot_id"), item.get("robot_model"),
                item.get("user_id"), item["technician_name"], item["channel"],
                item["raw_text"], item.get("normalized_problem_type", "general_issue"),
                item.get("priority", "medium"), item.get("status", "open"),
                json.dumps(item.get("photo_urls", [])),
                json.dumps(item.get("reorder_items", [])),
                item.get("recommended_action", ""), item.get("duplicate_group_key", ""),
                item.get("duplicate_count", 1), item.get("ai_summary", ""),
                item.get("created_at", ""), item.get("last_update_at", "")
            )
        )

    conn.commit()


# ─── Query helpers ────────────────────────────────────────────────────────────

def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def _parse_json_fields(row: dict, fields: list[str]) -> dict:
    for f in fields:
        if isinstance(row.get(f), str):
            try:
                row[f] = json.loads(row[f])
            except (json.JSONDecodeError, TypeError):
                row[f] = []
    return row


# ── Field Reports ─────────────────────────────────────────────────────────────

def get_all_reports(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    company_id: Optional[str] = None,
    channel: Optional[str] = None,
    limit: int = 100,
) -> list[dict]:
    conn = get_conn()
    query = "SELECT * FROM field_reports WHERE 1=1"
    params: list[Any] = []
    if status:
        query += " AND status = ?"
        params.append(status)
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    if company_id:
        query += " AND company_id = ?"
        params.append(company_id)
    if channel:
        query += " AND channel = ?"
        params.append(channel)
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    rows = [_parse_json_fields(_row_to_dict(r), ["photo_urls", "reorder_items"])
            for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows


def get_report_by_id(report_id: str) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM field_reports WHERE id = ?", (report_id,)).fetchone()
    conn.close()
    if not row:
        return None
    return _parse_json_fields(_row_to_dict(row), ["photo_urls", "reorder_items"])


def insert_report(report: dict) -> dict:
    conn = get_conn()
    conn.execute(
        """INSERT INTO field_reports VALUES
           (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            report["id"], report["company_id"], report["company_name"],
            report["site_name"], report.get("robot_id"), report.get("robot_model"),
            report.get("user_id"), report["technician_name"], report["channel"],
            report["raw_text"], report.get("normalized_problem_type", "general_issue"),
            report.get("priority", "medium"), report.get("status", "open"),
            json.dumps(report.get("photo_urls", [])),
            json.dumps(report.get("reorder_items", [])),
            report.get("recommended_action", ""),
            report.get("duplicate_group_key", ""),
            report.get("duplicate_count", 1),
            report.get("ai_summary", ""),
            report.get("created_at", ""), report.get("last_update_at", "")
        )
    )
    conn.commit()
    conn.close()
    return report


def update_report_status(report_id: str, status: str, resolution: Optional[str] = None) -> bool:
    from datetime import datetime
    conn = get_conn()
    conn.execute(
        "UPDATE field_reports SET status = ?, last_update_at = ? WHERE id = ?",
        (status, datetime.utcnow().isoformat(), report_id)
    )
    conn.commit()
    affected = conn.total_changes
    conn.close()
    return affected > 0


def count_duplicate_group(group_key: str) -> int:
    conn = get_conn()
    row = conn.execute(
        "SELECT COUNT(*) FROM field_reports WHERE duplicate_group_key = ?", (group_key,)
    ).fetchone()
    conn.close()
    return row[0] if row else 0


# ── Robots ────────────────────────────────────────────────────────────────────

def get_all_robots(status: Optional[str] = None) -> list[dict]:
    conn = get_conn()
    query = "SELECT * FROM robots"
    params: list[Any] = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
    rows = [_row_to_dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows


def get_robot_by_id(robot_id: str) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM robots WHERE id = ?", (robot_id,)).fetchone()
    conn.close()
    return _row_to_dict(row) if row else None


# ── Deployments ───────────────────────────────────────────────────────────────

def get_all_deployments() -> list[dict]:
    conn = get_conn()
    rows = [_row_to_dict(r) for r in conn.execute("SELECT * FROM deployments").fetchall()]
    conn.close()
    return rows


# ── Companies ─────────────────────────────────────────────────────────────────

def get_all_companies() -> list[dict]:
    conn = get_conn()
    rows = [_row_to_dict(r) for r in conn.execute("SELECT * FROM companies").fetchall()]
    conn.close()
    return rows


def get_company_by_id(company_id: str) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()
    conn.close()
    return _row_to_dict(row) if row else None


# ── Incidents ─────────────────────────────────────────────────────────────────

def get_all_incidents() -> list[dict]:
    conn = get_conn()
    rows = [_row_to_dict(r) for r in conn.execute("SELECT * FROM incidents ORDER BY created_at DESC").fetchall()]
    conn.close()
    return rows


# ── Maintenance logs ──────────────────────────────────────────────────────────

def get_maintenance_logs(robot_id: Optional[str] = None) -> list[dict]:
    conn = get_conn()
    if robot_id:
        rows = [_row_to_dict(r) for r in
                conn.execute("SELECT * FROM maintenance_logs WHERE robot_id = ? ORDER BY date DESC", (robot_id,)).fetchall()]
    else:
        rows = [_row_to_dict(r) for r in
                conn.execute("SELECT * FROM maintenance_logs ORDER BY date DESC").fetchall()]
    conn.close()
    return rows


# ── Analytics ─────────────────────────────────────────────────────────────────

def get_analytics_summary() -> dict:
    conn = get_conn()

    total = conn.execute("SELECT COUNT(*) FROM field_reports").fetchone()[0]
    open_r = conn.execute("SELECT COUNT(*) FROM field_reports WHERE status != 'resolved' AND status != 'closed'").fetchone()[0]
    critical = conn.execute("SELECT COUNT(*) FROM field_reports WHERE priority = 'critical'").fetchone()[0]
    high = conn.execute("SELECT COUNT(*) FROM field_reports WHERE priority = 'high'").fetchone()[0]
    reorder_rows = conn.execute("SELECT reorder_items FROM field_reports").fetchall()
    reorder_count = 0
    for row in reorder_rows:
        try:
            items = json.loads(row[0] or "[]")
            reorder_count += len(items)
        except Exception:
            pass
    robots = conn.execute("SELECT uptime_percent FROM robots").fetchall()
    avg_uptime = round(sum(r[0] for r in robots) / max(len(robots), 1), 1) if robots else 0.0
    sites = conn.execute("SELECT COUNT(DISTINCT site_name) FROM field_reports").fetchone()[0]
    incidents = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
    downtime = conn.execute("SELECT COALESCE(SUM(downtime_hours), 0) FROM incidents WHERE resolved_at IS NULL").fetchone()[0]
    revenue = conn.execute("SELECT COALESCE(SUM(monthly_revenue), 0) FROM deployments WHERE status = 'active'").fetchone()[0]

    conn.close()
    return {
        "total_reports": total,
        "open_reports": open_r,
        "critical_reports": critical,
        "high_priority_reports": high,
        "reorder_line_items": reorder_count,
        "avg_robot_uptime": avg_uptime,
        "active_sites": sites,
        "incidents_logged": incidents,
        "total_downtime_hours": round(downtime, 1),
        "monthly_revenue_at_risk": round(revenue, 2),
    }


def get_clusters() -> list[dict]:
    """Group field_reports by duplicate_group_key and aggregate."""
    conn = get_conn()
    rows = conn.execute(
        """SELECT duplicate_group_key, company_name, normalized_problem_type,
                  priority, recommended_action,
                  COUNT(*) as report_count,
                  GROUP_CONCAT(DISTINCT site_name) as sites,
                  GROUP_CONCAT(DISTINCT robot_id) as robot_ids,
                  MAX(created_at) as latest
           FROM field_reports
           WHERE duplicate_group_key != ''
           GROUP BY duplicate_group_key
           ORDER BY
             CASE priority WHEN 'critical' THEN 4 WHEN 'high' THEN 3
                           WHEN 'medium' THEN 2 ELSE 1 END DESC,
             report_count DESC"""
    ).fetchall()

    clusters = []
    for row in rows:
        d = _row_to_dict(row)
        reorder_rows = conn.execute(
            "SELECT reorder_items FROM field_reports WHERE duplicate_group_key = ?",
            (d["duplicate_group_key"],)
        ).fetchall()
        total_units = 0
        for rr in reorder_rows:
            try:
                items = json.loads(rr[0] or "[]")
                total_units += sum(i.get("quantity", 0) for i in items)
            except Exception:
                pass
        d["reorder_units"] = total_units
        d["site_names"] = sorted(set(d["sites"].split(",") if d["sites"] else []))
        d["robot_ids"] = sorted(set(filter(None, d["robot_ids"].split(",") if d["robot_ids"] else [])))
        del d["sites"]
        clusters.append(d)

    conn.close()
    return clusters


# ── WhatsApp conversations ────────────────────────────────────────────────────

def insert_whatsapp_message(msg: dict) -> dict:
    """Persist a single WhatsApp message (inbound or outbound)."""
    conn = get_conn()
    conn.execute(
        "INSERT INTO whatsapp_messages VALUES (?,?,?,?,?,?)",
        (
            msg["id"], msg["phone"], msg.get("profile_name", ""),
            msg["direction"], msg["body"], msg["created_at"],
        ),
    )
    conn.commit()
    conn.close()
    return msg


def get_whatsapp_conversations() -> list[dict]:
    """
    Return one entry per phone number with the last message preview,
    ordered by most recent activity.
    """
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT phone, profile_name,
               MAX(created_at) AS last_at,
               COUNT(*) AS message_count,
               (SELECT body FROM whatsapp_messages w2
                WHERE w2.phone = w1.phone
                ORDER BY created_at DESC LIMIT 1) AS last_message,
               (SELECT direction FROM whatsapp_messages w3
                WHERE w3.phone = w1.phone
                ORDER BY created_at DESC LIMIT 1) AS last_direction
        FROM whatsapp_messages w1
        GROUP BY phone
        ORDER BY last_at DESC
        LIMIT 50
        """
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get_whatsapp_thread(phone: str) -> list[dict]:
    """Return all messages for a single phone number, oldest first."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM whatsapp_messages WHERE phone = ? ORDER BY created_at ASC",
        (phone,),
    ).fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def db_total_records() -> int:
    conn = get_conn()
    n = conn.execute(
        "SELECT (SELECT COUNT(*) FROM field_reports) + (SELECT COUNT(*) FROM robots) + "
        "(SELECT COUNT(*) FROM incidents)"
    ).fetchone()[0]
    conn.close()
    return n
