# -*- coding: utf-8 -*-
import os, re, io, sys

ROOT = r"D:/Unity/project/Unity2020_无敌香肠人派对/Unity2020_AIMaster/Assets"
SKIP_DIRS = ["Spine", "spine-unity", "Editor", "ThirdParty", "Plugins", "Firebase", "AppsFlyer", "Extension", "MaxSdk", "Demigiant", "ToonSketch", "NiceVibrations"]

CJK = re.compile(r"[\u4e00-\u9fff]")
VIET = re.compile(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵĂÂĐÊÔƠƯ]")
# Debug.Log( "literal"
DBG = re.compile(r"Debug\.Log(?:Warning|Error)?\s*\(\s*\"((?:[^\"\\]|\\.)*)\"")

rows = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in ("Spine", "spine-unity")]
    low = dirpath.replace("\\", "/").lower()
    if any(s.lower() in low for s in SKIP_DIRS):
        continue
    for fn in filenames:
        if not fn.endswith(".cs"):
            continue
        p = os.path.join(dirpath, fn)
        try:
            txt = io.open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for i, line in enumerate(txt.splitlines(), 1):
            m = DBG.search(line)
            if not m:
                continue
            s = m.group(1)
            if not s:
                continue
            has_cjk = bool(CJK.search(s))
            has_latin = bool(re.search(r"[A-Za-z]{2,}", s))
            has_viet = bool(VIET.search(s))
            if has_viet or (has_latin and not has_cjk):
                rows.append((os.path.relpath(p, ROOT).replace("\\", "/"), i, s))

print("TOTAL %d" % len(rows))
for r in rows:
    print("%s:%d|%s" % r)
