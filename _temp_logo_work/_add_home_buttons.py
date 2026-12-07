# -*- coding: utf-8 -*-
"""在 Form_Home.prefab 里新增两个首页浮动按钮：激励视频 + 侧边栏"""
import io, os, shutil, re

PREFAB = "Assets/_Game/_Prefab/GUI/Form_Home.prefab"
BACKUP = "_Backup_20261201_首页按钮加前/Form_Home.prefab"

ROOT_RT = "8040555637424446825"

# 激励视频按钮
AD = {"go": "9155000000000000001", "rt": "9155000000000000002", "cr": "9155000000000000003",
      "img": "9155000000000000004", "btn": "9155000000000000005", "mb": "9155000000000000006"}
# 侧边栏按钮
SB = {"go": "9155000000000000011", "rt": "9155000000000000012", "cr": "9155000000000000013",
      "img": "9155000000000000014", "btn": "9155000000000000015"}

SPRITE_AD = "f145f02c34996f345b7ad819089ad914"   # 电视+星星
SPRITE_SB = "93c207ea0ffc8c2429265de8cbe49023"   # 三道杠
SCRIPT_GUID = "7b3f9c2a4d5e4f6a8b9c0d1e2f3a4b5c"


def go_block(ids, name, comps):
    comp_lines = "\n".join("  - component: {fileID: %s}" % c for c in comps)
    return """--- !u!1 &%s
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  serializedVersion: 6
  m_Component:
%s
  m_Layer: 5
  m_Name: %s
  m_TagString: Untagged
  m_Icon: {fileID: 0}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
""" % (ids["go"], comp_lines, name)


def rt_block(ids, root_order, anchor_min, anchor_max, pos, size, scale):
    return """--- !u!224 &%s
RectTransform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}
  m_LocalPosition: {x: 0, y: 0, z: 0}
  m_LocalScale: {x: %s, y: %s, z: %s}
  m_ConstrainProportionsScale: 1
  m_Children: []
  m_Father: {fileID: %s}
  m_RootOrder: %s
  m_LocalEulerAnglesHint: {x: 0, y: 0, z: 0}
  m_AnchorMin: %s
  m_AnchorMax: %s
  m_AnchoredPosition: %s
  m_SizeDelta: %s
  m_Pivot: {x: 0.5, y: 0.5}
""" % (ids["rt"], ids["go"], scale, scale, scale, ROOT_RT, root_order,
       anchor_min, anchor_max, pos, size)


def cr_block(ids):
    return """--- !u!222 &%s
CanvasRenderer:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_CullTransparentMesh: 1
""" % (ids["cr"], ids["go"])


def img_block(ids, sprite):
    return """--- !u!114 &%s
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: fe87c0e1cc204ed48ad3b37840f39efc, type: 3}
  m_Name: 
  m_EditorClassIdentifier: 
  m_Material: {fileID: 0}
  m_Color: {r: 1, g: 1, b: 1, a: 1}
  m_RaycastTarget: 1
  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}
  m_Maskable: 1
  m_OnCullStateChanged:
    m_PersistentCalls:
      m_Calls: []
  m_Sprite: {fileID: 21300000, guid: %s, type: 3}
  m_Type: 0
  m_PreserveAspect: 0
  m_FillCenter: 1
  m_FillMethod: 4
  m_FillAmount: 1
  m_FillClockwise: 1
  m_FillOrigin: 0
  m_UseSpriteMesh: 0
  m_PixelsPerUnitMultiplier: 1
""" % (ids["img"], ids["go"], sprite)


