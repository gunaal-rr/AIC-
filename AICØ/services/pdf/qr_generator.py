import qrcode
from PIL import Image, ImageEnhance
import os
import uuid

QR_SIZE = 900
LOGO_PATH = "assets/logo2.png"


def generate_qr(url):

    os.makedirs("charts", exist_ok=True)

    # -------------------------
    # generate QR
    # -------------------------

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )

    qr.add_data(url)
    qr.make(fit=True)

    qr_img = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert("RGBA")

    qr_img = qr_img.resize((QR_SIZE, QR_SIZE))

    # -------------------------
    # prepare logo background
    # -------------------------

    logo = Image.open(LOGO_PATH).convert("RGBA")

    logo = logo.resize((QR_SIZE, QR_SIZE))

    # make logo transparent
    enhancer = ImageEnhance.Brightness(logo)
    logo = enhancer.enhance(0.25)

    # -------------------------
    # merge QR + logo
    # -------------------------

    combined = Image.alpha_composite(logo, qr_img)

    file_id = str(uuid.uuid4())[:8]

    path = f"charts/qr_{file_id}.png"

    combined.save(path)

    return path