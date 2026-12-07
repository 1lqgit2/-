# -*- coding: utf-8 -*-
"""列出 Form_Loading.unity 画布根节点的子物体顺序、名称、来源预制体、激活状态"""
import io, re

p = "Assets/_Game/_Scenes/Form_Loading.unity"
txt = io.open(p, encoding="utf-8", errors="ignore").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(-?\d+)\n(.*?)(?=^--- !u!|\Z)", txt, flags=re.M | re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))

def f(body, key):
    m = re.search(r"^\s*" + key + r":\s*(.+)$", body, flags=re.M)
    return m.group(1).strip() if m else None

def fid(s):
    m = re.search(r"fileID:\s*(-?\d+)", s or "")
    return m.group(1) if m else None

canvas_children = ["1213066246", "653580558", "1991261281", "86654704", "275585716",
                   "116595348", "758350697", "1664731868", "42446280"]

print("画布子物体顺序（后面的盖住前面的）：")
for i, rt in enumerate(canvas_children):
    t, body = docs.get(rt, ("?", ""))
    go = fid(f(body, "m_GameObject"))
    name = "?"
    active = "?"
    src = ""
    if go and go in docs:
        gt, gb = docs[go]
        name = f(gb, "m_Name") or "?"
        active = f(gb, "m_IsActive")
        corr = f(gb, "m_CorrespondingSourceObject")
        if corr and "fileID: 0" not in corr:
            src = "  <- prefab " + (fid(corr) or "")
    else:
        # stripped 节点：直接找 stripped GameObject
        for did, (dt, db) in docs.items():
            if dt == "1" and fid(f(db, "m_GameObject") or "") == go:
                pass
    print("  [%d] rt=%s go=%s name=%s active=%s%s" % (i, rt, go, name, active, src))
