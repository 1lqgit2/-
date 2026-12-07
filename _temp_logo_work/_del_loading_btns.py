import io, re, sys

P = "Assets/_Game/_Scenes/Form_Loading.unity"
txt = io.open(P, encoding="utf-8", errors="ignore").read()
nl = "\r\n" if "\r\n" in txt else "\n"
t = txt.replace("\r\n", "\n")

# 按文档切分
chunks = []
for m in re.finditer(r"^--- !u!(\d+) &(-?\d+)(.*?)(?=^--- !u!|\Z)", t, flags=re.M | re.S):
    chunks.append({"type": m.group(1), "id": m.group(2), "head": m.group(3).split("\n")[0], "body": m.group(3)})

docs = {c["id"]: c for c in chunks}


def m1(body, pat):
    m = re.search(pat, body, re.M)
    return m.group(1) if m else None


def go_name(gid):
    d = docs.get(gid)
    return m1(d["body"], r"^  m_Name: (.*)$") if d else None


def go_of_rt(rt):
    d = docs.get(rt)
    return m1(d["body"], r"m_GameObject: \{fileID: (-?\d+)\}") if d else None


def comps_of_go(gid):
    d = docs.get(gid)
    if not d:
        return []
    m = re.search(r"  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)*)", d["body"])
    return re.findall(r"fileID: (-?\d+)", m.group(1)) if m else []


def rt_of_go(gid):
    for c in comps_of_go(gid):
        if docs.get(c, {}).get("type") == "224":
            return c
    return None


def children_of(rt):
    d = docs.get(rt)
    if not d:
        return []
    m = re.search(r"  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)", d["body"])
    return re.findall(r"fileID: (-?\d+)", m.group(1)) if m else []


def father_of(rt):
    d = docs.get(rt)
    return m1(d["body"], r"m_Father: \{fileID: (-?\d+)\}") if d else None


targets = []
for c in chunks:
    if c["type"] == "1" and go_name(c["id"]) in ("jiliBtn", "cebianBtn"):
        targets.append((go_name(c["id"]), c["id"]))

print("命中:", targets)

kill = set()
for name, gid in targets:
    rt = rt_of_go(gid)
    print("\n[%s] GO=%s RT=%s father=%s" % (name, gid, rt, father_of(rt)))
    # 递归
    stack = [rt]
    seen = set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        kill.add(cur)
        g = go_of_rt(cur)
        if g:
            kill.add(g)
            for c in comps_of_go(g):
                kill.add(c)
        stack.extend(children_of(cur))
    print("  涉及对象数:", len(seen))

# 检查这些对象里是否有组件引用了外部其他 fileID，或外部引用了它们
killed_go = {x for x in kill if docs.get(x, {}).get("type") == "1"}
print("\n待删对象总数:", len(kill))

# 检查外部引用
external_refs = []
for c in chunks:
    if c["id"] in kill:
        continue
    for ref in re.findall(r"\{fileID: (-?\d+)\}", c["body"]):
        if ref in kill:
            external_refs.append((c["type"], c["id"], go_name(c["id"]) if c["type"] == "1" else "", ref, docs.get(ref, {}).get("type")))
print("外部对它们仍有引用（需处理）:")
for e in external_refs:
    print("  ", e)
