using System.Collections.Generic;
using System.IO;
using System.Text;
using TMPro;
using UnityEditor;
using UnityEngine;

/// <summary>
/// 一键重建中文字体 SDF 图集。
///
/// 背景：DroidSansFallback SDF 是 Dynamic 字体，中文化后运行时不停往图集里补字。
/// TMP 在编辑器里补字时会新建/扩容图集纹理，但不会把它登记为字体资产的子资源，
/// 保存后该槽位就变成 {fileID: 0}，于是每次刷新文本都抛
/// MissingReferenceException: The variable m_AtlasTextures of TMP_FontAsset doesn't exist anymore。
///
/// 本工具做三件事：
///  1) 清空损坏的字形/图集数据，按工程实际用到的字符重新烘焙一张 4096 图集；
///  2) 把图集纹理显式 AddObjectToAsset，保证存盘后不会再出现空槽位；
///  3) 把字体切成 Static，运行时不再改图集，从根源上断掉这个异常。
///  4) 重建后逐字复核，把没进图集的字符全部打出来（否则这些字在界面上就是方框）。
///
/// 菜单：工具 / 字体 / 重建中文字体图集
/// </summary>
public static class TMPFontRebuildTool
{
    const string FontAssetPath = "Assets/AdSDK/Font/DroidSansFallback SDF.asset";
    const string CharsetPath   = "DroidSansFallback_Charset.txt";   // 工程根目录，可选
    const string PrefKey       = "TMP_CN_ATLAS_REBUILT_v2";

    // 2048 图集在采样点 90 / padding 4 下只能塞约 550 个字，工程实际需要 700+ 个，
    // 超出的字会掉进 .notdef（显示成方框或者笔画半透明），所以扩到 4096。
    const int AtlasSize    = 4096;
    const int SamplingSize = 90;    // 与 m_FaceInfo.m_PointSize 保持一致，勿随意改动
    const int Padding      = 4;     // 与材质 _GradientScale = padding*2+2 = 10 对应，勿随意改动

    // ---------------------------------------------------------------- 菜单

