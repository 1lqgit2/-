# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "Assets")

FONTS = [
    ("_Game/_Font/\u6c49\u4eea\u8776\u8bed\u4f53\u7b80 1.TTF", "hanyi"),
    ("_Game/_Font/MainFont.ttf", "main"),
    ("AdSDK/Font/DroidSansFallback.ttf", "droid"),
    ("_Game/_Font/GAMEFONT.TTF", "gamefont"),
    ("_Game/_Font/panton-rust-black-base.ttf", "panton"),
    ("_Game/_Font/VLBOOSTERNEXTFY-BLACK.OTF", "vl"),
    ("_Game/_Font/BAHNSCHRIFT.TTF", "bahn"),
    ("_Game/_Font/Amelia-Rounded-Black.ttf", "amelia"),
    ("_Game/_Font/BALOOTHAMBI-REGULAR.TTF", "baloo"),
]

TEXT = "\u9999\u80a0\u4eba30\u79d2"
W, rowH = 1100, 130
canvas = Image.new("RGB", (W, rowH * len(FONTS)), (30, 30, 40))
d = ImageDraw.Draw(canvas)
for i, (p, tag) in enumerate(FONTS):
    y = i * rowH
    try:
        f = ImageFont.truetype(os.path.join(ASSETS, p), 76)
        d.text((10, y + 22), TEXT, font=f, fill=(255, 235, 60))
        d.text((760, y + 50), tag, fill=(120, 255, 120))
    except Exception as e:
        d.text((10, y + 45), "%s ERR %s" % (tag, e), fill=(255, 90, 90))
canvas.save(os.path.join(BASE, "_font_test.png"))
print("saved", os.path.join(BASE, "_font_test.png"))