def btn_block(ids, target, method):
    return """--- !u!114 &%s
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
  m_GameObject: {fileID: %s}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {fileID: 11500000, guid: 4e29b1a8efbd4b44bb3f3716e73f07ff, type: 3}
  m_Name: 
  m_EditorClassIdentifier: 
  m_Navigation:
    m_Mode: 3
    m_WrapAround: 0
    m_SelectOnUp: {fileID: 0}
    m_SelectOnDown: {fileID: 0}
    m_SelectOnLeft: {fileID: 0}
    m_SelectOnRight: {fileID: 0}
  m_Transition: 1
  m_Colors:
    m_NormalColor: {r: 1, g: 1, b: 1, a: 1}
    m_HighlightedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}
    m_PressedColor: {r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 1}
    m_SelectedColor: {r: 0.9607843, g: 0.9607843, b: 0.9607843, a: 1}
    m_DisabledColor: {r: 0.78431374, g: 0.78431374, b: 0.78431374, a: 0.5019608}
    m_ColorMultiplier: 1
    m_FadeDuration: 0.1
  m_SpriteState:
    m_HighlightedSprite: {fileID: 0}
    m_PressedSprite: {fileID: 0}
    m_SelectedSprite: {fileID: 0}
    m_DisabledSprite: {fileID: 0}
  m_AnimationTriggers:
    m_NormalTrigger: Normal
    m_HighlightedTrigger: Highlighted
    m_PressedTrigger: Pressed
    m_SelectedTrigger: Selected
    m_DisabledTrigger: Disabled
  m_Interactable: 1
  m_TargetGraphic: {fileID: %s}
  m_OnClick:
    m_PersistentCalls:
      m_Calls:
      - m_Target: {fileID: %s}
        m_TargetAssemblyTypeName: 
        m_MethodName: %s
        m_Mode: 1
        m_Arguments:
          m_ObjectArgument: {fileID: 0}
          m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine
          m_IntArgument: 0
          m_FloatArgument: 0
          m_StringArgument: 
          m_BoolArgument: 0
        m_CallState: 2
""" % (ids["btn"], ids["go"], ids["img"], target, method)


def mb_block(ids):
    return """--- !u!114 &%s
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
""" % (ids["mb"], ids["go"], SCRIPT_GUID)


def main():
    if not os.path.exists(BACKUP):
        os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
        shutil.copy(PREFAB, BACKUP)
        print("已备份 ->", BACKUP)

    s = io.open(PREFAB, encoding="utf-8").read()

    for i in (AD, SB):
        assert ("&" + i["go"]) not in s, "fileID 冲突 " + i["go"]

    # 1) 根节点子列表追加
    old_children = """  m_Children:
  - {fileID: 8040555637270070886}
  - {fileID: 984591668816723741}
  - {fileID: 1176122705}
  - {fileID: 8907929840370213779}
  m_Father: {fileID: 0}"""
    new_children = """  m_Children:
  - {fileID: 8040555637270070886}
  - {fileID: 984591668816723741}
  - {fileID: 1176122705}
  - {fileID: 8907929840370213779}
  - {fileID: %s}
  - {fileID: %s}
  m_Father: {fileID: 0}""" % (AD["rt"], SB["rt"])
    assert old_children in s, "根节点 m_Children 结构与预期不符"
    s = s.replace(old_children, new_children, 1)

    # 2) 追加两个按钮节点
    blocks = []
    blocks.append(go_block(AD, "Btn_RewardAd", [AD["rt"], AD["cr"], AD["img"], AD["btn"], AD["mb"]]))
    blocks.append(rt_block(AD, 4, "{x: 0, y: 0}", "{x: 0, y: 0}", "{x: 85, y: 452}", "{x: 170, y: 170}", "1.8"))
    blocks.append(cr_block(AD))
    blocks.append(img_block(AD, SPRITE_AD))
    blocks.append(btn_block(AD, AD["mb"], "OnClickRewardAd"))
    blocks.append(mb_block(AD))

    blocks.append(go_block(SB, "Btn_SideBar", [SB["rt"], SB["cr"], SB["img"], SB["btn"]]))
    blocks.append(rt_block(SB, 5, "{x: 0, y: 1}", "{x: 0, y: 1}", "{x: 85, y: -474}", "{x: 170, y: 170}", "1.8"))
    blocks.append(cr_block(SB))
    blocks.append(img_block(SB, SPRITE_SB))
    blocks.append(btn_block(SB, AD["mb"], "OnClickSideBar"))

    if not s.endswith("\n"):
        s += "\n"
    s += "\n" + "\n".join(blocks)
    io.open(PREFAB, "w", encoding="utf-8", newline="\n").write(s)
    print("已写入两个按钮节点，文件行数 =", s.count("\n"))


main()
