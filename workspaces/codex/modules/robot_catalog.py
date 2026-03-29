"""Robot catalog with GTM-ready positioning and ROI metrics by industry."""

from __future__ import annotations

import json
from typing import Any


ROBOT_CATALOG = [
    {
        "model": "FML-S300",
        "category": "Autonomous Floor Scrubber",
        "specs": {
            "cleaning_width_cm": 75,
            "battery_runtime_hours": 6.5,
            "water_tank_liters": 80,
            "navigation": "LiDAR + camera fusion",
            "max_area_per_shift_sqm": 7200,
            "noise_level_db": 58,
        },
        "ideal_industries": ["Healthcare", "Office", "Education", "Senior Living", "Hospitality"],
        "pricing_tiers": {
            "purchase_eur": 48000,
            "lease_monthly_eur": 1890,
            "service_monthly_eur": 340,
        },
        "roi_metrics_per_industry": {
            "Healthcare": {"payback_months": 14, "annual_labor_savings_eur": 52000, "quality_gain_percent": 19},
            "Office": {"payback_months": 12, "annual_labor_savings_eur": 47000, "quality_gain_percent": 17},
            "Education": {"payback_months": 15, "annual_labor_savings_eur": 43000, "quality_gain_percent": 15},
            "Senior Living": {"payback_months": 16, "annual_labor_savings_eur": 39000, "quality_gain_percent": 16},
            "Hospitality": {"payback_months": 13, "annual_labor_savings_eur": 49000, "quality_gain_percent": 18},
        },
    },
    {
        "model": "FML-X200",
        "category": "Heavy Duty Warehouse Sweeper",
        "specs": {
            "cleaning_width_cm": 110,
            "battery_runtime_hours": 8.0,
            "hopper_capacity_liters": 95,
            "navigation": "LiDAR + ultrasonic safety mesh",
            "max_area_per_shift_sqm": 12000,
            "dust_control": "HEPA industrial filtration",
        },
        "ideal_industries": ["Warehousing", "Logistics", "Manufacturing", "Industrial Services", "Transportation"],
        "pricing_tiers": {
            "purchase_eur": 62000,
            "lease_monthly_eur": 2390,
            "service_monthly_eur": 420,
        },
        "roi_metrics_per_industry": {
            "Warehousing": {"payback_months": 11, "annual_labor_savings_eur": 68000, "quality_gain_percent": 21},
            "Logistics": {"payback_months": 11, "annual_labor_savings_eur": 66000, "quality_gain_percent": 20},
            "Manufacturing": {"payback_months": 13, "annual_labor_savings_eur": 72000, "quality_gain_percent": 18},
            "Industrial Services": {"payback_months": 12, "annual_labor_savings_eur": 64000, "quality_gain_percent": 17},
            "Transportation": {"payback_months": 14, "annual_labor_savings_eur": 59000, "quality_gain_percent": 16},
        },
    },
    {
        "model": "FML-A100",
        "category": "Compact Multi-Site Cleaning Robot",
        "specs": {
            "cleaning_width_cm": 55,
            "battery_runtime_hours": 5.0,
            "water_tank_liters": 48,
            "navigation": "Vision-first mapping",
            "max_area_per_shift_sqm": 4100,
            "elevator_mode": True,
        },
        "ideal_industries": ["Retail", "Shopping Malls", "Real Estate", "Entertainment", "Hospitality"],
        "pricing_tiers": {
            "purchase_eur": 36000,
            "lease_monthly_eur": 1490,
            "service_monthly_eur": 290,
        },
        "roi_metrics_per_industry": {
            "Retail": {"payback_months": 10, "annual_labor_savings_eur": 42000, "quality_gain_percent": 18},
            "Shopping Malls": {"payback_months": 12, "annual_labor_savings_eur": 56000, "quality_gain_percent": 19},
            "Real Estate": {"payback_months": 13, "annual_labor_savings_eur": 39000, "quality_gain_percent": 15},
            "Entertainment": {"payback_months": 12, "annual_labor_savings_eur": 44000, "quality_gain_percent": 17},
            "Hospitality": {"payback_months": 11, "annual_labor_savings_eur": 46000, "quality_gain_percent": 18},
        },
    },
    {
        "model": "FML-T500",
        "category": "Transit and Terminal Coverage Robot",
        "specs": {
            "cleaning_width_cm": 95,
            "battery_runtime_hours": 7.5,
            "water_tank_liters": 90,
            "navigation": "Crowd-aware autonomy stack",
            "max_area_per_shift_sqm": 9800,
            "remote_ops_ready": True,
        },
        "ideal_industries": ["Airports", "Transportation", "Public Sector", "Shopping Malls", "Entertainment"],
        "pricing_tiers": {
            "purchase_eur": 71000,
            "lease_monthly_eur": 2690,
            "service_monthly_eur": 480,
        },
        "roi_metrics_per_industry": {
            "Airports": {"payback_months": 13, "annual_labor_savings_eur": 88000, "quality_gain_percent": 22},
            "Transportation": {"payback_months": 12, "annual_labor_savings_eur": 76000, "quality_gain_percent": 19},
            "Public Sector": {"payback_months": 15, "annual_labor_savings_eur": 54000, "quality_gain_percent": 15},
            "Shopping Malls": {"payback_months": 14, "annual_labor_savings_eur": 70000, "quality_gain_percent": 18},
            "Entertainment": {"payback_months": 13, "annual_labor_savings_eur": 67000, "quality_gain_percent": 19},
        },
    },
    {
        "model": "FML-M80",
        "category": "Micro-Autonomy Restock and Spot Clean Bot",
        "specs": {
            "cleaning_width_cm": 38,
            "battery_runtime_hours": 4.0,
            "payload_kg": 25,
            "navigation": "Marker-assisted indoor navigation",
            "max_area_per_shift_sqm": 1800,
            "best_for": "corridors, restrooms, spot response",
        },
        "ideal_industries": ["Healthcare", "Senior Living", "Office", "Education", "Public Sector"],
        "pricing_tiers": {
            "purchase_eur": 22000,
            "lease_monthly_eur": 990,
            "service_monthly_eur": 180,
        },
        "roi_metrics_per_industry": {
            "Healthcare": {"payback_months": 9, "annual_labor_savings_eur": 31000, "quality_gain_percent": 13},
            "Senior Living": {"payback_months": 10, "annual_labor_savings_eur": 25000, "quality_gain_percent": 14},
            "Office": {"payback_months": 10, "annual_labor_savings_eur": 27000, "quality_gain_percent": 12},
            "Education": {"payback_months": 11, "annual_labor_savings_eur": 23000, "quality_gain_percent": 11},
            "Public Sector": {"payback_months": 11, "annual_labor_savings_eur": 24000, "quality_gain_percent": 10},
        },
    },
]


def build_robot_catalog() -> list[dict[str, Any]]:
    return ROBOT_CATALOG


def robot_catalog_by_model() -> dict[str, dict[str, Any]]:
    return {robot["model"]: robot for robot in ROBOT_CATALOG}


def recommended_models_for_industry(industry: str) -> list[dict[str, Any]]:
    return [robot for robot in ROBOT_CATALOG if industry in robot["ideal_industries"]]


def summarize_robot_catalog() -> dict[str, Any]:
    industries = sorted({industry for robot in ROBOT_CATALOG for industry in robot["ideal_industries"]})
    avg_purchase = round(sum(robot["pricing_tiers"]["purchase_eur"] for robot in ROBOT_CATALOG) / len(ROBOT_CATALOG), 2)
    return {
        "total_models": len(ROBOT_CATALOG),
        "industries_covered": len(industries),
        "average_purchase_price_eur": avg_purchase,
    }


if __name__ == "__main__":
    print(json.dumps({
        "summary": summarize_robot_catalog(),
        "robots": build_robot_catalog(),
    }, indent=2))
