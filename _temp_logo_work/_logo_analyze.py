# -*- coding: utf-8 -*-
import os
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "Assets/_Game/_GUI/Loading/logo-30s-2.png")
im = Image.open(SRC).convert("RGBA")
w, h = im.size
px = im.load()

def classify(r, g, b, a):
    if a < 20:
        return "T"
    # 深紫外框
    if r < 110 and g < 70 and b > 90 and b < 200:
        return "P"
    # 蓝
    if b > 150 and b > r + 60 and g < 200:
        return "B"
    # 黄/橙
    if r > 180 and g > 120 and b < 110:
        return "Y"
    # 红/深红
    if r > 120 and g < 90 and b < 90:
        return "R"
    if r > 220 and g > 220 and b > 220:
        return "W"
    return "?"

counts = {}
bbox = {}
for y in range(h):
    for x in range(w):
        c = classify(*px[x, y])
        counts[c] = counts.get(c, 0) + 1
        if c in "PBYRW":
            bx = bbox.get(c)
            if bx is None:
                bbox[c] = [x, y, x, y]
            else:
                bx[0] = min(bx[0], x); bx[1] = min(bx[1], y)
                bx[2] = max(bx[2], x); bx[3] = max(bx[3], y)

print("counts", counts)
for k, v in bbox.items():
    print(k, "bbox", v, "size", v[2] - v[0] + 1, v[3] - v[1] + 1)

# 输出分类彩图，便于目视
out = Image.new("RGB", (w, h), (20, 20, 20))
op = out.load()
COL = {"T": (0, 0, 0), "P": (90, 20, 170), "B": (0, 160, 255), "Y": (255, 200, 0), "R": (220, 30, 30), "W": (255, 255, 255), "?": (90, 90, 90)}
for y in range(h):
    for x in range(w):
        op[x, y] = COL[classify(*px[x, y])]
out.save(os.path.join(BASE, "_logo_class.png"))

# 行剖面：每行非透明 x 范围
print("--- row profile (every 20px) ---")
for y in range(0, h, 20):
    xs = [x for x in range(w) if px[x, y][3] > 20]
    if xs:
        print("y=%3d  x:[%4d..%4d]  n=%d" % (y, min(xs), max(xs), len(xs)))
