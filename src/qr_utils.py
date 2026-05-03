from __future__ import annotations

import html
import urllib.parse
from typing import Dict, List

import qrcode


def build_plain_text(rows: List[Dict[str, str]]) -> str:
    lines = []
    for row in rows:
        name = str(row.get("name", "")).strip()
        birthyear = str(row.get("birthyear", "")).strip()
        gender = str(row.get("gender", "")).strip()
        marital_status = str(row.get("marital_status", "")).strip()
        member_id = str(row.get("id", "")).strip()

        if not any([name, birthyear, gender, marital_status, member_id]):
            continue

        line = (
            f"Name: {name}; BirthYear: {birthyear}; Gender: {gender}; "
            f"MaritalStatus: {marital_status}; ID: {member_id}"
        )
        lines.append(line)

    return "\n".join(lines).strip()


def build_iphone_payload(plain_text: str) -> str:
    safe_text = html.escape(plain_text).replace("\n", "<br>")
    html_content = (
        "<html><body style='font-family:sans-serif; padding:20px; font-size:16px;'>"
        f"{safe_text}</body></html>"
    )
    encoded_html = urllib.parse.quote(html_content)
    return f"data:text/html;charset=utf-8,{encoded_html}"


def build_payload(rows: List[Dict[str, str]], device: str) -> str:
    plain_text = build_plain_text(rows)
    if device.lower() == "iphone":
        return build_iphone_payload(plain_text)
    return plain_text


def generate_qr_image(payload: str) -> "qrcode.image.base.BaseImage":
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L)
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white")
