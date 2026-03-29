from __future__ import annotations

import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import analytics
import companies
import data_generator
import exporters
import handwerker_profiles
import locations
import robot_catalog
import transformers
import vision_assist_service


def run() -> None:
    dataset = data_generator.build_mock_dataset()
    summary = analytics.summarize_field_operations(dataset)
    clusters = analytics.cluster_reports(dataset)
    normalized = transformers.normalize_message(
        raw_text="Robot stopped again, battery warning and pads need reorder",
        channel="whatsapp",
        company_name="Pilot Customer",
        technician_name="Max Demo",
    )
    csv_output = exporters.export_reports_csv(dataset["field_reports"][:2])
    slack_output = exporters.export_slack_message(summary, analytics.slack_digest(dataset))
    prospects = companies.build_prospect_companies()
    company_summary = companies.summarize_prospect_database()
    robots = robot_catalog.build_robot_catalog()
    robot_summary = robot_catalog.summarize_robot_catalog()
    technicians = handwerker_profiles.build_handwerker_profiles()
    technician_summary = handwerker_profiles.summarize_handwerker_profiles()
    sites = locations.build_locations()
    location_summary = locations.summarize_locations()
    vision_unavailable = vision_assist_service.analyze_image("/tmp/does-not-exist.jpg", robot_id="robot-001")

    assert summary["total_reports"] == len(dataset["field_reports"])
    assert clusters
    assert normalized["priority"] == "critical"
    assert "company_name" in csv_output
    assert "Field Ops Digest" in slack_output
    assert len(prospects) == 50
    assert company_summary["industries_covered"] == 16
    assert len(robots) == 5
    assert robot_summary["total_models"] == 5
    assert len(technicians) == 12
    assert technician_summary["phone_first_profiles"] >= 1
    assert len(sites) == 12
    assert location_summary["critical_sites"] >= 1
    assert vision_unavailable["status"] in {"unavailable", "error"}
    print("Smoke test passed")


if __name__ == "__main__":
    run()
