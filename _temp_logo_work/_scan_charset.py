# -*- coding: utf-8 -*-
"""扫描工程内所有可能显示的文本，导出中文字符集，用于重建 TMP SDF 图集"""
import os, io, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "Assets")

chars = set()

# 1) 基础 ASCII
for c in range(0x20, 0x7F):
    chars.add(chr(c))

# 2) 常用中文标点与符号
for ch in "、。，！？；：（）【】《》〈〉“”‘’…—·％＋－×÷＝／～￥×÷°±©®™←→↑↓★☆●○◆◇■□▲△▼▽":
    chars.add(ch)

# 3) 预制体 / 场景 / 资源里的文本字段
TEXT_KEYS = ("m_text:", "m_Text:", "nameDisplay:", "GameInfo:", "description:", "m_Caption:")
scanned = 0
for root, dirs, files in os.walk(ASSETS):
    for fn in files:
        low = fn.lower()
        if not (low.endswith(".prefab") or low.endswith(".unity") or low.endswith(".asset")):
            continue
        p = os.path.join(root, fn)
        try:
            lines = io.open(p, encoding="utf-8", errors="ignore").read().splitlines()
        except Exception:
            continue
        scanned += 1
        i = 0
        while i < len(lines):
            line = lines[i]
            s = line.strip()
            if any(s.startswith(k) for k in TEXT_KEYS):
                buf = s
                # 跨行单引号标量：直到出现闭合引号
                if s.count("'") % 2 == 1:
                    i += 1
                    while i < len(lines):
                        buf += "\n" + lines[i]
                        if lines[i].count("'") % 2 == 1:
                            break
                        i += 1
                for ch in buf:
                    if ord(ch) > 0x2000:
                        chars.add(ch)
            i += 1

# 4) 脚本里的字符串字面量（含拼接的硬编码中文）
cs_files = 0
lit_re = re.compile(r'\$?@?"((?:[^"\\]|\\.)*)"')
for root, dirs, files in os.walk(ASSETS):
    for fn in files:
        if not fn.endswith(".cs"):
            continue
        p = os.path.join(root, fn)
        cs_files += 1
        try:
            src = io.open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for m in lit_re.finditer(src):
            for ch in m.group(1):
                if ord(ch) > 0x2000:
                    chars.add(ch)

# 5) 旧字符集文件兜底
old = os.path.join(BASE, "DroidSansFallback_Charset.txt")
if os.path.exists(old):
    for ch in io.open(old, encoding="utf-8", errors="ignore").read():
        if ch.strip():
            chars.add(ch)

chars.discard("\n")
chars.discard("\r")
chars.discard("\t")
cs = "".join(sorted(chars))

cjk = [c for c in cs if 0x4E00 <= ord(c) <= 0x9FFF]
other = [c for c in cs if not (0x4E00 <= ord(c) <= 0x9FFF) and ord(c) > 0x2000]
print("扫描预制体/场景/资源: %d 个" % scanned)
print("扫描脚本: %d 个" % cs_files)
print("总字符数: %d（汉字 %d，其他符号 %d，ASCII %d）" % (
    len(cs), len(cjk), len(other), len([c for c in cs if ord(c) < 0x80])))

out = os.path.join(BASE, "DroidSansFallback_Charset.txt")
io.open(out, "w", encoding="utf-8", newline="\n").write(cs)
print("已写入", out)
print("汉字样例:", "".join(cjk[:80]))
