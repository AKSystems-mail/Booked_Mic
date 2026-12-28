#!/usr/bin/env python3
"""Square share card for Booked Mic, styled after the app's home screen:
blue title bar, pastel sky->lilac gradient, shadowed plum/azure role circles.

Run: /usr/bin/python3 make_card.py -> out/card-booked-mic.png
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import make_qr as q
from qrcode.image.styles.colormasks import RadialGradiantColorMask
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer

OUT = os.path.join(os.path.dirname(__file__), "out")
URL = "https://apps.apple.com/app/id6747945654"
SANS = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"

NAVY, PALE = q.rgb(q.NAVY), q.rgb(q.PALE)
BAR = (40, 161, 234)       # app bar blue from the home screen
PLUM = (107, 27, 160)      # Host circle
AZURE = (29, 135, 216)     # Performer circle
CHARCOAL = (52, 58, 70)
WHITE = (255, 255, 255)
STOPS = [(159, 208, 248), (188, 195, 242), (227, 185, 233)]  # sky -> periwinkle -> lilac


def f(size, wght):
    font = ImageFont.truetype(SANS, size)
    font.set_variation_by_axes([wght])
    return font


def gradient(w, h, stops):
    strip = Image.new("RGB", (1, len(stops)))
    for i, c in enumerate(stops):
        strip.putpixel((0, i), c)
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def qr_card(base, qr_png, box, pad, radius=34):
    x, y, size = box
    card = Image.new("RGB", (size, size), WHITE)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    inner = size - pad * 2
    card.paste(Image.open(qr_png).convert("RGB").resize((inner, inner), Image.Resampling.LANCZOS),
               (pad, pad))
    base.paste(card, (x, y), mask)


def circle(base, cx, cy, r, color, icon):
    """Shadowed flat circle with a white glyph, as on the home screen."""
    sh = Image.new("L", base.size, 0)
    ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 8, cx + r, cy + r + 8), fill=58)
    base.paste(Image.new("RGB", base.size, (40, 40, 60)), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(base)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    if icon == "mic":
        w, h = r * 0.40, r * 0.68
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=w / 2,
                            fill=WHITE)
        d.arc((cx - r * 0.42, cy - r * 0.05, cx + r * 0.42, cy + r * 0.46), 20, 160,
              fill=WHITE, width=int(r * 0.11))
        d.rectangle((cx - r * 0.05, cy + r * 0.42, cx + r * 0.05, cy + r * 0.66), fill=WHITE)
    else:  # performer: head + shoulders
        d.ellipse((cx - r * 0.24, cy - r * 0.46, cx + r * 0.24, cy - r * 0.02), fill=WHITE)
        d.pieslice((cx - r * 0.50, cy + r * 0.06, cx + r * 0.50, cy + r * 0.90), 180, 360,
                   fill=WHITE)


def build():
    W = H = 1080
    os.makedirs(OUT, exist_ok=True)
    qr_png = q.build(URL, OUT, "_card-qr", RoundedModuleDrawer(radius_ratio=0.6),
                     RadialGradiantColorMask(back_color=PALE, center_color=AZURE,
                                             edge_color=NAVY))

    im = Image.new("RGB", (W, H), WHITE)
    bar_h = 150
    im.paste(gradient(W, H - bar_h, STOPS), (0, bar_h))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, bar_h), fill=BAR)
    d.text((W // 2, bar_h // 2), "Booked Mic", font=f(72, 800), fill=WHITE, anchor="mm")

    size = 428
    qr_card(im, qr_png, ((W - size) // 2, 214, size), pad=26)

    d.text((W // 2, 700), "The paper sign-up sheet, gone live.", font=f(40, 800),
           fill=CHARCOAL, anchor="ma")
    d.text((W // 2, 752), "Hosts run the list. Comics join by QR.", font=f(32, 500),
           fill=(86, 96, 116), anchor="ma")

    circle(im, W // 2 - 110, 902, 62, PLUM, "mic")
    circle(im, W // 2 + 110, 902, 62, AZURE, "user")
    d.text((W // 2 - 110, 974), "Host", font=f(30, 800), fill=PLUM, anchor="ma")
    d.text((W // 2 + 110, 974), "Performer", font=f(30, 800), fill=AZURE, anchor="ma")

    path = os.path.join(OUT, "card-booked-mic.png")
    im.save(path)
    return path


if __name__ == "__main__":
    p = build()
    print(p, Image.open(p).size)
