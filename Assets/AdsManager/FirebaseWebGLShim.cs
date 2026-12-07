// ============================================================================
//  Firebase WebGL 空实现（仅 WebGL 平台编译）
//
//  为什么需要这个文件：
//  Firebase Unity SDK 7.2.0 不支持 WebGL。Assets/Firebase/Plugins/*.dll 的
//  PluginImporter 里 Web / WebStreamed 两项都是 enabled: 0，所以当激活平台是
//  WebGL（抖音小游戏走 TTSDK 的 WebGL 出包）时，这些 DLL 不会进入编译引用，
//  FirebaseManager.cs 第 2 行 using Firebase.Analytics 就会报
//  CS0246: The type or namespace name 'Firebase' could not be found。
//
//  这里在 UNITY_WEBGL 下提供同名同签名的空实现，让 FirebaseManager 一行不改
//  也能编译通过；所有埋点方法在 WebGL 上变成不联网的空调用（本来抖音小游戏
//  也用不上 Firebase，数据走字节自己的统计）。
//
//  其它平台（Android / iOS / Standalone / Editor 非 WebGL 目标）不会编译本文件，
//  用的仍然是真实 SDK。
// ============================================================================
#if UNITY_WEBGL

using System;
using System.Threading.Tasks;

namespace Firebase
{
    /// <summary>依赖检查结果，只需要 Available 一个值</summary>
    public enum DependencyStatus
    {
        Available = 0,
        AvailableButUpdateRequired = 1,
        Unavailable = 2,
        UnavailableDisabled = 3,
        UnavailableInvalid = 4,
        UnavilableMissing = 5,
        UnavailableDependencies = 6,
    }

    public enum LogLevel
    {
        Verbose = 0,
        Debug = 1,
        Info = 2,
        Warn = 3,
        Error = 4,
        Assert = 5,
    }

    /// <summary>FirebaseApp 空实现：直接返回 Available，不联网</summary>
    public static class FirebaseApp
    {
        public static LogLevel LogLevel { get; set; }

        public static Task<DependencyStatus> CheckAndFixDependenciesAsync()
        {
            return Task.FromResult(DependencyStatus.Available);
        }

        public static void SetLogLevel(LogLevel level) { }
    }

    namespace RemoteConfig
    {
        /// <summary>配置项，字段够 FirebaseManager 用即可</summary>
        public class ConfigSettings
        {
            public bool FetchTimeoutInMilliseconds { get; set; }
            public long MinimumFetchIntervalInMilliseconds { get; set; }
        }

        public struct ConfigValue
        {
            public string StringValue { get; set; }
            public bool BooleanValue { get; set; }
            public long LongValue { get; set; }
            public double DoubleValue { get; set; }
            public string Source { get; set; }
        }

        /// <summary>远程配置空实现：不去拉数据，所有 key 返回默认值</summary>
        public class FirebaseRemoteConfig
        {
            public static FirebaseRemoteConfig DefaultInstance { get; } = new FirebaseRemoteConfig();

            private readonly ConfigSettings _settings = new ConfigSettings();

            public ConfigSettings ConfigSettings { get { return _settings; } }

            public Task SetConfigSettingsAsync(ConfigSettings settings) { return Task.CompletedTask; }

            public Task<bool> FetchAsync(TimeSpan cacheExpiration) { return Task.FromResult(true); }

            public Task<bool> FetchAsync() { return Task.FromResult(true); }

            public Task ActivateAsync() { return Task.CompletedTask; }

            public ConfigValue GetValue(string key) { return new ConfigValue(); }

            public void SetDefaults(System.Collections.Generic.IDictionary<string, object> defaults) { }
        }
    }
}

namespace Firebase.Analytics
{
    /// <summary>事件参数，值统一按 object 收（真实 SDK 是 string/long/double 重载）</summary>
    public class Parameter
    {
        public string Name { get; private set; }
        public object Value { get; private set; }

        public Parameter(string name, object value)
        {
            Name = name;
            Value = value;
        }
    }

    /// <summary>埋点空实现：WebGL 上不上报任何数据</summary>
    public static class FirebaseAnalytics
    {
        public static void LogEvent(string name) { }

        public static void LogEvent(string name, params Parameter[] parameters) { }

        public static void LogEvent(string name, string parameterName, string parameterValue) { }

        public static void SetUserProperty(string name, string value) { }

        public static void SetUserId(string userId) { }

        public static void SetAnalyticsCollectionEnabled(bool enabled) { }
    }
}

#endif
