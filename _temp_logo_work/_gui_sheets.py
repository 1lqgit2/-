# -*- coding: utf-8 -*-
"""把 _GUI 下的图片拼成带编号的网格图，便于人工/视觉模型找出仍含英文的图。"""
import os
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(BASE, "Assets/_Game/_GUI")

files = []
for dp, dn, fn in os.walk(GUI):
    for f in sorted(fn):
        if f.lower().endswith(".png"):
            files.append(os.path.join(dp, f))
files.sort()

CELL_W, CELL_H = 240, 160
COLS, ROWS = 7, 5
PER = COLS * ROWS

mapping = []
for page in range((len(files) + PER - 1) // PER):
    sheet = Image.new("RGB", (COLS * CELL_W, ROWS * CELL_H), (245, 245, 245))
    d = ImageDraw.Draw(sheet)
    chunk = files[page * PER:(page + 1) * PER]
    for i, p in enumerate(chunk):
        idx = page * PER + i + 1
        cx, cy = (i % COLS) * CELL_W, (i // COLS) * CELL_H
        d.rectangle([cx, cy, cx + CELL_W - 1, cy + CELL_H - 1], outline=(200, 200, 200))
        try:
            im = Image.open(p).convert("RGBA")
            im.thumbnail((CELL_W - 24, CELL_H - 30), Image.LANCZOS)
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
            bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB"), (cx + (CELL_W - im.width) // 2, cy + 22 + (CELL_H - 30 - im.height) // 2))
        except Exception as e:
            d.text((cx + 8, cy + 60), "ERR", fill=(200, 0, 0))
        d.text((cx + 4, cy + 4), str(idx), fill=(0, 0, 0))
        mapping.append((idx, os.path.relpath(p, GUI).replace("\\", "/")))
    out = os.path.join(BASE, "_gui_sheet_%d.png" % (page + 1))
    sheet.save(out)
    print("sheet", out, len(chunk))

with open(os.path.join(BASE, "_gui_index.txt"), "w", encoding="utf-8") as f:
    for idx, rel in mapping:
        f.write("%d\t%s\n" % (idx, rel))
print("total", len(files))
