"""Mock prospect company database for GTM and deployment planning demos."""

from __future__ import annotations

import json
from typing import Any


INDUSTRIES = [
    "Healthcare",
    "Retail",
    "Hospitality",
    "Airports",
    "Warehousing",
    "Manufacturing",
    "Education",
    "Office",
    "Shopping Malls",
    "Logistics",
    "Public Sector",
    "Transportation",
    "Real Estate",
    "Entertainment",
    "Industrial Services",
    "Senior Living",
]


_INDUSTRY_PROFILES = {
    "Healthcare": {
        "base_employees": 1800,
        "base_revenue": 420_000_000,
        "pain_points": [
            "24/7 cleaning coverage is inconsistent across wings",
            "Night shift labor shortages drive overtime costs",
            "Strict hygiene audits create pressure on documentation",
        ],
        "roles": ["COO", "Director of Facilities", "VP Operations", "Head of Environmental Services"],
    },
    "Retail": {
        "base_employees": 650,
        "base_revenue": 190_000_000,
        "pain_points": [
            "Stores need spotless floors during opening hours",
            "Cleaning teams compete with merchandising schedules",
            "Managers have limited visibility into issue resolution",
        ],
        "roles": ["Head of Store Operations", "COO", "Regional Operations Director", "Facilities Lead"],
    },
    "Hospitality": {
        "base_employees": 480,
        "base_revenue": 145_000_000,
        "pain_points": [
            "Guest-facing cleanliness impacts reviews immediately",
            "Staff turnover makes cleaning consistency hard",
            "Late-night and early-morning service windows are tight",
        ],
        "roles": ["COO", "Director of Housekeeping", "VP Hotel Operations", "Facilities Director"],
    },
    "Airports": {
        "base_employees": 2200,
        "base_revenue": 860_000_000,
        "pain_points": [
            "Large terminal footprints make manual cleaning expensive",
            "Passenger peaks create sudden mess hotspots",
            "Safety and uptime constraints limit maintenance windows",
        ],
        "roles": ["Director of Airport Operations", "COO", "Head of Facilities", "Terminal Operations Lead"],
    },
    "Warehousing": {
        "base_employees": 900,
        "base_revenue": 280_000_000,
        "pain_points": [
            "Dust and debris create safety and uptime risks",
            "Cleaning is deprioritized against picking throughput",
            "Multiple shifts make supervision uneven",
        ],
        "roles": ["VP Operations", "Warehouse Director", "Head of Facilities", "Site Operations Manager"],
    },
    "Manufacturing": {
        "base_employees": 1400,
        "base_revenue": 520_000_000,
        "pain_points": [
            "Production environments require repeatable floor quality",
            "Downtime for cleaning interrupts line output",
            "Plant managers need clearer maintenance accountability",
        ],
        "roles": ["Plant Director", "VP Operations", "COO", "Head of Industrial Engineering"],
    },
    "Education": {
        "base_employees": 740,
        "base_revenue": 110_000_000,
        "pain_points": [
            "Campus buildings have uneven daily occupancy",
            "Budget pressure limits janitorial staffing growth",
            "Holiday periods distort cleaning schedules",
        ],
        "roles": ["Operations Director", "Head of Campus Services", "Facilities Director", "COO"],
    },
    "Office": {
        "base_employees": 520,
        "base_revenue": 160_000_000,
        "pain_points": [
            "Tenants expect premium cleaning without headcount increases",
            "Night crews are expensive and hard to retain",
            "Facility managers lack live issue visibility",
        ],
        "roles": ["Facilities Director", "COO", "Workplace Operations Lead", "Property Operations Director"],
    },
    "Shopping Malls": {
        "base_employees": 880,
        "base_revenue": 230_000_000,
        "pain_points": [
            "Common areas get dirty fast during peak traffic",
            "Manual crews struggle to cover large footprints",
            "Vendor coordination creates service gaps",
        ],
        "roles": ["Mall Operations Director", "COO", "Head of Facilities", "Property Director"],
    },
    "Logistics": {
        "base_employees": 1050,
        "base_revenue": 340_000_000,
        "pain_points": [
            "Cross-dock sites need constant uptime",
            "Dust and spills create accident exposure",
            "Regional leaders lack standardization across sites",
        ],
        "roles": ["VP Logistics Operations", "COO", "Head of Facilities", "Regional Operations Director"],
    },
    "Public Sector": {
        "base_employees": 1200,
        "base_revenue": 210_000_000,
        "pain_points": [
            "Public buildings face budget and staffing constraints",
            "Auditability and procurement compliance slow change",
            "Service quality varies strongly across locations",
        ],
        "roles": ["Head of Municipal Operations", "Facilities Director", "COO", "Procurement Lead"],
    },
    "Transportation": {
        "base_employees": 1500,
        "base_revenue": 470_000_000,
        "pain_points": [
            "Stations and depots need cleaning around continuous flow",
            "Safety incidents from debris are costly",
            "Operations teams need better escalation visibility",
        ],
        "roles": ["Director of Transit Operations", "COO", "Head of Facilities", "Depot Operations Lead"],
    },
    "Real Estate": {
        "base_employees": 430,
        "base_revenue": 175_000_000,
        "pain_points": [
            "Property teams juggle multiple contractors and standards",
            "Premium assets need stronger service reporting",
            "Occupancy changes make schedules unreliable",
        ],
        "roles": ["Property Operations Director", "COO", "Facilities Lead", "Asset Manager"],
    },
    "Entertainment": {
        "base_employees": 610,
        "base_revenue": 205_000_000,
        "pain_points": [
            "Venue peaks create sharp cleaning demand spikes",
            "Guest experience suffers from visible mess quickly",
            "Reset times between events are short",
        ],
        "roles": ["Venue Operations Director", "COO", "Guest Experience Director", "Facilities Director"],
    },
    "Industrial Services": {
        "base_employees": 980,
        "base_revenue": 310_000_000,
        "pain_points": [
            "Service contracts require strict SLA performance",
            "Field managers need more predictable staffing",
            "Equipment downtime reduces margin on contracts",
        ],
        "roles": ["COO", "Director of Service Operations", "Head of Facilities", "Regional Operations Lead"],
    },
    "Senior Living": {
        "base_employees": 560,
        "base_revenue": 130_000_000,
        "pain_points": [
            "Residents require quiet, reliable cleaning routines",
            "Labor shortages increase burnout among staff",
            "Operators need proof of service quality for families",
        ],
        "roles": ["Executive Director", "COO", "Facilities Director", "Head of Resident Operations"],
    },
}


