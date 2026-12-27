#!/usr/bin/env python3
"""Booked Mic QR variants -> App Store. Theme: brand blue #0175C2 (icons), white."""
import os, sys
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer, SquareModuleDrawer

BACK = "#FFFFFF"
PALE = "#EAF4FC"
BLUE = "#0175C2"
NAVY = "#0B2A4A"
WHITE = "#FFFFFF"
LOGO = os.path.join(os.path.dirname(__file__), "../../assets/icon/icon-512.png")

def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))

def padded_logo(path, outdir):
    from PIL import Image, ImageDraw
    dst = os.path.join(outdir, "_logo_pad.png")
    if os.path.exists(dst): return dst
    size, pad = 220, 44
    src = Image.open(path).convert("RGB").resize((size,size), Image.LANCZOS)
    card = Image.new("RGB",(size+pad*2,)*2, rgb(BACK))
    mask = Image.new("L", card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,card.size[0]-1,card.size[1]-1), radius=26, fill=255)
    card.putalpha(mask); card.paste(src,(pad,pad)); card.save(dst); return dst

def build(url, outdir, name, drawer, mask, logo_pad=None):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=24, border=4)
    qr.add_data(url)
    kw = dict(image_factory=StyledPilImage, module_drawer=drawer, color_mask=mask)
    if logo_pad: kw["embeded_image_path"] = logo_pad
    img = qr.make_image(**kw).convert("RGB")
    p = os.path.join(outdir, name + ".png"); img.save(p); return p

def main():
    url = sys.argv[1]; outdir = sys.argv[2] if len(sys.argv)>2 else "out"
    os.makedirs(outdir, exist_ok=True)
    pad = padded_logo(LOGO, outdir)
    v = [
        ("1-blue-on-white", RoundedModuleDrawer(radius_ratio=0.85), SolidFillColorMask(rgb(WHITE), rgb(BLUE)), None),
        ("2-navy-on-pale", SquareModuleDrawer(), SolidFillColorMask(rgb(PALE), rgb(NAVY)), None),
        ("3-logo-card", RoundedModuleDrawer(radius_ratio=0.85), SolidFillColorMask(rgb(WHITE), rgb(NAVY)), pad),
    ]
    for n,d,m,p in v: print(build(url,outdir,n,d,m,p))
if __name__ == "__main__": main()
