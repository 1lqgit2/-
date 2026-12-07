# -*- coding: utf-8 -*-
import os, re, collections

ROOT = r"D:/Unity/project/Unity2020_无敌香肠人派对/Unity2020_AIMaster"

# 1. 收集所有 meta guid -> 路径
guid2path = {}
meta_re = re.compile(r"^guid: ([0-9a-f]{32})", re.M)
for base in ("Assets", "Packages", "Library/PackageCache"):
    for dp, dn, fns in os.walk(os.path.join(ROOT, base)):
        for fn in fns:
            if fn.endswith(".meta"):
                p = os.path.join(dp, fn)
                try:
                    txt = open(p, encoding="utf-8", errors="replace").read(400)
                except Exception:
                    continue
                m = meta_re.search(txt)
                if m:
                    guid2path[m.group(1)] = os.path.join(dp, fn)[:-5]

print("resolvable guids:", len(guid2path))

# 2. 扫描 scene/prefab 里的 MonoBehaviour
missing = collections.defaultdict(list)   # guid -> [(file, go_name)]
main_camera = []
for dp, dn, fns in os.walk(os.path.join(ROOT, "Assets")):
    for fn in fns:
        if not fn.lower().endswith((".unity", ".prefab")):
            continue
        p = os.path.join(dp, fn)
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        rel = os.path.relpath(p, ROOT)
        if "m_Name: Main Camera" in txt:
            main_camera.append(rel)
        docs = re.split(r"^--- !u!(\d+) &(-?\d+)", txt, flags=re.M)
        # 建立 fileID -> GameObject 名字
        id2name = {}
        for i in range(1, len(docs), 3):
            cls, fid, body = docs[i], docs[i+1], docs[i+2]
            if cls == "1":
                m = re.search(r"^  m_Name: (.*)$", body, flags=re.M)
                if m:
                    id2name[fid] = m.group(1).strip()
        for i in range(1, len(docs), 3):
            cls, body = docs[i], docs[i+2]
            if cls != "114":
                continue
            ms = re.search(r"m_Script: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]+))?", body)
            if not ms:
                continue
            g = ms.group(2)
            if g is None or g not in guid2path:
                go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
                nm = id2name.get(go.group(1), "?") if go else "?"
                missing[g or "<no-guid>"].append((rel, nm))

print("\n================ 无法解析的脚本引用 ================")
if not missing:
    print("无")
for g, items in sorted(missing.items(), key=lambda kv: -len(kv[1])):
    print("\n[guid %s] %d 处" % (g, len(items)))
    for f, n in items[:10]:
        print("    -", f, "| GameObject:", n)
    if len(items) > 10:
        print("    ... 其余 %d 处" % (len(items) - 10))

print("\n================ 含 Main Camera 的文件 ================")
for f in main_camera:
    print("   ", f)
