# -*- coding: utf-8 -*-
"""删除场景中 guid=a79441f3... 的“缺失脚本”组件（该组件无任何序列化字段，删除安全）"""
import io, os, re, shutil, sys

ROOT = r"D:/Unity/project/Unity2020_无敌香肠人派对/Unity2020_AIMaster"
GUID = "a79441f348de89743a2939f4d699eac1"
SCENES = [
    r"Assets/_Game/_Scenes/Form_Loading.unity",
    r"Assets/_Game/_Scenes/7_SkewerScurry.unity",
    r"Assets/_Game/_Scenes/9_OnTheCuttingBoard.unity",
    r"Assets/_Game/_Scenes/Scene_NangCup.unity",
    r"Assets/_Game/_Scripts/Tool/Nav/New Scene.unity",
    r"Assets/_Game/_Thinh_Asset/9_OnTheCuttingBoard/TestScene.unity",
]
APPLY = "--apply" in sys.argv
BK = os.path.join(ROOT, "_Backup_20261201_缺失脚本清理")
if APPLY:
    os.makedirs(BK, exist_ok=True)

for rel in SCENES:
    p = os.path.join(ROOT, rel)
    raw = io.open(p, encoding="utf-8", errors="replace", newline="").read()
    crlf = "\r\n" in raw
    s = raw.replace("\r\n", "\n")

    # 切分文档
    parts = re.split(r"(?m)^(--- !u!\d+ &-?\d+[^\n]*\n)", s)
    head = parts[0]
    docs = []
    for i in range(1, len(parts), 2):
        docs.append((parts[i], parts[i + 1]))  # (header, body)

    targets = []
    for h, b in docs:
        if h.startswith("--- !u!114 ") and ("guid: " + GUID) in b:
            fid = re.search(r"&(-?\d+)", h).group(1)
            go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
            targets.append((fid, go.group(1) if go else None))

    print("=" * 90)
    print(rel)
    if not targets:
        print("  无目标")
        continue
    for fid, gofid in targets:
        # 统计该 fileID 在别处的引用（排除自身文档头与其 GameObject 的 component 行）
        others = [m.start() for m in re.finditer(r"fileID: " + fid + r"\}", s)]
        goref = s.count("fileID: " + gofid + "}")
        print("  组件 &%s  所属 GameObject &%s  (该 fileID 出现 %d 次, GameObject 被引用 %d 次)"
              % (fid, gofid, len(others), goref))
        # 除“自身文档头”和“GameObject 的 m_Component 行”之外还有引用？
        extra = len(others) - 2
        if extra > 0:
            print("     !! 有 %d 处其它引用，需人工确认，跳过该场景" % extra)
            targets = []
            break

    if not targets:
        continue

    if not APPLY:
        continue

    # 备份
    dst = os.path.join(BK, rel.replace("/", "__"))
    if not os.path.exists(dst):
        shutil.copy2(p, dst)

    # 删除组件文档 & GameObject 的 component 行
    new_docs = []
    for h, b in docs:
        drop = False
        for fid, _ in targets:
            if h.startswith("--- !u!114 &" + fid):
                drop = True
            if h.startswith("--- !u!1 "):
                b = b.replace("  - component: {fileID: %s}\n" % fid, "")
        if not drop:
            new_docs.append((h, b))

    out = head + "".join(h + b for h, b in new_docs)
    if crlf:
        out = out.replace("\n", "\r\n")
    io.open(p, "w", encoding="utf-8", newline="").write(out)
    print("  已删除 %d 个缺失脚本组件" % len(targets))
