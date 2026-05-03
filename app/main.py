from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.config import get_qr_max_chars, get_qr_settings, load_config, resolve_template_path
from src.pdf_utils import place_qr_on_pdf
from src.qr_utils import build_payload, generate_qr_image

st.set_page_config(page_title="QR Poster Generator", layout="centered")

st.title("QR Poster Generator")

config = load_config()
poster_list = config.get("posters", [])

if not poster_list:
    st.error("No posters configured. Check config/posters.json.")
    st.stop()

template_path = resolve_template_path(config)
if not template_path.exists():
    st.error(f"Template PDF not found at: {template_path}")
    st.stop()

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

st.subheader("Poster Selection")
poster_names = [poster.get("name", f"Poster {idx + 1}") for idx, poster in enumerate(poster_list)]
poster_choice = st.selectbox("Choose poster", poster_names)
poster_index = poster_names.index(poster_choice)
poster = poster_list[poster_index]

st.subheader("Device")
device = st.radio("Device type", ["Android", "iPhone"], horizontal=True)

generate_clicked = st.button("Generate PDF")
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

    payload = build_payload(rows, device)
    max_chars = get_qr_max_chars(config)
    if len(payload) > max_chars:
        st.warning("QR payload is long and may be hard to scan.")

    qr_image = generate_qr_image(payload)
    settings = get_qr_settings(poster, device)
    try:
        output_pdf = place_qr_on_pdf(str(template_path), poster["page_index"], qr_image, settings)
    except Exception as exc:
        st.error(f"Failed to generate PDF: {exc}")
        st.stop()

    st.success("PDF ready")
    st.download_button(
        "Download PDF",
        data=output_pdf.getvalue(),
        file_name=f"poster_{poster_index + 1}_{device.lower()}.pdf",
        mime="application/pdf",
    )

st.caption("Edit config/posters.json to fine-tune QR size and position per poster.")