    [MenuItem("工具/字体/重建中文字体图集（修复 m_AtlasTextures 异常）", false, 10)]
    public static void RebuildFromMenu()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode)
        {
            EditorUtility.DisplayDialog("请先退出运行", "重建字体资产需要在不运行的状态下进行。请停止播放后再试。", "好");
            return;
        }

        bool ok = Rebuild(true);
        EditorUtility.DisplayDialog("字体图集重建", ok
            ? "已完成，详情见 Console。\n\n请重新进入播放模式验证控制台不再刷 MissingReferenceException。"
            : "重建失败，详情见 Console。", "好");
    }

    [MenuItem("工具/字体/检查中文字体图集状态", false, 11)]
    public static void Diagnose()
    {
        var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontAssetPath);
        if (fa == null) { Debug.LogError("[字体] 找不到 " + FontAssetPath); return; }

        var sb = new StringBuilder();
        sb.AppendLine("[字体] 资产：" + FontAssetPath);
        sb.AppendLine("  模式：" + fa.atlasPopulationMode);
        sb.AppendLine("  图集尺寸：" + fa.atlasWidth + "x" + fa.atlasHeight);
        sb.AppendLine("  图集张数：" + (fa.atlasTextures == null ? 0 : fa.atlasTextures.Length));
        if (fa.atlasTextures != null)
        {
            for (int i = 0; i < fa.atlasTextures.Length; i++)
            {
                var t = fa.atlasTextures[i];
                sb.AppendLine("    [" + i + "] " + (t == null ? "空引用（异常根源）"
                    : t.name + " " + t.width + "x" + t.height + " path=" + AssetDatabase.GetAssetPath(t)));
            }
        }
        sb.AppendLine("  字形数：" + (fa.glyphTable == null ? 0 : fa.glyphTable.Count)
                      + "  字符数：" + (fa.characterTable == null ? 0 : fa.characterTable.Count));
        Debug.Log(sb.ToString());
    }

    // ------------------------------------------------------------ 编辑器自检

    /// <summary>编辑器加载/重编译后自动检测一次，坏了就静默修复，不需要手动点菜单。</summary>
    [InitializeOnLoadMethod]
    static void AutoRepairOnLoad()
    {
        if (EditorPrefs.GetBool(PrefKey, false)) return;
        EditorApplication.delayCall += () =>
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!NeedsRepair()) return;

            Debug.LogWarning("[字体] 检测到中文字体图集损坏（存在空图集槽位），开始自动修复…");
            bool ok = false;
            try { ok = Rebuild(false); }
            catch (System.Exception e) { Debug.LogError("[字体] 自动重建抛异常：" + e); }
            // 无论成功与否都记一笔，避免每次重载都跑一遍重建卡住编辑器；失败时提示手动重来
            EditorPrefs.SetBool(PrefKey, true);
            if (!ok)
                Debug.LogWarning("[字体] 自动重建没有完全成功，请执行菜单 工具/字体/重建中文字体图集 查看缺失字符明细。");
        };
    }

    static bool NeedsRepair()
    {
        var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontAssetPath);
        if (fa == null) return false;
        if (fa.atlasTextures == null || fa.atlasTextures.Length == 0) return true;
        foreach (var t in fa.atlasTextures)
            if (t == null) return true;                       // 有空的图集槽位
        if (fa.atlasPopulationMode != AtlasPopulationMode.Static) return true;
        return fa.characterTable == null || fa.characterTable.Count < 600;   // 被清过
    }

    // ---------------------------------------------------------------- 主流程

    public static bool Rebuild(bool verbose)
    {
        var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(FontAssetPath);
        if (fa == null) { Debug.LogError("[字体] 找不到字体资产：" + FontAssetPath); return false; }

        string charset = CollectCharset();
        if (charset.Length < 50) { Debug.LogError("[字体] 字符集收集异常（仅 " + charset.Length + " 个字符），已中止"); return false; }
        if (verbose) Debug.Log("[字体] 已收集字符 " + charset.Length + " 个，开始重建图集…");

        // 1) 先把损坏的图集槽位清理掉，否则 TMP 内部会直接抛异常
        if (fa.atlasTextures != null)
        {
            var valid = new List<Texture2D>();
            foreach (var t in fa.atlasTextures)
                if (t != null) valid.Add(t);
            fa.atlasTextures = valid.ToArray();
        }

        // 2) 设定图集参数
        var so = new SerializedObject(fa);
        SetInt(so, "m_AtlasWidth", AtlasSize);
        SetInt(so, "m_AtlasHeight", AtlasSize);
        SetInt(so, "m_AtlasPadding", Padding);
        SetInt(so, "m_AtlasPopulationMode", (int)AtlasPopulationMode.Dynamic);
        SetBool(so, "m_IsMultiAtlasTexturesEnabled", false);
        SetBool(so, "m_ClearDynamicDataOnBuild", false);
        so.ApplyModifiedPropertiesWithoutUndo();

        // 3) 清空旧字形与图集像素，按新尺寸重建
        fa.ClearFontAssetData(true);

        // 3.1) ClearFontAssetData(true) 会把宽高清零，这里再落一次尺寸，
        //      保证紧接着 TryAddCharacters 建出来的是 AtlasSize 的图集（否则会 0x0 全部失败）
        so.Update();
        SetInt(so, "m_AtlasWidth", AtlasSize);
        SetInt(so, "m_AtlasHeight", AtlasSize);
        SetInt(so, "m_AtlasPadding", Padding);
        so.ApplyModifiedPropertiesWithoutUndo();

        // 4) 烘焙字符
        string missing;
        bool added = fa.TryAddCharacters(charset, out missing);

        // 4.1) 逐字复核：TryAddCharacters 在"图集塞满"时只返回 false 并丢字符，
        //      不查一遍根本发现不了——丢掉的字在界面上就是一个方框。
        var uncovered = new StringBuilder();
        int uncoveredCount = 0;
        foreach (char c in charset)
        {
            if (c == '\n' || c == '\r' || c == '\t') continue;
            if (!fa.HasCharacter(c))
            {
                uncoveredCount++;
                if (uncovered.Length < 400) uncovered.Append(c);
            }
        }

        // 5) 确保图集纹理是字体资产的子资源，否则存盘后会变成 {fileID: 0}
        if (fa.atlasTextures != null)
        {
            for (int i = 0; i < fa.atlasTextures.Length; i++)
            {
                var tex = fa.atlasTextures[i];
                if (tex == null) continue;
                if (string.IsNullOrEmpty(AssetDatabase.GetAssetPath(tex)))
                {
                    tex.name = fa.name + " Atlas " + i;
                    AssetDatabase.AddObjectToAsset(tex, fa);
                }
                EditorUtility.SetDirty(tex);
            }
        }

        // 6) 材质主贴图重新指向图集
        if (fa.material != null && fa.atlasTextures != null && fa.atlasTextures.Length > 0)
        {
            ShaderUtilities.GetShaderPropertyIDs();
            fa.material.SetTexture(ShaderUtilities.ID_MainTex, fa.atlasTextures[0]);
            EditorUtility.SetDirty(fa.material);
        }

        // 7) 转 Static：运行时不再改图集，彻底断掉异常来源
        so.Update();
        SetInt(so, "m_AtlasPopulationMode", (int)AtlasPopulationMode.Static);
        so.ApplyModifiedPropertiesWithoutUndo();

        EditorUtility.SetDirty(fa);
        AssetDatabase.SaveAssets();
        AssetDatabase.Refresh();

        // 8) 校验结果
        var sb = new StringBuilder();
        sb.AppendLine("[字体] 重建完成：需要 " + charset.Length + " 字，实际烘焙 " + fa.characterTable.Count
                      + " 字，字形 " + fa.glyphTable.Count + " 个");
        sb.AppendLine("  图集：" + fa.atlasTextures.Length + " 张 " + fa.atlasWidth + "x" + fa.atlasHeight
                      + "，模式 " + fa.atlasPopulationMode);
        bool bad = false;
        for (int i = 0; i < fa.atlasTextures.Length; i++)
        {
            var t = fa.atlasTextures[i];
            sb.AppendLine("    [" + i + "] " + (t == null ? "空引用 ✗" : t.name + " " + t.width + "x" + t.height));
            if (t == null) bad = true;
        }
        if (uncoveredCount > 0)
        {
            bad = true;
            sb.AppendLine("  ✗ 有 " + uncoveredCount + " 个字符没进图集（界面上会显示成方框）：" + uncovered);
            sb.AppendLine("     原因通常是图集容量不够，把 AtlasSize 再调大一档后重新执行。");
        }
        if (!string.IsNullOrEmpty(missing))
            sb.AppendLine("  · 字体文件本身缺少的字符（换字体才能解决）："
                          + (missing.Length > 200 ? missing.Substring(0, 200) + "…" : missing));
        sb.AppendLine(bad ? "  ⚠ 存在未覆盖的字符，请检查上面的列表" : "  ✓ 全部字符已烘焙，图集结构正常");

        if (verbose) Debug.Log(sb.ToString());
        else if (bad) Debug.LogWarning(sb.ToString());

        return !bad && added;
    }

    // -------------------------------------------------------------- 字符收集

    static string CollectCharset()
    {
        var set = new HashSet<char>();

        for (char c = (char)0x20; c < 0x7F; c++) set.Add(c);
        foreach (char c in "、。，！？；：（）【】《》〈〉“”‘’…—·～％＋－×÷＝／￥°±©®™←→↑↓★☆●○◆◇■□▲△▼▽　")
            set.Add(c);

        // 旧字符集文件（上次导出的全量结果，做兜底）
        string root = Directory.GetParent(Application.dataPath).FullName;
        string csPath = Path.Combine(root, CharsetPath);
        if (File.Exists(csPath))
        {
            foreach (char c in File.ReadAllText(csPath))
                if (!char.IsControl(c) && c != ' ') set.Add(c);
        }

        // 遍历工程内的预制体 / 场景 / 资源 / 脚本
        string[] keys = { "m_text:", "m_Text:", "nameDisplay:", "GameInfo:", "description:" };
        string[] files = Directory.GetFiles(Application.dataPath, "*.*", SearchOption.AllDirectories);

        foreach (string f in files)
        {
            string ext = Path.GetExtension(f).ToLowerInvariant();
            if (ext != ".prefab" && ext != ".unity" && ext != ".asset" && ext != ".cs") continue;

            string text;
            try { text = File.ReadAllText(f); } catch { continue; }

            if (ext == ".cs")
            {
                // 只取字符串字面量里的字符，避免把注释里的汉字也塞进图集
                for (int i = 0; i < text.Length; i++)
                {
                    if (text[i] != '"') continue;
                    i++;
                    while (i < text.Length && text[i] != '"' && text[i] != '\n')
                    {
                        if (text[i] == '\\') { i += 2; continue; }
                        if (text[i] > 0x2000) set.Add(text[i]);
                        i++;
                    }
                }
            }
            else
            {
                foreach (string raw in text.Split('\n'))
                {
                    string line = raw.Trim();
                    bool hit = false;
                    for (int k = 0; k < keys.Length; k++)
                        if (line.StartsWith(keys[k], System.StringComparison.Ordinal)) { hit = true; break; }
                    if (!hit) continue;
                    foreach (char c in line)
                        if (c > 0x2000) set.Add(c);
                }
            }
        }

        var sb = new StringBuilder();
        foreach (char c in set) sb.Append(c);
        return sb.ToString();
    }

    // ---------------------------------------------------------------- 工具方法

    static void SetInt(SerializedObject so, string name, int value)
    {
        var p = so.FindProperty(name);
        if (p != null) p.intValue = value;
        else Debug.LogWarning("[字体] 没有找到字段 " + name);
    }

    static void SetBool(SerializedObject so, string name, bool value)
    {
        var p = so.FindProperty(name);
        if (p != null) p.boolValue = value;
        else Debug.LogWarning("[字体] 没有找到字段 " + name);
    }
}
