# -*- coding: utf-8 -*-
"""粗略解析 Unity prefab/scene，输出 UI 节点的名称、父节点、锚点、位置与尺寸"""
import io, re, sys, json

path = sys.argv[1]
want = sys.argv[2:] if len(sys.argv) > 2 else []

txt = io.open(path, encoding="utf-8", errors="ignore").read()
blocks = re.split(r"^--- !u!(\d+) &(-?\d+)", txt, flags=re.M)
# blocks: [pre, type, id, body, type, id, body, ...]
docs = {}
for i in range(1, len(blocks), 3):
    t, fid, body = blocks[i], blocks[i+1], blocks[i+2]
    docs[fid] = (t, body)

def field(body, key, default=None):
    m = re.search(r"^\s*" + key + r":\s*(.+)$", body, flags=re.M)
    return m.group(1).strip() if m else default

name_of = {}
go_of_rt = {}
rt_of_go = {}
for fid, (t, body) in docs.items():
    if t == "1":
        name_of[fid] = field(body, "m_Name", "?")
    elif t == "224":
        go_of_rt[fid] = field(body, "m_GameObject", "")
        rt_of_go.setdefault(go_of_rt[fid], fid)

def go_id(s):
    m = re.search(r"fileID:\s*(-?\d+)", s or "")
    return m.group(1) if m else None

rows = []
for fid, (t, body) in docs.items():
    if t != "224":
        continue
    go = go_id(field(body, "m_GameObject"))
    nm = name_of.get(go, "?")
    father = go_id(field(body, "m_Father"))
    father_name = name_of.get(go_of_rt.get(father, ""), "-")
    amin = field(body, "m_AnchorMin")
    amax = field(body, "m_AnchorMax")
    pos = field(body, "m_AnchoredPosition")
    size = field(body, "m_SizeDelta")
    scale = field(body, "m_LocalScale")
    active = field(docs.get(go, ("", ""))[1], "m_IsActive", "1") if go in docs else "1"
    rows.append((nm, father_name, amin, amax, pos, size, scale))

if want:
    rows = [r for r in rows if any(w.lower() in r[0].lower() for w in want)]

for nm, fa, amin, amax, pos, size, scale in rows:
    print("%-34s <- %-22s amin=%s amax=%s pos=%s size=%s scale=%s" % (nm, fa, amin, amax, pos, size, scale))
print("--- 节点总数 %d ---" % len(rows))
