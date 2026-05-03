from __future__ import annotations

from io import BytesIO
from typing import Dict, Tuple

from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


def compute_position(
    anchor: str,
    page_width: float,
    page_height: float,
    size: float,
    margin: float,
) -> Tuple[float, float]:
    if anchor == "bottom-right":
        return page_width - margin - size, margin
    if anchor == "bottom-left":
        return margin, margin
    if anchor == "top-right":
        return page_width - margin - size, page_height - margin - size
    if anchor == "top-left":
        return margin, page_height - margin - size
    raise ValueError(f"Unsupported anchor: {anchor}")


def create_overlay_pdf(
    qr_image: "qrcode.image.base.BaseImage",
    page_width: float,
    page_height: float,
    x: float,
    y: float,
    size: float,
) -> BytesIO:
    # ReportLab expects a file-like image; convert the QR image to a PNG buffer.
    qr_pil = qr_image.get_image()
    qr_buffer = BytesIO()
    qr_pil.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    buffer = BytesIO()
    canvas_obj = canvas.Canvas(buffer, pagesize=(page_width, page_height))
    canvas_obj.drawImage(
        ImageReader(qr_buffer),
        x,
        y,
        width=size,
        height=size,
        mask="auto",
    )
    canvas_obj.save()
    buffer.seek(0)
    return buffer


def place_qr_on_pdf(
    template_path: str,
    page_index: int,
    qr_image: "qrcode.image.base.BaseImage",
    settings: Dict[str, float],
) -> BytesIO:
    reader = PdfReader(template_path)
    if page_index < 0 or page_index >= len(reader.pages):
        raise IndexError("Poster page index out of range")

    page = reader.pages[page_index]
    page_width = float(page.mediabox.width)
    page_height = float(page.mediabox.height)

    size = float(settings.get("size", 144))
    margin = float(settings.get("margin", 36))
    anchor = str(settings.get("anchor", "bottom-right"))
    x, y = compute_position(anchor, page_width, page_height, size, margin)

    overlay_pdf = create_overlay_pdf(qr_image, page_width, page_height, x, y, size)
    overlay_reader = PdfReader(overlay_pdf)
    page.merge_page(overlay_reader.pages[0])

    writer = PdfWriter()
    writer.add_page(page)
    output = BytesIO()
    writer.write(output)
    output.seek(0)
    return output