_COMPANY_PREFIXES = [
    "Nova", "Prime", "Vertex", "Blue", "North", "Urban", "Summit", "Atlas", "Bright", "Core",
    "Pioneer", "Velocity", "Apex", "Harbor", "Grand", "Sterling", "Metro", "Horizon", "Quantum", "Cobalt",
]

_COMPANY_SUFFIXES = [
    "Services", "Group", "Operations", "Facilities", "Partners", "Networks", "Logistics", "Management", "Systems", "Holdings",
]

_CONTACT_FIRST_NAMES = [
    "Anna", "Markus", "Leonie", "David", "Sophie", "Nina", "Felix", "Jonas", "Clara", "Tobias",
    "Mia", "Lukas", "Sarah", "Jan", "Elena", "Daniel", "Julia", "Moritz", "Laura", "Sebastian",
]

_CONTACT_LAST_NAMES = [
    "Schneider", "Wagner", "Fischer", "Becker", "Hoffmann", "Keller", "Kruger", "Vogel", "Neumann", "Richter",
]


def _company_name(index: int, industry: str) -> str:
    prefix = _COMPANY_PREFIXES[index % len(_COMPANY_PREFIXES)]
    suffix = _COMPANY_SUFFIXES[(index * 3) % len(_COMPANY_SUFFIXES)]
    industry_word = industry.replace(" ", "")
    return f"{prefix} {industry_word} {suffix}"


def _contact_name(index: int) -> str:
    first = _CONTACT_FIRST_NAMES[index % len(_CONTACT_FIRST_NAMES)]
    last = _CONTACT_LAST_NAMES[(index * 2) % len(_CONTACT_LAST_NAMES)]
    return f"{first} {last}"


def build_prospect_companies() -> list[dict[str, Any]]:
    companies: list[dict[str, Any]] = []
    for index in range(50):
        industry = INDUSTRIES[index % len(INDUSTRIES)]
        profile = _INDUSTRY_PROFILES[industry]
        cycle = index // len(INDUSTRIES)
        employees = profile["base_employees"] + (cycle * 170) + ((index % 5) * 45)
        revenue = profile["base_revenue"] + (cycle * 28_000_000) + ((index % 4) * 8_500_000)
        readiness = min(96, 48 + (cycle * 9) + ((index * 7) % 31))
        companies.append(
            {
                "company_name": _company_name(index, industry),
                "industry": industry,
                "size": employees,
                "annual_revenue": revenue,
                "current_pain_points": profile["pain_points"],
                "robot_readiness_score": readiness,
                "contact_name": _contact_name(index),
                "contact_role": profile["roles"][index % len(profile["roles"])],
            }
        )
    return companies


def companies_by_industry() -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {industry: [] for industry in INDUSTRIES}
    for company in build_prospect_companies():
        grouped[company["industry"]].append(company)
    return grouped


def summarize_prospect_database() -> dict[str, Any]:
    companies = build_prospect_companies()
    total_revenue = sum(company["annual_revenue"] for company in companies)
    avg_readiness = round(sum(company["robot_readiness_score"] for company in companies) / len(companies), 1)
    return {
        "total_companies": len(companies),
        "industries_covered": len({company["industry"] for company in companies}),
        "average_robot_readiness_score": avg_readiness,
        "combined_annual_revenue": total_revenue,
    }


if __name__ == "__main__":
    print(json.dumps({
        "summary": summarize_prospect_database(),
        "companies": build_prospect_companies(),
    }, indent=2))
