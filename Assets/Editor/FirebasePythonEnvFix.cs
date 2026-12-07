using System;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>
/// 修掉 Firebase 每次重载都刷屏的那条红字：
///
///   Unable to find command line tool ...\generate_xml_from_google_services_json.py
///   System.ComponentModel.Win32Exception (0x80004005): ... Native error= %1 不是有效的 Win32 应用程序。
///
/// 来龙去脉：
///   Firebase 用 generate_xml_from_google_services_json.exe 把 google-services.json 转成
///   google-services.xml。那个 exe 是 PyInstaller 打包的，工程路径里带中文
///   （Unity2020_无敌香肠人派对），一启动就崩，所以我们把它改名成 .exe.disabled。
///   exe 没了以后 Firebase 退而求其次去跑同名 .py，但它只会在 PATH 里找 "python"，
///   编辑器进程的 PATH 里没有，于是把 .py 当成可执行文件直接 CreateProcess，报"不是有效的
///   Win32 应用程序"。
///
/// 解决办法：编辑器加载时，把找到的 python.exe 所在目录塞进"本进程"的 PATH，
/// 并设置 PYTHON_INTERPRETER（Firebase 认这个环境变量）。改的是进程内存里的环境变量，
/// 不动注册表、不动系统 PATH，关掉 Unity 就还原。
/// </summary>
[InitializeOnLoad]
public static class FirebasePythonEnvFix
{
    static FirebasePythonEnvFix()
    {
        // 静态构造在程序集加载时执行，早于 Firebase 的 InitializeOnMainThread 检查
        try { Apply(); }
        catch (Exception e) { Debug.LogWarning("[Firebase] 注入 python 路径失败：" + e.Message); }
    }

    static void Apply()
    {
        string python = FindPython();
        if (python == null)
        {
            Debug.LogWarning("[Firebase] 没找到 python.exe，google-services.xml 将无法自动生成。" +
                             "请安装 Python 并勾选 Add to PATH。");
            return;
        }

        string dir  = Path.GetDirectoryName(python);
        string path = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;

        bool changed = path.IndexOf(dir, StringComparison.OrdinalIgnoreCase) < 0;
        if (changed)
            Environment.SetEnvironmentVariable("PATH", dir + ";" + path, EnvironmentVariableTarget.Process);

        // Firebase 优先读这个变量来定位解释器
        Environment.SetEnvironmentVariable("PYTHON_INTERPRETER", python, EnvironmentVariableTarget.Process);

        if (changed)
            Debug.Log("[Firebase] 已把 python 加入本进程 PATH：" + python + "（仅本次编辑器会话有效）");
    }

    static string FindPython()
    {
        // 1) 已知可用的解释器（WorkBuddy 自带的那份，路径稳定）
        string known = @"C:\Users\Administrator\.workbuddy\binaries\python\versions\3.13.12\python.exe";
        if (File.Exists(known)) return known;

        // 2) 常见安装位置：%LOCALAPPDATA%\Programs\Python\Python3xx\
        string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        string best = PickLatest(Path.Combine(local, "Programs", "Python"));
        if (best != null) return best;

        // 3) C:\Python3xx\
        best = PickLatest("C:\\");
        return best;
    }

    /// <summary>在 parent 下找名字以 Python3 开头、里面带 python.exe 的目录，取版本号最大的一个。</summary>
    static string PickLatest(string parent)
    {
        if (string.IsNullOrEmpty(parent) || !Directory.Exists(parent)) return null;

        string[] dirs;
        try { dirs = Directory.GetDirectories(parent, "Python3*"); }
        catch { return null; }

        Array.Sort(dirs, string.CompareOrdinal);
        for (int i = dirs.Length - 1; i >= 0; i--)
        {
            string exe = Path.Combine(dirs[i], "python.exe");
            if (File.Exists(exe)) return exe;
        }
        return null;
    }
}
