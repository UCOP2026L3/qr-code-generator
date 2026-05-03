import qrcode
import sys

print("Enter text (Press Ctrl+D on an empty line when finished):")
# Reads all lines until EOF
text = sys.stdin.read()

if len(text) > 3000:
    print("Warning: text may be too long to scan reliably")

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L)
qr.add_data(text)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("output.png")
print("Saved to output.png")
