"""Hackathon vision-assist prototype using Python and OpenCV.

Run:
    python3 -m pip install opencv-python
    python3 workspaces/codex/modules/vision_assist_service.py

Then POST JSON to http://127.0.0.1:8766/analyze with:
    {"image_path": "/absolute/path/to/frame.jpg", "robot_id": "robot-001"}

This is intentionally a self-contained prototype so it stays inside the Codex workspace.
"""

from __future__ import annotations

import base64
import json
import os
from dataclasses import asdict, dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


HOST = os.environ.get("VISION_HOST", "0.0.0.0")
PORT = 8766


@dataclass
class VisionFinding:
    label: str
    confidence: float
    severity: str
    guidance: str


def _load_cv2():
    try:
        import cv2  # type: ignore
    except Exception as exc:  # pragma: no cover - depends on local env
        return None, str(exc)
    return cv2, None


def _decode_image_bytes(image_base64: str) -> bytes:
    return base64.b64decode(image_base64.encode("utf-8"))


def _analyze_frame(frame: Any, robot_id: str = "", image_path: str | None = None) -> dict[str, Any]:
    cv2, cv_error = _load_cv2()
    if cv2 is None:
        return {
            "status": "unavailable",
            "robot_id": robot_id,
            "error": f"OpenCV not installed: {cv_error}",
            "findings": [],
            "operator_message": "Install opencv-python to enable live camera recognition.",
        }

    if frame is None:
        return {
            "status": "error",
            "robot_id": robot_id,
            "error": "Could not decode image.",
            "findings": [],
            "operator_message": "The camera frame could not be analyzed.",
        }

    height, width = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 160)
    edge_density = float(edges.mean())
    brightness = float(gray.mean())

    findings: list[VisionFinding] = []

    # Extremely pragmatic demo heuristics:
    # bright reflective floors -> possible water streak / spill risk
    if brightness > 165 and edge_density < 28:
        findings.append(
            VisionFinding(
                label="possible_wet_floor",
                confidence=0.71,
                severity="high",
                guidance="Check water tank, squeegee, and floor dryness before leaving the site.",
            )
        )

    # busy texture / debris -> possible blockage or clutter
    if edge_density > 42:
        findings.append(
            VisionFinding(
                label="possible_debris_or_blockage",
                confidence=0.66,
                severity="medium",
                guidance="Inspect brushes, intake path, and surrounding clutter for jams.",
            )
        )

    # dark frame -> low visibility or battery dock issue context
    if brightness < 75:
        findings.append(
            VisionFinding(
                label="low_visibility_or_power_area",
                confidence=0.58,
                severity="medium",
                guidance="Check dock alignment, charger light, and ambient visibility around the robot.",
            )
        )

    if not findings:
        findings.append(
            VisionFinding(
                label="no_clear_issue_detected",
                confidence=0.52,
                severity="low",
                guidance="No obvious issue detected. Continue with manual status check and note observations.",
            )
        )

    top = max(findings, key=lambda item: item.confidence)
    return {
        "status": "ok",
        "robot_id": robot_id,
        "image_path": image_path,
        "image_size": {"width": width, "height": height},
        "metrics": {"brightness": round(brightness, 2), "edge_density": round(edge_density, 2)},
        "findings": [asdict(item) for item in findings],
        "operator_message": f"Top match: {top.label}. {top.guidance}",
    }


def analyze_image(image_path: str, robot_id: str = "") -> dict[str, Any]:
    image_file = Path(image_path)
    if not image_file.exists():
        return {
            "status": "error",
            "robot_id": robot_id,
            "error": f"Image not found: {image_file}",
            "findings": [],
            "operator_message": "No frame available for analysis.",
        }

    cv2, cv_error = _load_cv2()
    if cv2 is None:
        return {
            "status": "unavailable",
            "robot_id": robot_id,
            "error": f"OpenCV not installed: {cv_error}",
            "findings": [],
            "operator_message": "Install opencv-python to enable live camera recognition.",
        }

    frame = cv2.imread(str(image_file))
    return _analyze_frame(frame=frame, robot_id=robot_id, image_path=str(image_file))


def analyze_image_base64(image_base64: str, robot_id: str = "") -> dict[str, Any]:
    cv2, cv_error = _load_cv2()
    if cv2 is None:
        return {
            "status": "unavailable",
            "robot_id": robot_id,
            "error": f"OpenCV not installed: {cv_error}",
            "findings": [],
            "operator_message": "Install opencv-python to enable live camera recognition.",
        }

    try:
        image_bytes = _decode_image_bytes(image_base64)
    except Exception as exc:
        return {
            "status": "error",
            "robot_id": robot_id,
            "error": f"Invalid base64 payload: {exc}",
            "findings": [],
            "operator_message": "Frame payload could not be decoded.",
        }

    import numpy as np  # type: ignore

    array = np.frombuffer(image_bytes, dtype=np.uint8)
    frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
    return _analyze_frame(frame=frame, robot_id=robot_id, image_path="live_frame")


class VisionHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            cv2, cv_error = _load_cv2()
            self._send_json(
                200,
                {
                    "status": "ok" if cv2 is not None else "degraded",
                    "opencv_ready": cv2 is not None,
                    "opencv_error": cv_error,
                },
            )
            return
        self._send_json(404, {"status": "not_found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/analyze":
            self._send_json(404, {"status": "not_found"})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length)
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"status": "bad_request", "error": "Expected JSON body."})
            return

        robot_id = str(payload.get("robot_id", "")).strip()
        image_base64 = str(payload.get("image_base64", "")).strip()
        image_path = str(payload.get("image_path", "")).strip()
        if image_base64:
            self._send_json(200, analyze_image_base64(image_base64=image_base64, robot_id=robot_id))
            return
        self._send_json(200, analyze_image(image_path=image_path, robot_id=robot_id))


def serve() -> None:
    server = ThreadingHTTPServer((HOST, PORT), VisionHandler)
    print(f"Vision assist service listening on http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    serve()
