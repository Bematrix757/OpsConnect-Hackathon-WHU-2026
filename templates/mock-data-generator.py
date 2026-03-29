"""
Mock Data Generator for Hackathon
Generates realistic robot fleet data matching the data contracts.
Run: python mock-data-generator.py
"""
import json
import random
import uuid
from datetime import datetime, timedelta

INDUSTRIES = [
    "Manufacturing", "Logistics", "Healthcare", "Agriculture", "Construction",
    "Mining", "Food Service", "Retail", "Hospitality", "Security",
    "Cleaning", "Inspection", "Energy", "Defense", "Entertainment", "Education"
]

CITIES = [
    "Munich, DE", "Berlin, DE", "Hamburg, DE", "Frankfurt, DE", "Stuttgart, DE",
    "Amsterdam, NL", "Vienna, AT", "Zurich, CH", "Paris, FR", "London, UK",
    "Milan, IT", "Barcelona, ES", "Stockholm, SE", "Copenhagen, DK", "Warsaw, PL"
]

MODELS = ["FML-X200", "FML-A100", "FML-S300", "FML-P150", "FML-H400"]

MAINTENANCE_TYPES = ["preventive", "corrective", "emergency"]
SEVERITY_LEVELS = ["low", "medium", "high", "critical"]
STATUSES = ["active", "maintenance", "offline"]


def gen_id(prefix=""):
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def gen_date(start_days_ago=365, end_days_ago=0):
    delta = random.randint(end_days_ago, start_days_ago)
    return (datetime.now() - timedelta(days=delta)).isoformat() + "Z"


def generate_robots(n=256):
    robots = []
    for i in range(n):
        status = random.choices(STATUSES, weights=[85, 10, 5])[0]
        robots.append({
            "id": gen_id("r-"),
            "model": random.choice(MODELS),
            "firmware_version": f"{random.randint(2, 5)}.{random.randint(0, 9)}.{random.randint(0, 20)}",
            "deployment_id": gen_id("d-") if status != "offline" else None,
            "status": status,
            "industry": random.choice(INDUSTRIES),
            "location": random.choice(CITIES),
            "uptime_percent": round(random.uniform(85, 99.9) if status == "active" else random.uniform(0, 85), 1),
            "last_maintenance": gen_date(90, 1),
            "installed_date": gen_date(730, 30),
            "sensor_count": random.randint(8, 24),
            "battery_health": round(random.uniform(60, 100), 1)
        })
    return robots


def generate_deployments(n=40):
    deployments = []
    for i in range(n):
        deployments.append({
            "id": gen_id("d-"),
            "client_name": f"Client {random.choice(['Alpha', 'Beta', 'Gamma', 'Delta', 'Epsilon', 'Zeta', 'Eta', 'Theta', 'Iota', 'Kappa'])} {random.choice(['Industries', 'Corp', 'GmbH', 'AG', 'Solutions', 'Tech'])}",
            "client_industry": random.choice(INDUSTRIES),
            "location": random.choice(CITIES),
            "robot_count": random.randint(2, 25),
            "start_date": gen_date(365, 30),
            "contract_end": gen_date(-30, -730),
            "status": random.choices(["active", "planned", "completed"], weights=[70, 15, 15])[0],
            "monthly_revenue": round(random.uniform(5000, 75000), 2)
        })
    return deployments


def generate_maintenance_logs(robots, n=200):
    logs = []
    for i in range(n):
        logs.append({
            "id": gen_id("m-"),
            "robot_id": random.choice(robots)["id"],
            "type": random.choice(MAINTENANCE_TYPES),
            "description": random.choice([
                "Routine sensor calibration",
                "Battery replacement",
                "Motor bearing replacement",
                "Software update and reboot",
                "Navigation system recalibration",
                "Gripper mechanism repair",
                "Emergency shutdown investigation",
                "Connectivity module replacement",
                "Wheel alignment and tire change",
                "Camera lens cleaning and focus adjustment"
            ]),
            "cost": round(random.uniform(50, 5000), 2),
            "duration_hours": round(random.uniform(0.5, 24), 1),
            "date": gen_date(180, 1),
            "technician": random.choice(["M. Schmidt", "A. Weber", "L. Fischer", "K. Muller", "J. Wagner"])
        })
    return logs


def generate_incidents(robots, n=50):
    incidents = []
    for i in range(n):
        resolved = random.random() > 0.15
        incidents.append({
            "id": gen_id("i-"),
            "robot_id": random.choice(robots)["id"],
            "severity": random.choices(SEVERITY_LEVELS, weights=[30, 40, 20, 10])[0],
            "description": random.choice([
                "Unexpected navigation deviation in Zone B",
                "Sensor reading anomaly detected",
                "Communication timeout with base station",
                "Battery drain exceeding normal parameters",
                "Collision avoidance triggered false positive",
                "Task completion rate below threshold",
                "Firmware update failed mid-process",
                "Temperature warning in motor unit",
                "Gripper force sensor malfunction",
                "Unplanned stop during operation"
            ]),
            "resolution": random.choice([
                "Recalibrated sensors and resumed operation",
                "Replaced faulty component",
                "Software patch applied",
                "Rebooted and monitored for 24h",
                "Adjusted operational parameters"
            ]) if resolved else None,
            "created_at": gen_date(60, 1),
            "resolved_at": gen_date(59, 0) if resolved else None,
            "downtime_hours": round(random.uniform(0.5, 48), 1)
        })
    return incidents


if __name__ == "__main__":
    print("Generating mock data...")

    robots = generate_robots(256)
    deployments = generate_deployments(40)
    maintenance = generate_maintenance_logs(robots, 200)
    incidents = generate_incidents(robots, 50)

    data = {
        "robots": robots,
        "deployments": deployments,
        "maintenance_logs": maintenance,
        "incidents": incidents,
        "generated_at": datetime.now().isoformat(),
        "stats": {
            "total_robots": len(robots),
            "total_deployments": len(deployments),
            "total_maintenance_logs": len(maintenance),
            "total_incidents": len(incidents)
        }
    }

    with open("mock-fleet-data.json", "w") as f:
        json.dump(data, f, indent=2)

    print(f"Generated: {len(robots)} robots, {len(deployments)} deployments, {len(maintenance)} maintenance logs, {len(incidents)} incidents")
    print("Saved to mock-fleet-data.json")
