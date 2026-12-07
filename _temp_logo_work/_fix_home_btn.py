import io, re, shutil, os

P = "Assets/_Game/_Prefab/GUI/Form_Home.prefab"
BAK = "_Backup_20261201_首页按钮修复前/Form_Home.prefab"
os.makedirs(os.path.dirname(BAK), exist_ok=True)
shutil.copy2(P, BAK)

t = io.open(P, encoding="utf-8", errors="ignore").read()
NL = "\r\n" if "\r\n" in t else "\n"
s = t.replace("\r\n", "\n")

GUID = "7b3f9c2a4d5e4f6a8b9c0d1e2f3a4b5c"
GO_SIDEBAR = "9155000000000000011"
BTN_REWARD = "9155000000000000005"
COMP_REWARD = "9155000000000000006"
BTN_SIDEBAR = "9155000000000000015"
COMP_SIDEBAR_NEW = "9155000000000000016"

# 1) 给 Btn_SideBar 的 GameObject 补 HomeSideButtons 组件
m = re.search(r"^--- !u!1 &%s\n" % GO_SIDEBAR, s, flags=re.M)
nxt = re.search(r"^--- !u!", s[m.end():], flags=re.M)
go_block_end = m.end() + nxt.start()
go_block = s[m.end():go_block_end]

new_go_block = go_block.replace(
    "  - component: {fileID: %s}\n" % BTN_SIDEBAR,
    "  - component: {fileID: %s}\n  - component: {fileID: %s}\n" % (BTN_SIDEBAR, COMP_SIDEBAR_NEW),
)
assert new_go_block != go_block, "组件列表替换失败"
s = s[:m.end()] + new_go_block + s[go_block_end:]

# 2) 追加组件文档（放在文件末尾）
comp_doc = """--- !u!114 &%s
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: %s, type: 3}
  m_Name: 
  m_EditorClassIdentifier: 
  rewardGold: 200
""" % (COMP_SIDEBAR_NEW, GO_SIDEBAR, GUID)

if s and not s.endswith("\n"):
    s += "\n"
s += comp_doc

# 3) 修正两个 Button 的 target 与 m_TargetAssemblyTypeName
def patch_button(btn_id, target_comp, method):
    global s
    m = re.search(r"^--- !u!114 &%s\n" % btn_id, s, flags=re.M)
    nxt = re.search(r"^--- !u!", s[m.end():], flags=re.M)
    end = m.end() + nxt.start()
    block = s[m.end():end]
    orig = block

    block = re.sub(
        r"(m_Calls:\n      - m_Target: \{fileID: )(-?\d+)(\}\n        m_TargetAssemblyTypeName: )[^\n]*",
        lambda mm: mm.group(1) + target_comp + mm.group(3) + "HomeSideButtons, Assembly-CSharp",
        block,
    )
    block = re.sub(r"(m_MethodName: )[^\n]*", lambda mm: mm.group(1) + method, block)
    assert block != orig, "Button %s 未修改" % btn_id
    s = s[:m.end()] + block + s[end:]

patch_button(BTN_REWARD, COMP_REWARD, "OnClickRewardAd")
patch_button(BTN_SIDEBAR, COMP_SIDEBAR_NEW, "OnClickSideBar")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)

# ===== 校验 =====
chk = io.open(P, encoding="utf-8").read().replace("\r\n", "\n")
ids = re.findall(r"^--- !u!\d+ &(-?\d+)", chk, flags=re.M)
print("对象数:", len(ids), " 重复ID:", [i for i in set(ids) if ids.count(i) > 1])
refs = re.findall(r"\{fileID: (-?\d+)\}", chk)
missing = sorted({r for r in refs if r != "0" and r not in ids})
print("悬空引用:", len(missing), missing[:8])

for name in ["Btn_RewardAd", "Btn_SideBar"]:
    i = chk.find("m_Name: %s\n" % name)
    gs = chk.rfind("--- !u!1 &", 0, i)
    gid = re.search(r"&(-?\d+)", chk[gs:gs+40]).group(1)
    comps = re.findall(r"component: \{fileID: (-?\d+)\}", chk[gs:gs+400])
    print("\n%s GO=%s 组件=%s" % (name, gid, comps))

for btn, tag in [(BTN_REWARD, "Reward"), (BTN_SIDEBAR, "Side")]:
    m = re.search(r"^--- !u!114 &%s\n" % btn, chk, flags=re.M)
    nxt = re.search(r"^--- !u!", chk[m.end():], flags=re.M)
    block = chk[m.end(): m.end()+nxt.start()]
    tgt = re.search(r"m_Target: \{fileID: (-?\d+)\}", block)
    asm = re.search(r"m_TargetAssemblyTypeName: ([^\n]*)", block)
    meth = re.search(r"m_MethodName: ([^\n]*)", block)
    print("%s: target=%s asm=%s method=%s" % (tag, tgt.group(1) if tgt else "?", asm.group(1) if asm else "?", meth.group(1) if meth else "?"))
