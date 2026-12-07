# -*- coding: utf-8 -*-
"""把游戏脚本里残留的越南语/英文 Debug 日志替换为中文。"""
import io
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "Assets")

# (相对路径, 原文, 新文)
RULES = [
    ("AdSDK/Scripts/cebian.cs", "navigate to scene success", "\u8df3\u8f6c\u573a\u666f\u6210\u529f"),
    ("AdSDK/Scripts/cebian.cs", "navigate to scene complete", "\u8df3\u8f6c\u573a\u666f\u5b8c\u6210"),
    ("AdSDK/Scripts/TikTokPlatform.cs", "openidlog==succ== ", "openid \u4e0a\u62a5\u6210\u529f== "),
    ("AdSDK/Scripts/TikTokPlatform.cs", "openidlog==fail== ", "openid \u4e0a\u62a5\u5931\u8d25== "),
    ("AdSDK/Scripts/TikTokPlatform.cs", "SendOpenIdLog ERROR\uff1a", "\u4e0a\u62a5 openid \u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "Ko kh\u1edfi t\u1ea1o \u0111c Firebase", "Firebase \u521d\u59cb\u5316\u5931\u8d25"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i CheckFireBase:", "\u68c0\u67e5 Firebase \u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i StartGame_UserProperty:", "\u5f00\u5c40\u4e0a\u62a5\u7528\u6237\u5c5e\u6027\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i OnSetProperty: ", "\u8bbe\u7f6e\u5c5e\u6027\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i ADS_RevenuePain:", "\u5e7f\u544a\u6536\u5165\u4e0a\u62a5\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i ad_impression_abi:", "\u5e7f\u544a\u5c55\u793a\u4e0a\u62a5\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "fetchTask Firebase Fail", "Firebase \u4efb\u52a1\u62c9\u53d6\u5931\u8d25"),
    ("AdsManager/FirebaseManager.cs", "fetchTask Firebase Commplete", "Firebase \u4efb\u52a1\u62c9\u53d6\u5b8c\u6210"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i fetch:", "\u62c9\u53d6\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "L\u1ed7i RefrectProperties: ", "\u5237\u65b0\u5c5e\u6027\u51fa\u9519\uff1a"),
    ("AdsManager/FirebaseManager.cs", "RemoteConfig: ", "\u8fdc\u7a0b\u914d\u7f6e\uff1a"),
    ("AdsManager/MaxManager.cs", "[\u5e7f\u544a] L\u1ed7i Inter: ", "[\u5e7f\u544a] \u63d2\u5c4f\u51fa\u9519\uff1a"),
    ("AdsManager/MaxManager.cs", "[\u5e7f\u544a] L\u1ed7i VideoAds: ", "[\u5e7f\u544a] \u6fc0\u52b1\u89c6\u9891\u51fa\u9519\uff1a"),
    ("AdsManager/PluginManager.cs", "AOA_RemoteConfig TurnOn", "\u5f00\u5c4f\u5e7f\u544a-\u8fdc\u7a0b\u914d\u7f6e\u5f00\u542f"),
    ("AdsManager/PluginManager.cs", "AOA_Goi ham show AOA", "\u5f00\u5c4f\u5e7f\u544a-\u8c03\u7528\u5c55\u793a"),
    ("AdsManager/CDPR_CCPA/CDPR_CCPA.cs", "L\u1ed7i Init CDPR_CCPA:", "\u521d\u59cb\u5316 CDPR_CCPA \u51fa\u9519\uff1a"),
    ("AdsManager/CDPR_CCPA/CDPR_CCPA.cs", "Detech location lau qua", "\u68c0\u6d4b\u5730\u533a\u8d85\u65f6"),
    ("_Game/_Scripts/GhostChaser_Map.cs", "Ko t\u00ecm \u0111c block c\u00f3 th\u1ec3 s\u1eadp", "\u627e\u4e0d\u5230\u53ef\u5854\u9677\u7684\u65b9\u5757"),
    ("_Game/_Scripts/GhostChaser_Map.cs", "L\u1ed7i idBlockGrowCenter", "idBlockGrowCenter \u51fa\u9519"),
    ("_Game/_Scripts/Indicator.cs", "Changed Text ", "\u6587\u672c\u5df2\u66f4\u65b0 "),
    ("_Game/_Scripts/LocationIndicator.cs", "Attached to ", "\u5df2\u6302\u8f7d\u5230 "),
    ("_Game/_Scripts/PlatformPush_Map.cs", "Ko t\u00ecm \u0111c block c\u00f3 th\u1ec3 s\u1eadp", "\u627e\u4e0d\u5230\u53ef\u5854\u9677\u7684\u65b9\u5757"),
    ("_Game/_Scripts/PlatformPush_Map.cs", "L\u1ed7i idBlockGrowCenter", "idBlockGrowCenter \u51fa\u9519"),
    ("_Game/_Scripts/SkewerScurry_Block.cs", "(kiem soat)block khong co trong list clear", "(\u68c0\u67e5)\u65b9\u5757\u4e0d\u5728\u6e05\u9664\u5217\u8868\u4e2d"),
    ("_Game/_Scripts/SkewerScurry_Block.cs", "(kiem soat)block khong co trong list Danger", "(\u68c0\u67e5)\u65b9\u5757\u4e0d\u5728\u5371\u9669\u5217\u8868\u4e2d"),
    ("_Game/_Scripts/Character/AIBot.cs", "L\u1ed7i ReloadAnimation() Player:", "\u91cd\u8f7d\u52a8\u753b\u51fa\u9519 \u73a9\u5bb6\uff1a"),
    ("_Game/_Scripts/Character/Player.cs", "L\u1ed7i ReloadAnimation() Player:", "\u91cd\u8f7d\u52a8\u753b\u51fa\u9519 \u73a9\u5bb6\uff1a"),
    ("_Game/_Scripts/Manager/DataManager.cs", "L\u1ed7i LoadData:", "\u8bfb\u53d6\u5b58\u6863\u51fa\u9519\uff1a"),
    ("_Game/_Scripts/Manager/DataManager.cs", "gameSave b\u1ecb null, backup th\u00e0nh c\u00f4ng", "\u5b58\u6863\u4e3a\u7a7a\uff0c\u5907\u4efd\u6210\u529f"),
    ("_Game/_Scripts/Manager/DataManager.cs", "gameSave b\u1ecb null, backup ko th\u00e0nh c\u00f4ng. Reset data", "\u5b58\u6863\u4e3a\u7a7a\uff0c\u5907\u4efd\u5931\u8d25\uff0c\u91cd\u7f6e\u6570\u636e"),
    ("_Game/_Scripts/Manager/GameManager.cs", "L\u1ed7i ko thay \u0111\u1ed5i \u0111c DifficultyStart: Do Data ch\u01b0a \u0111c load l\u00ean",
     "\u65e0\u6cd5\u4fee\u6539\u521d\u59cb\u96be\u5ea6\uff1a\u6570\u636e\u5c1a\u672a\u52a0\u8f7d\u5b8c\u6210"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "ch\u1ea1y v\u00e0o \u0111\u00e2y", "\u8fdb\u5165\u8f6c\u76d8"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "You can't set all pieces chance to zero", "\u4e0d\u80fd\u628a\u6240\u6709\u5956\u9879\u7684\u6982\u7387\u90fd\u8bbe\u4e3a 0"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "Index Wheel:", "\u8f6c\u76d8\u7d22\u5f15\uff1a"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "g\u00f3c l\u1ec7ch: ", "\u89d2\u5ea6\u504f\u79fb\uff1a"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "normalized ", "\u5f52\u4e00\u5316\u503c\uff1a"),
    ("_Game/_Scripts/UI/PickerWheel.cs", "[ PickerWheelwheel ]  pieces length must be between ", "[\u8f6c\u76d8] \u5956\u9879\u6570\u91cf\u5fc5\u987b\u4ecb\u4e8e "),
    ("_Game/_Scripts/UI/Popup_Settings.cs", "Loi cheat Minigame:", "\u4f5c\u5f0a-\u5c0f\u6e38\u620f\u51fa\u9519\uff1a"),
    ("_Game/_Scripts/UI/Popup_Settings.cs", "Loi cheat Rank:", "\u4f5c\u5f0a-\u6392\u884c\u51fa\u9519\uff1a"),
    ("_Game/_Scripts/UI/Popup_Settings.cs", "Loi cheat Map:", "\u4f5c\u5f0a-\u5730\u56fe\u51fa\u9519\uff1a"),
    ("_Game/_Scripts/UI/Popup_Settings.cs", "Loi cheat Level:", "\u4f5c\u5f0a-\u5173\u5361\u51fa\u9519\uff1a"),
    ("_Game/_Scripts/UI/Popup_Settings.cs", "dasdasfqw", "\u8bbe\u7f6e\u9762\u677f\u8c03\u8bd5"),
    ("_Game/_Scripts/UI/Popup_Spin.cs", "Ph\u1ea7n th\u01b0\u1edfng Spin:", "\u8f6c\u76d8\u5956\u52b1\uff1a"),
    ("_Game/_Scripts/UI/Popup_Spin.cs", "L\u1ed7i ch\u01b0a setup Item spin", "\u8f6c\u76d8\u5956\u52b1\u9879\u672a\u914d\u7f6e"),
    ("_Game/_Scripts/UI/Popup_Spin.cs", "L\u1ed7i lo\u1ea1i item spin", "\u8f6c\u76d8\u5956\u52b1\u7c7b\u578b\u9519\u8bef"),
    ("_Game/_Scripts/UI/Popup_TurnOnInternet.cs", "Internet: ", "\u7f51\u7edc\u72b6\u6001\uff1a"),
    ("_Game/_Scripts/UI/Popup_SelectMiniGame.cs", "a = false", "\u9009\u62e9\u5c0f\u6e38\u620f a=false"),
    ("_Game/_Scripts/UI/Form_Loading.cs", "Success SelectCharacter_FirstOpen Skin 2", "\u9996\u6b21\u8fdb\u5165\u9009\u76ae\u80a4 2 \u6210\u529f"),
    ("_Game/_Scripts/UI/Form_Loading.cs", "Fail SelectCharacter_FirstOpen Skin 2", "\u9996\u6b21\u8fdb\u5165\u9009\u76ae\u80a4 2 \u5931\u8d25"),
    ("_Game/_Scripts/UI/Form_Loading.cs", "Success SelectCharacter_FirstOpen Skin 3", "\u9996\u6b21\u8fdb\u5165\u9009\u76ae\u80a4 3 \u6210\u529f"),
    ("_Game/_Scripts/UI/Form_Loading.cs", "Fail SelectCharacter_FirstOpen Skin 3", "\u9996\u6b21\u8fdb\u5165\u9009\u76ae\u80a4 3 \u5931\u8d25"),
    ("_Game/_Thinh_Asset/8_GhostChaser/Scripts/Boss/GhostChaser_BossManager.cs", "\"Ok\"", "\"\u5c31\u7eea\""),
    ("_Game/_Thinh_Asset/8_GhostChaser/Scripts/Boss/GhostChaser_BossStateIntro.cs", "Done Boss Intro", "Boss \u51fa\u573a\u5b8c\u6210"),
    ("_Game/_Thinh_Asset/Scripts/Popup_EndGame_SkinOffer.cs", "CheckDataSkinIsOwn bi loi~", "\u68c0\u67e5\u76ae\u80a4\u62e5\u6709\u72b6\u6001\u51fa\u9519"),
    ("_Game/_Thinh_Asset/Scripts/Popup_EndGame_SkinOffer.cs", "Ko th\u1ec3 t\u00ecm th\u1ea5y SkinOffer ph\u00f9 h\u1ee3p", "\u627e\u4e0d\u5230\u5339\u914d\u7684\u76ae\u80a4\u63a8\u8350"),
    ("_Game/_Thinh_Asset/Scripts/Sut_Dat_ObjectPooler.cs", "Debug.Log(\"error\")", "Debug.Log(\"\u5bf9\u8c61\u6c60\u51fa\u9519\")"),
]

ok = miss = 0
for rel, old, new in RULES:
    path = os.path.join(A, rel.replace("/", os.sep))
    if not os.path.exists(path):
        print("NOFILE", rel)
        miss += 1
        continue
    s = io.open(path, encoding="utf-8", errors="ignore").read()
    n = s.count(old)
    if n == 0:
        print("MISS  %s | %s" % (rel, old))
        miss += 1
        continue
    s = s.replace(old, new)
    io.open(path, "w", encoding="utf-8").write(s)
    ok += n
    print("OK x%d %s | %s -> %s" % (n, rel, old, new))

print("\nreplaced=%d miss=%d" % (ok, miss))
