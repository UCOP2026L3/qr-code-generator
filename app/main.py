from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.config import get_qr_max_chars, load_config
from src.qr_utils import build_payload, generate_qr_image

st.set_page_config(page_title="QR Code Generator", layout="centered")

st.title("QR Code Generator")

config = load_config()

if "rows" not in st.session_state:
    st.session_state.rows = [
        {"name": "", "birthyear": "", "gender": "", "marital_status": "", "id": ""}
    ]

st.subheader("Household Members")
rows_df = pd.DataFrame(st.session_state.rows)
edited_df = st.data_editor(
    rows_df,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    column_config={
        "name": st.column_config.TextColumn("Name"),
        "birthyear": st.column_config.TextColumn("Birthyear"),
        "gender": st.column_config.TextColumn("Gender"),
        "marital_status": st.column_config.TextColumn("Marital Status"),
        "id": st.column_config.TextColumn("ID"),
    },
)
rows = edited_df.fillna("").to_dict(orient="records")

generate_clicked = st.button("Generate QR Code")
if generate_clicked:
    missing_ids = []
    for index, row in enumerate(rows, start=1):
        name = str(row.get("name", "")).strip()
        birthyear = str(row.get("birthyear", "")).strip()
        gender = str(row.get("gender", "")).strip()
        marital_status = str(row.get("marital_status", "")).strip()
        member_id = str(row.get("id", "")).strip()

        if not any([name, birthyear, gender, marital_status, member_id]):
            continue
        if not member_id:
            missing_ids.append(index)

    if missing_ids:
        missing_text = ", ".join(str(value) for value in missing_ids)
        st.error(f"ID is required for rows: {missing_text}")
        st.stop()

    payload = build_payload(rows, "android")
    max_chars = get_qr_max_chars(config)
    if len(payload) > max_chars:
        st.warning("QR payload is long and may be hard to scan.")

    qr_image = generate_qr_image(payload)

    buf = io.BytesIO()
    qr_image.save(buf, format="PNG")
    buf.seek(0)

    st.image(buf, caption="Scan this QR code", use_container_width=False)
    st.download_button(
        "Download QR Code",
        data=buf.getvalue(),
        file_name="qr_code.png",
        mime="image/png",
    )
