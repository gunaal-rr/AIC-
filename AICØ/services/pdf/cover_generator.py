from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import os
import datetime
import uuid
import re

from services.pdf.gradient_theme import get_theme
from services.pdf.idea_title_generator import generate_startup_headline


WIDTH = 2480
HEIGHT = 3508

LOGO_PATH = "assets/logo.png"


# ---------------------------------------------------
# HEX → RGB
# ---------------------------------------------------

def hex_to_rgb(hex_color):

    hex_color = hex_color.lstrip("#")

    return tuple(int(hex_color[i:i+2], 16) for i in (0,2,4))


# ---------------------------------------------------
# STRIPE STYLE MESH GRADIENT
# ---------------------------------------------------

def mesh_gradient(width, height, colors):

    canvas = np.zeros((height, width, 3), dtype=np.float32)

    blob_count = 8

    for _ in range(blob_count):

        cx = np.random.randint(0, width)
        cy = np.random.randint(0, height)

        color = np.array(colors[np.random.randint(len(colors))])

        radius = np.random.randint(width//5, width//2)

        y, x = np.ogrid[:height, :width]

        dist = np.sqrt((x-cx)**2 + (y-cy)**2)

        mask = np.clip(1 - dist/radius, 0, 1)

        mask = mask**2

        canvas += mask[...,None] * color * 1.3

    canvas = np.clip(canvas, 0, 255).astype(np.uint8)

    img = Image.fromarray(canvas)

    img = img.filter(ImageFilter.GaussianBlur(180))

    bloom = img.filter(ImageFilter.GaussianBlur(60))

    img = Image.blend(img, bloom, 0.35)

    return img


# ---------------------------------------------------
# ADD MICRO NOISE (PREVENT BANDINGS)
# ---------------------------------------------------

def add_noise(img):

    arr = np.array(img)

    noise = np.random.normal(0, 6, arr.shape)

    arr = arr + noise

    arr = np.clip(arr, 0, 255).astype(np.uint8)

    return Image.fromarray(arr)


# ---------------------------------------------------
# VIGNETTE LIGHTING
# ---------------------------------------------------

def add_vignette(img):

    width, height = img.size

    vignette = Image.new("L", (width, height), 0)

    draw = ImageDraw.Draw(vignette)

    draw.ellipse(
        (-width*0.4, -height*0.4, width*1.4, height*1.4),
        fill=255
    )

    vignette = vignette.filter(ImageFilter.GaussianBlur(400))

    img.putalpha(vignette)

    return img.convert("RGB")


# ---------------------------------------------------
# GLOW TEXT
# ---------------------------------------------------

def draw_glow_text(draw, pos, text, font, glow_color):

    x, y = pos

    for i in range(11):

        draw.text((x-i, y-i), text, font=font, fill=glow_color, anchor="mm")
        draw.text((x+i, y+i), text, font=font, fill=glow_color, anchor="mm")

    draw.text(pos, text, font=font, fill=(255,255,255), anchor="mm")


# ---------------------------------------------------
# COVER GENERATOR
# ---------------------------------------------------

def generate_cover(startup_idea):

    os.makedirs("charts", exist_ok=True)

    theme = get_theme(startup_idea)

    colors = [hex_to_rgb(c) for c in theme["gradient"]]

    # ----------------------------------------
    # CREATE GRADIENT BACKGROUND
    # ----------------------------------------

    img = mesh_gradient(WIDTH, HEIGHT, colors)

    img = add_noise(img)

    img = add_vignette(img)

    draw = ImageDraw.Draw(img)


    # ----------------------------------------
    # LOGO
    # ----------------------------------------

    logo = Image.open(LOGO_PATH).convert("RGBA")

    max_logo_width = WIDTH * 0.55

    scale = max_logo_width / logo.width

    logo = logo.resize(
        (int(logo.width*scale), int(logo.height*scale)),
        Image.LANCZOS
    )

    logo_x = (WIDTH - logo.width) // 2
    logo_y = int(HEIGHT * 0.18)

    img.paste(logo, (logo_x, logo_y), logo)

    # ----------------------------------------
    # FONTS
    # ----------------------------------------

    try:

        title_font = ImageFont.truetype("arial.ttf", 130)
        subtitle_font = ImageFont.truetype("arial.ttf", 70)
        small_font = ImageFont.truetype("arial.ttf", 50)

    except:

        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    # ----------------------------------------
    # TITLE
    # ----------------------------------------

    glow_rgb = hex_to_rgb(theme["chart"])

    draw_glow_text(
        draw,
        (WIDTH//2, int(HEIGHT*0.58)),
        "AI STARTUP COFOUNDER AGENT",
        title_font,
        glow_rgb
    )

    # ----------------------------------------
    # SMART IDEA TEXT
    # ----------------------------------------

    idea_text = generate_startup_headline(startup_idea)

    draw_glow_text(
        draw,
        (WIDTH//2, int(HEIGHT*0.66)),
        idea_text,
        subtitle_font,
        glow_rgb
    )
    # ----------------------------------------
    # METADATA
    # ----------------------------------------

    date = datetime.date.today()

    report_id = str(uuid.uuid4())[:8].upper()

    draw.text(
        (WIDTH//2, int(HEIGHT*0.90)),
        f"Date: {date}",
        fill=(210,210,210),
        font=small_font,
        anchor="mm"
    )

    draw.text(
        (WIDTH//2, int(HEIGHT*0.93)),
        f"Report ID: {report_id}",
        fill=(210,210,210),
        font=small_font,
        anchor="mm"
    )

    draw.text(
        (WIDTH//2, int(HEIGHT*0.96)),
        "Version 2.0",
        fill=(210,210,210),
        font=small_font,
        anchor="mm"
    )

    path = "charts/cover.png"

    img.save(path)

    return path