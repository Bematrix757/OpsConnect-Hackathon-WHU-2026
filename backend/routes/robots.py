"""
Robot fleet routes.

GET /api/robots           – list all robots
GET /api/robots/{id}      – single robot detail
GET /api/deployments      – all deployments
GET /api/companies        – all companies
GET /api/incidents        – all incidents
GET /api/maintenance      – maintenance logs (optional robot_id filter)
"""
from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from backend.database import (
    get_all_robots, get_robot_by_id,
    get_all_deployments, get_all_companies, get_company_by_id,
    get_all_incidents, get_maintenance_logs,
)

router = APIRouter(tags=["Fleet"])


@router.get("/api/robots")
def list_robots(status: Optional[str] = Query(None)):
    return get_all_robots(status=status)


@router.get("/api/robots/{robot_id}")
def get_robot(robot_id: str):
    robot = get_robot_by_id(robot_id)
    if not robot:
        raise HTTPException(status_code=404, detail="Robot not found")
    return robot


@router.get("/api/deployments")
def list_deployments():
    return get_all_deployments()


@router.get("/api/companies")
def list_companies():
    return get_all_companies()


@router.get("/api/companies/{company_id}")
def get_company(company_id: str):
    company = get_company_by_id(company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@router.get("/api/incidents")
def list_incidents():
    return get_all_incidents()


@router.get("/api/maintenance")
def list_maintenance(robot_id: Optional[str] = Query(None)):
    return get_maintenance_logs(robot_id=robot_id)
