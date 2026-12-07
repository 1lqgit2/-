import io, re, sys

P = sys.argv[1] if len(sys.argv) > 1 else "Assets/_Game/_Scenes/Form_Home.unity"
t = io.open(P, encoding="utf-8", errors="ignore").read().replace("\r\n", "\n")
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=^--- !u!|\Z)", t, flags=re.M | re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))

RE_COMP = re.compile(r"m_Component:[ \t]*\n((?:[ \t]*-[ \t]*component:[ \t]*\{fileID:[ \t]*-?\d+\}[ \t]*\n)*)")
RE_KIDS = re.compile(r"m_Children:[ \t]*\n((?:[ \t]*-[ \t]*\{fileID:[ \t]*-?\d+\}[ \t]*\n)*)")
RE_FATHER = re.compile(r"m_Father:[ \t]*\{fileID:[ \t]*(-?\d+)\}")


def nm(g):
    b = docs.get(g)
    if not b:
        return "?" + str(g)
    mm = re.search(r"^  m_Name:[ \t]*(.*)$", b[1], re.M)
    return mm.group(1).strip() if mm else "?"


def go_of_rt(rt):
    b = docs.get(rt)
    if not b:
        return None
    mm = re.search(r"m_GameObject:[ \t]*\{fileID:[ \t]*(-?\d+)\}", b[1])
    return mm.group(1) if mm else None


def rt_of_go(g):
    b = docs.get(g)
    if not b:
        return None
    mm = RE_COMP.search(b[1])
    if not mm:
        return None
    for c in re.findall(r"fileID:[ \t]*(-?\d+)", mm.group(1)):
        if docs.get(c, ("",))[0] == "224":
            return c
    return None


def kids(rt):
    b = docs.get(rt)
    if not b:
        return []
    mm = RE_KIDS.search(b[1])
    return re.findall(r"fileID:[ \t]*(-?\d+)", mm.group(1)) if mm else []


def active(g):
    b = docs.get(g)
    mm = re.search(r"m_IsActive:[ \t]*(\d+)", b[1]) if b else None
    return mm.group(1) == "1" if mm else True


# 找 Canvas 组件
canvases = []
for fid, (ty, b) in docs.items():
    if ty == "223":
        g = re.search(r"m_GameObject:[ \t]*\{fileID:[ \t]*(-?\d+)\}", b).group(1)
        so = re.search(r"m_SortingOrder:[ \t]*(-?\d+)", b)
        canvases.append((int(so.group(1)) if so else 0, nm(g), g))

for order, name, g in sorted(canvases):
    rt = rt_of_go(g)
    print("\n### %s  sortingOrder=%d  (GO %s)" % (name, order, g))
    if rt is None:
        print("   (无 RT)")
        continue
    for c in kids(rt):
        cg = go_of_rt(c)
        tag = ""
        if cg:
            # 判断是否 prefab 实例
            inst = re.search(r"m_PrefabInstance:[ \t]*\{fileID:[ \t]*(-?\d+)\}", docs[c][1])
            if inst and inst.group(1) != "0":
                tag = " [inst]"
        print("   - %-30s active=%s%s" % (nm(cg) if cg else "?", "Y" if cg and active(cg) else "N", tag))
