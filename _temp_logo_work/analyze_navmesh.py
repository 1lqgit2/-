# -*- coding: utf-8 -*-
import os, re, collections

ROOT = r"D:/Unity/project/Unity2020_无敌香肠人派对/Unity2020_AIMaster/Assets"
GUIDS = {
    "0b9b50ea0537c684e9a0917308beb3f9": "NavMeshSurface",
    "87e034e53099439419f41ee588b659d5": "NavMeshLink",
    "8018894f0979cac4c8aef12bd51512cf": "NavMeshModifier",
    "e7883f848d163584193b10aacf0e1426": "NavMeshModifierVolume",
    "4b0917bf9005c214e8c4f4440a293ef5": "NavigationBaker",
}
# 官方包 com.unity.ai.navigation 里的同名脚本 guid（如果还有残留引用会显示为 missing script）
PKG_GUIDS = {
    "a4c2b1e8f96c3471b8a9d8e2f0b1c3d4": "?",
}

blocks = collections.defaultdict(list)  # signature -> [(file, objname, fields)]

for dirpath, dirnames, filenames in os.walk(ROOT):
    for fn in filenames:
        if not fn.lower().endswith((".prefab", ".unity", ".asset")):
            continue
        p = os.path.join(dirpath, fn)
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if not any(g in txt for g in GUIDS):
            continue
        # split into documents
        docs = re.split(r"^--- !u!(\d+) &(-?\d+)", txt, flags=re.M)
        # docs: [preamble, classid, fileid, body, classid, fileid, body, ...]
        cur_name = ""
        for i in range(1, len(docs), 3):
            cls = docs[i]
            body = docs[i + 2]
            m = re.search(r"^  m_Name: (.*)$", body, flags=re.M)
            if m:
                cur_name = m.group(1).strip()
            if cls != "114":
                continue
            ms = re.search(r"m_Script: \{fileID: \d+, guid: ([0-9a-f]+)", body)
            if not ms:
                continue
            g = ms.group(1)
            if g not in GUIDS:
                continue
            keys = re.findall(r"^  ([A-Za-z_][A-Za-z0-9_]*):", body, flags=re.M)
            keys = [k for k in keys if k not in ("m_ObjectHideFlags", "m_CorrespondingSourceObject",
                                                "m_PrefabInstance", "m_PrefabAsset", "m_GameObject",
                                                "m_Enabled", "m_EditorHideFlags", "m_Script",
                                                "m_Name", "m_EditorClassIdentifier")]
            sig = GUIDS[g] + " :: " + ",".join(keys)
            blocks[sig].append((os.path.relpath(p, ROOT), cur_name))

for sig in sorted(blocks):
    items = blocks[sig]
    print("=" * 100)
    print("[%d 处] %s" % (len(items), sig))
    for f, n in items[:6]:
        print("    -", f, "|", n)
    if len(items) > 6:
        print("    ... 其余 %d 处" % (len(items) - 6))
print("\n总共签名组:", len(blocks))
