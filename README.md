# QR Poster Generator

Streamlit app that collects household members, generates a QR code, and places it onto a selected poster page from the template PDF.

## Run

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app/main.py
```

## Poster Templates

The template PDF is configured in config/posters.json. The file contains three poster entries that map to pages 1-3 of the PDF.

If you need to change QR placement, edit the per-poster QR settings:

- anchor: bottom-right | bottom-left | top-right | top-left
- size: QR size in points (72 points = 1 inch)
- margin: distance from the page edge in points

## QR Content

- Android: plain text summary of household members
- iPhone: HTML data URI (matches previous iPhone script behavior)

Empty rows are allowed and are ignored in the QR payload.
