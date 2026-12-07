# -*- coding: utf-8 -*-
"""以 2 倍分辨率重绘中文 logo，解决放大显示时的模糊。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "_Backup_20261201_logo改前/Loading/logo-30s-2.png")
FONT = "C:/Windows/Fonts/msyhbd.ttc"

K = 2            # 输出倍率
S = 2            # 文字超采样倍率

TEXT_TOP = "30\u79d2"
TEXT_MAIN = "\u9999\u80a0\u4eba"
SIZE_TOP = 158 * K
SIZE_MAIN = 186 * K
TRACK_TOP = 10 * K
TRACK_MAIN = 18 * K
STROKE_TOP = 2 * K
STROKE_MAIN = 2 * K
POS_TOP = (516 * K, 160 * K)
POS_MAIN = (524 * K, 336 * K)

im = Image.open(SRC).convert("RGBA")
w0, h0 = im.size
im = im.resize((w0 * K, h0 * K), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
arr = np.array(im).astype(np.int16)
r, g, b, al = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
H, W = al.shape
yy, xx = np.mgrid[0:H, 0:W]

alpha = al > 20
is_red = alpha & (r > 110) & (g < 95) & (b < 95)
is_yellow = alpha & (r > 170) & (g > 105) & (b < 125)
is_white = alpha & (r > 215) & (g > 215) & (b > 215)

reg_saus_l = (xx < 178 * K) & (yy > 248 * K) & (yy < 418 * K)
reg_saus_r = (xx > 866 * K) & (yy > 248 * K) & (yy < 418 * K)
reg_ribbon = (yy > 432 * K)
reg_crown = (yy < 106 * K) & (xx > 440 * K) & (xx < 645 * K)

keep = np.zeros((H, W), bool)
keep |= alpha & (reg_saus_l | reg_saus_r)
keep |= is_red & reg_ribbon
keep |= is_white & (reg_ribbon | reg_crown)
keep |= alpha & reg_crown
keep &= alpha

deco = np.zeros((H, W, 4), np.uint8)
deco[keep] = arr[keep].astype(np.uint8)
print("keep px", int(keep.sum()))

_fc = {}


def text_mask(text, size, tracking=0, stroke=0):
    f = _fc.setdefault(size, ImageFont.truetype(FONT, size * S, index=0))
    tmp = Image.new("L", (10, 10))
    d = ImageDraw.Draw(tmp)
    widths = [d.textlength(ch, font=f) for ch in text]
    total = int(sum(widths) + tracking * S * max(0, len(text) - 1)) + (40 + 2 * stroke) * S
    box = f.getbbox(text)
    hh = box[3] - box[1] + (40 + 2 * stroke) * S
    m = Image.new("L", (total, hh), 0)
    dm = ImageDraw.Draw(m)
    x = 20 * S + stroke * S
    for ch, wd in zip(text, widths):
        dm.text((x - box[0], 20 * S + stroke * S - box[1]), ch, font=f, fill=255,
                stroke_width=stroke * S, stroke_fill=255)
        x += wd + tracking * S
    m = m.resize((m.width // S, m.height // S), Image.LANCZOS)
    return np.array(m.crop(m.getbbox()))


def shift(a, dx, dy):
    out = np.zeros_like(a)
    h, w = a.shape
    xs0, xs1 = max(0, dx), min(w, w + dx)
    xd0, xd1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, dy), min(h, h + dy)
    yd0, yd1 = max(0, -dy), min(h, h - dy)
    out[yd0:yd1, xd0:xd1] = a[ys0:ys1, xs0:xs1]
    return out


def extrude(a, depth):
    acc = a.copy()
    for d in range(1, depth + 1):
        acc |= shift(a, 0, d)
    return acc


def dilate(a, radius):
    m = Image.fromarray((a * 255).astype(np.uint8), "L")
    m = m.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    return np.array(m) > 128


def place(mask, center):
    ma = np.zeros((H, W), bool)
    mh, mw = mask.shape
    x0 = int(center[0] - mw / 2)
    y0 = int(center[1] - mh / 2)
    xs0, ys0 = max(0, x0), max(0, y0)
    xs1, ys1 = min(W, x0 + mw), min(H, y0 + mh)
    ma[ys0:ys1, xs0:xs1] = mask[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] > 120
    return ma


def vgrad_field(H, W, stops):
    ys = np.linspace(0, 1, H)
    out = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        vals = np.interp(ys, [s[0] for s in stops], [s[1][i] for s in stops])
        out[..., i] = vals[:, None]
    return out


def make_3d(ma, colors, depth=14, outline=6, outline_color=(61, 8, 114),
            hi_ratio=0.40, hi_alpha=110):
    out = np.zeros((H, W, 4), np.uint8)

    def put(m, rgb, a=255):
        ys, xs = np.nonzero(m)
        out[ys, xs, 0] = rgb[0]
        out[ys, xs, 1] = rgb[1]
        out[ys, xs, 2] = rgb[2]
        out[ys, xs, 3] = a

    put(dilate(ma, outline) & ~ma, outline_color)
    put(extrude(ma, depth), colors["depth"])
    grad = vgrad_field(H, W, colors["face"])
    ys, xs = np.nonzero(ma)
    out[ys, xs, 0] = grad[ys, xs, 0].astype(np.uint8)
    out[ys, xs, 1] = grad[ys, xs, 1].astype(np.uint8)
    out[ys, xs, 2] = grad[ys, xs, 2].astype(np.uint8)
    out[ys, xs, 3] = 255
    rows = np.where(ma.any(axis=1))[0]
    if len(rows):
        ytop, ybot = rows.min(), rows.max()
        lim = int(ytop + (ybot - ytop) * hi_ratio)
        band = ma.copy()
        band[lim:, :] = False
        ramp = np.clip(1.0 - (np.arange(H) - ytop) / max(1.0, (lim - ytop)), 0, 1)
        ys, xs = np.nonzero(band)
        a_new = (ramp[ys] * hi_alpha).astype(np.uint8)
        for i in range(3):
            out[ys, xs, i] = (out[ys, xs, i].astype(np.int16) * (255 - a_new) // 255
                              + colors["hi"][i] * a_new // 255).astype(np.uint8)
    return out, ma


canvas = np.zeros((H, W, 4), np.uint8)
m_top = place(text_mask(TEXT_TOP, SIZE_TOP, TRACK_TOP, STROKE_TOP), POS_TOP)
m_main = place(text_mask(TEXT_MAIN, SIZE_MAIN, TRACK_MAIN, STROKE_MAIN), POS_MAIN)
print("m_top px", int(m_top.sum()), "m_main px", int(m_main.sum()))

BLUE = {
    "face": [(0.0, (155, 244, 255)), (0.28, (74, 198, 252)), (0.66, (36, 118, 232)), (1.0, (20, 58, 190))],
    "depth": (14, 32, 118),
    "hi": (240, 255, 255),
}
YELLOW = {
    "face": [(0.0, (255, 249, 170)), (0.26, (255, 226, 62)), (0.60, (255, 158, 8)), (1.0, (238, 104, 3))],
    "depth": (163, 48, 12),
    "hi": (255, 255, 210),
}


def comp(dst, src):
    a1 = src[..., 3:4].astype(np.float32) / 255.0
    a0 = dst[..., 3:4].astype(np.float32) / 255.0
    out_a = a1 + a0 * (1 - a1)
    out_rgb = np.zeros((H, W, 3), np.float32)
    nz = out_a[..., 0] > 0
    for i in range(3):
        v = (src[..., i] * a1[..., 0] + dst[..., i] * a0[..., 0] * (1 - a1[..., 0]))
        out_rgb[..., i] = np.where(nz, v / np.maximum(out_a[..., 0], 1e-6), 0)
    res = np.zeros((H, W, 4), np.uint8)
    res[..., :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    res[..., 3] = np.clip(out_a[..., 0] * 255, 0, 255).astype(np.uint8)
    return res


t_main, _ = make_3d(m_main, YELLOW, depth=11 * K, outline=11 * K, hi_alpha=155)
t_top, _ = make_3d(m_top, BLUE, depth=9 * K, outline=10 * K, hi_ratio=0.45, hi_alpha=140)
canvas = comp(canvas, t_top)
canvas = comp(canvas, t_main)

union = keep | (canvas[..., 3] > 40)
outline_mask = dilate(union, 12 * K)
om = Image.fromarray((outline_mask * 255).astype(np.uint8), "L")
om = om.filter(ImageFilter.GaussianBlur(1.4))
outline_mask = np.array(om) > 100
base = np.zeros((H, W, 4), np.uint8)
by, bx = np.nonzero(outline_mask)
base[by, bx] = (61, 8, 114, 255)
final = comp(base, canvas)
final = comp(final, deco)

out_img = Image.fromarray(final, "RGBA")
# 外缘做 0.6px 抗锯齿，避免硬边
a = np.array(out_img).astype(np.float32)
al_layer = Image.fromarray(a[..., 3].astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.6))
a[..., 3] = np.array(al_layer)
out_img = Image.fromarray(a.astype(np.uint8), "RGBA")
out_img.save(os.path.join(BASE, "_logo_2x.png"))
print("saved", out_img.size)

prev = Image.new("RGB", out_img.size, (146, 224, 100))
prev.paste(out_img, (0, 0), out_img)
prev.resize((out_img.width // 2, out_img.height // 2), Image.LANCZOS).save(
    os.path.join(BASE, "_logo_2x_preview.png"))
print("done")
