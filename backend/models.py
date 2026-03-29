"""
Pydantic data models for the FieldReport backend.
These mirror shared/contracts/data.json and extend it with field-ops concepts.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
import uuid


# ─── Enumerations ─────────────────────────────────────────────────────────────

class RobotStatus(str, Enum):
    active = "active"
    maintenance = "maintenance"
    offline = "offline"
    decommissioned = "decommissioned"

class DeploymentStatus(str, Enum):
    active = "active"
    planned = "planned"
    completed = "completed"
    suspended = "suspended"

class MaintenanceType(str, Enum):
    preventive = "preventive"
    corrective = "corrective"
    emergency = "emergency"

class Severity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class ReportStatus(str, Enum):
    open = "open"
    triaged = "triaged"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"

class IntakeChannel(str, Enum):
    qr = "qr"
    whatsapp = "whatsapp"
    app = "app"
    dashboard = "dashboard"
    api = "api"

class ProblemType(str, Enum):
    consumable_reorder = "consumable_reorder"
    cleaning_quality_issue = "cleaning_quality_issue"
    battery_or_power_issue = "battery_or_power_issue"
    mechanical_blockage = "mechanical_blockage"
    sensor_error = "sensor_error"
    navigation_issue = "navigation_issue"
    connectivity_issue = "connectivity_issue"
    general_issue = "general_issue"


# ─── Sub-models ────────────────────────────────────────────────────────────────

class ReorderItem(BaseModel):
    sku: str
    name: str
    quantity: int = 1


# ─── Core domain models ────────────────────────────────────────────────────────

class Robot(BaseModel):
    id: str = Field(default_factory=lambda: f"robot-{uuid.uuid4().hex[:6]}")
    model: str
    firmware_version: str = "1.0.0"
    deployment_id: Optional[str] = None
    status: RobotStatus = RobotStatus.active
    industry: str
    location: str
    uptime_percent: float = 99.0
    last_maintenance: Optional[datetime] = None
    installed_date: Optional[datetime] = None
    sensor_count: int = 8
    battery_health: float = 100.0


class Deployment(BaseModel):
    id: str = Field(default_factory=lambda: f"deployment-{uuid.uuid4().hex[:6]}")
    client_name: str
    client_industry: str
    location: str
    robot_count: int = 1
    start_date: Optional[datetime] = None
    contract_end: Optional[datetime] = None
    status: DeploymentStatus = DeploymentStatus.active
    monthly_revenue: float = 0.0


class Company(BaseModel):
    id: str
    name: str
    segment: str
    slack_channel: str


class User(BaseModel):
    id: str
    name: str
    role: str
    company_id: str
    preferred_channel: str


class MaintenanceLog(BaseModel):
    id: str = Field(default_factory=lambda: f"maint-{uuid.uuid4().hex[:6]}")
    robot_id: str
    type: MaintenanceType
    description: str
    cost: float = 0.0
    duration_hours: float = 0.0
    date: datetime = Field(default_factory=datetime.utcnow)
    technician: str


class Incident(BaseModel):
    id: str = Field(default_factory=lambda: f"incident-{uuid.uuid4().hex[:6]}")
    robot_id: str
    severity: Severity
    description: str
    resolution: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    downtime_hours: float = 0.0


# ─── Field Report (core entity for this product) ─────────────────────────────

class FieldReport(BaseModel):
    id: str = Field(default_factory=lambda: f"report-{uuid.uuid4().hex[:8]}")
    company_id: str
    company_name: str
    site_name: str
    robot_id: Optional[str] = None
    robot_model: Optional[str] = None
    user_id: Optional[str] = None
    technician_name: str
    channel: IntakeChannel
    raw_text: str
    normalized_problem_type: ProblemType = ProblemType.general_issue
    priority: Severity = Severity.medium
    status: ReportStatus = ReportStatus.open
    photo_urls: list[str] = []
    reorder_items: list[ReorderItem] = []
    recommended_action: str = ""
    duplicate_group_key: str = ""
    duplicate_count: int = 1
    ai_summary: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_update_at: datetime = Field(default_factory=datetime.utcnow)


# ─── Request / Response models ────────────────────────────────────────────────

class IntakeRequest(BaseModel):
    """Incoming report from any channel (QR, WhatsApp, App, API)."""
    raw_text: str
    channel: IntakeChannel = IntakeChannel.api
    company_id: Optional[str] = None
    company_name: Optional[str] = "Unknown"
    site_name: Optional[str] = "Unknown"
    robot_id: Optional[str] = None
    robot_model: Optional[str] = None
    technician_name: Optional[str] = "Unknown"
    user_id: Optional[str] = None
    photo_urls: list[str] = []


class StatusUpdateRequest(BaseModel):
    status: ReportStatus
    resolution: Optional[str] = None


class AnalyticsSummary(BaseModel):
    total_reports: int
    open_reports: int
    critical_reports: int
    high_priority_reports: int
    reorder_line_items: int
    avg_robot_uptime: float
    active_sites: int
    incidents_logged: int
    total_downtime_hours: float
    monthly_revenue_at_risk: float


class Cluster(BaseModel):
    cluster_key: str
    company_name: str
    problem_type: str
    priority: str
    report_count: int
    site_names: list[str]
    robot_ids: list[str]
    reorder_units: int
    recommended_action: str
    latest_report_at: Optional[datetime] = None


class SlackDigestLine(BaseModel):
    priority: str
    company: str
    problem_type: str
    report_count: int
    reorder_units: int
    action: str


class QRCodeResponse(BaseModel):
    qr_url: str          # deep-link URL encoded in QR
    qr_image_b64: str    # base64-encoded PNG
    company_id: str
    site_name: str


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    db_records: int
    ai_enabled: bool


# ─── WhatsApp models ───────────────────────────────────────────────────────────

class WhatsAppMessage(BaseModel):
    id: str = Field(default_factory=lambda: f"wa-{uuid.uuid4().hex[:10]}")
    phone: str
    profile_name: str = ""
    direction: str  # "inbound" | "outbound"
    body: str
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class WhatsAppConversationSummary(BaseModel):
    phone: str
    profile_name: str
    last_at: str
    message_count: int
    last_message: str
    last_direction: str


class WhatsAppThread(BaseModel):
    phone: str
    profile_name: str
    messages: list[WhatsAppMessage]
