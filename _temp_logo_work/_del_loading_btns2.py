import io, re, shutil, os

P = "Assets/_Game/_Scenes/Form_Loading.unity"
BAK = "_Backup_20261201_Loading按钮删除前/Form_Loading.unity"
os.makedirs(os.path.dirname(BAK), exist_ok=True)
shutil.copy2(P, BAK)

txt = io.open(P, encoding="utf-8", errors="ignore").read()
NL = "\r\n" if "\r\n" in txt else "\n"
t = txt.replace("\r\n", "\n")

pat = re.compile(r"^--- !u!(\d+) &(-?\d+)([^\n]*)\n(.*?)(?=^--- !u!|\Z)", re.M | re.S)
blocks = []  # (header, body, fullstart, fullend)
for m in pat.finditer(t):
    blocks.append({
        "type": m.group(1), "id": m.group(2), "tail": m.group(3),
        "body": m.group(4), "start": m.start(), "end": m.end()
    })
docs = {b["id"]: b for b in blocks}


def m1(body, p):
    mm = re.search(p, body, re.M)
    return mm.group(1) if mm else None


def comps_of_go(gid):
    d = docs.get(gid)
    pat_c = re.compile(r"  m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)*)")
    mm = pat_c.search(d["body"]) if d else None
    return re.findall(r"fileID: (-?\d+)", mm.group(1)) if mm else []


def children_of(rt):
    d = docs.get(rt)
    mm = re.search(r"  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)", d["body"]) if d else None
    return re.findall(r"fileID: (-?\d+)", mm.group(1)) if mm else []


def go_of_rt(rt):
    return m1(docs[rt]["body"], r"m_GameObject: \{fileID: (-?\d+)\}")


def rt_of_go(gid):
    for c in comps_of_go(gid):
        if docs.get(c, {}).get("type") == "224":
            return c
    return None


go_ids = []
for b in blocks:
    if b["type"] == "1":
        nm = m1(b["body"], r"^  m_Name: (.*)$")
        if nm in ("cebianBtn", "jiliBtn"):
            go_ids.append(b["id"])

kill = set()
parents = set()
for gid in go_ids:
    rt = rt_of_go(gid)
    father = m1(docs[rt]["body"], r"m_Father: \{fileID: (-?\d+)\}")
    parents.add(father)
    stack, seen = [rt], set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        kill.add(cur)
        g = go_of_rt(cur)
        if g:
            kill.add(g)
            kill.update(comps_of_go(g))
        stack.extend(children_of(cur))

print("删除 GO:", go_ids)
print("涉及对象:", len(kill), "父节点:", parents)

# 1) 全文本删除这些文档（倒序）
t2 = t
for bid in sorted(kill, key=lambda x: docs[x]["start"], reverse=True):
    b = docs[bid]
    t2 = t2[:b["start"]] + t2[b["end"]:]

# 2) 从父节点 m_Children 移除
for f in parents:
    if f in kill:
        continue
    lines = t2.split("\n")
    out = []
    in_root = False
    removed = 0
    for i, ln in enumerate(lines):
        if ln == "--- !u!224 &%s" % f or ln.startswith("--- !u!224 &%s " % f):
            in_root = True
            out.append(ln)
            continue
        if in_root and ln.startswith("--- !u!"):
            in_root = False
        if in_root:
            mm = re.match(r"  - \{fileID: (-?\d+)\}$", ln)
            if mm and mm.group(1) in kill:
                removed += 1
                continue
        out.append(ln)
    t2 = "\n".join(out)
    print("父 %s 移除子项: %d" % (f, removed))

io.open(P, "w", encoding="utf-8", newline="\n").write(t2)

# 校验
chk = io.open(P, encoding="utf-8").read()
print("\n剩余 jiliBtn/cebianBtn 文本出现次数:", chk.count("jiliBtn") + chk.count("cebianBtn"))
ids = re.findall(r"^--- !u!\d+ &(-?\d+)", chk, flags=re.M)
print("对象数:", len(ids), "重复ID:", [i for i in set(ids) if ids.count(i) > 1][:5])
refs = re.findall(r"\{fileID: (-?\d+)\}", chk)
missing = sorted({r for r in refs if r != "0" and r not in ids})
print("悬空引用数:", len(missing), missing[:10])
