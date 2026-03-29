"""
CRUD routes for field reports.
GET  /api/reports          – list with optional filters
GET  /api/reports/{id}     – single report
PATCH /api/reports/{id}/status – update status
GET  /api/reports/clusters – cluster summary
"""
from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from backend.database import (
    get_all_reports, get_report_by_id, update_report_status,
    get_clusters,
)
from backend.models import StatusUpdateRequest

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("")
def list_reports(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    company_id: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
):
    return get_all_reports(status=status, priority=priority,
                           company_id=company_id, channel=channel, limit=limit)


@router.get("/clusters")
def report_clusters():
    """Return clustered / grouped report summaries."""
    return get_clusters()


@router.get("/{report_id}")
def get_report(report_id: str):
    report = get_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.patch("/{report_id}/status")
def patch_status(report_id: str, body: StatusUpdateRequest):
    ok = update_report_status(report_id, body.status.value, body.resolution)
    if not ok:
        raise HTTPException(status_code=404, detail="Report not found")
    return {"id": report_id, "status": body.status.value, "updated": True}
