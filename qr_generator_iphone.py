import qrcode
import sys
import urllib.parse
import html

print("Enter text for iPhone QR (Press Ctrl+D on an empty line when finished):")
# Reads all lines until EOF
text = sys.stdin.read()

safe_text = html.escape(text).replace("\n", "<br>")
html_content = f"<html><body style='font-family:sans-serif; padding:20px; font-size:16px;'>{safe_text}</body></html>"
encoded_html = urllib.parse.quote(html_content)
data_uri = f"data:text/html;charset=utf-8,{encoded_html}"

if len(data_uri) > 3000:
    print("Warning: text may be too long to scan reliably")

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L)
qr.add_data(data_uri)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("output_iphone.png")
print("Saved to output_iphone.png")
