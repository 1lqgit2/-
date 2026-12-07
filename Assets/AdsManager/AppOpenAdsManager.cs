using UnityEngine;

/// <summary>
/// 开屏广告（App Open Ad）。
///
/// 抖音小游戏 TTSDK 不提供 AppOpen 广告位，因此本类已改为空壳实现：
/// 保留原有公开 API，保证 PluginManager / SceneManager 等调用点无需改动，
/// 但不会再初始化任何广告 SDK，也不会展示广告。
///
/// 如需启用开屏效果，可考虑用插屏顶替（当前按「不做」处理，避免与游戏内插屏抢频次）。
/// </summary>
public class AppOpenAdsManager : MonoBehaviour
{
    public static AppOpenAdsManager ins;

    /// <summary>
    /// 开屏广告开关。抖音环境不提供 AppOpen，保持 false；
    /// PluginManager 会据此跳过等待 AOA 的流程（否则每次启动都会白等 3 秒超时）。
    /// </summary>
    public static bool Enabled = false;

    public string AD_UNIT_ID = "";
    public string AD_UNIT_ID_IOS = "";

    public bool isStartWaittingAd = false;

    public bool IsAdAvailable
    {
        get { return false; }
    }

    private void Awake()
    {
        if (ins != null)
        {
            Destroy(gameObject);
            return;
        }

        ins = this;
        DontDestroyOnLoad(this.gameObject);
    }

    public void Init()
    {
        // 抖音无 AppOpen 广告：不做任何初始化。
        Debug.Log("[广告] 开屏广告在抖音平台不可用，已跳过初始化");
    }

    public void ShowAOA()
    {
        // 空实现。
    }

    public void DropShowAOA()
    {
        // 空实现。
    }
}
