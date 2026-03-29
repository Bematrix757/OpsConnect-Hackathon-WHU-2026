"""
QR code generator for field intake links.
Each QR encodes a deep-link URL pre-filled with company + site context.
Returns a base64 PNG suitable for embedding in HTML or serving via API.
"""
from __future__ import annotations

import base64
import io
from urllib.parse import urlencode


BASE_INTAKE_URL = "http://localhost:8000/intake/qr"


def build_qr_url(company_id: str, site_name: str, robot_id: str = "") -> str:
    params = {"company_id": company_id, "site": site_name}
    if robot_id:
        params["robot_id"] = robot_id
    return f"{BASE_INTAKE_URL}?{urlencode(params)}"


def generate_qr_b64(url: str, box_size: int = 10, border: int = 4) -> str:
    """
    Generate a QR code for `url` and return as a base64-encoded PNG string.
    Falls back to a placeholder if the qrcode library is not installed.
    """
    try:
        import qrcode
        from qrcode.image.pure import PyPNGImage

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=box_size,
            border=border,
        )
        qr.add_data(url)
        qr.make(fit=True)

        # Try PIL first, fall back to pure PNG
        try:
            from PIL import Image
            img = qr.make_image(fill_color="black", back_color="white")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return base64.b64encode(buf.getvalue()).decode("utf-8")
        except ImportError:
            img = qr.make_image(image_factory=PyPNGImage)
            buf = io.BytesIO()
            img.save(buf)
            return base64.b64encode(buf.getvalue()).decode("utf-8")

    except ImportError:
        # Return a tiny 1×1 transparent PNG as placeholder
        placeholder = (
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk"
            "+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        )
        return placeholder


def make_qr_response(company_id: str, site_name: str, robot_id: str = "") -> dict:
    url = build_qr_url(company_id, site_name, robot_id)
    b64 = generate_qr_b64(url)
    return {
        "qr_url": url,
        "qr_image_b64": b64,
        "company_id": company_id,
        "site_name": site_name,
    }
