using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// 广告门面（Facade）。
///
/// 历史原因：游戏内 60 余处调用点都是 MaxManager.ins.XXX，为避免大范围改动，
/// 这里保留原有公开 API 与字段语义，但内部实现已全部替换为抖音小游戏广告
/// （AdManager → TikTokPlatform → TTSDK）。
///
/// 与旧 MAX 实现的差异：
/// - 激励视频：抖音没有「预加载就绪」概念，点击时才创建/播放，isRewardedVideoAvailable() 恒为 true。
/// - 插屏：抖音插屏自带频控（模块启动 15s、间隔 30s、未加载完成会直接跳过），
///   因此 ShowInterstitial 在「没播成」时会立即回调 OnFinish，避免流程卡死。
/// - Banner / MRec：抖音小游戏不提供横幅广告，保留空实现，isBannerShowing 恒为 false。
/// - 广告收益（RevenuePaid）：抖音无此回调，相关上报已移除。
/// </summary>
public class MaxManager : MonoBehaviour
{
    public static MaxManager ins;

    [Header("抖音小游戏配置（替换 MAX 后在此填写）")]
    [Tooltip("抖音小游戏 AppID，用于埋点/转化回传；留空则广告可播但无回传")]
    public string ttAppId = "";
    [Tooltip("激励视频广告位 ID（可填多个，运行时随机取一个）")]
    public List<string> ttVideoAdIds = new List<string>();
    [Tooltip("插屏广告位 ID（可填多个，运行时随机取一个）")]
    public List<string> ttInterAdIds = new List<string>();

    [Header("Capping Time")]
    public double timeWatchAds = 30;
    public double timeWatchAdsInter = 30;

    [Header("Action Event")]
    Action OnRewardAds_Finish, OnRewardAds_Fail;
    Action OnInter_Finish;

    [Header("Status")]
    [HideInInspector] public bool isBannerShowing;
    [HideInInspector] public bool isMRecShowing;
    [HideInInspector] public bool isVideoLoaded;

    public bool recieveReward = false;
    public bool showingAds = false;
    public bool isStartWaitting_Inter = false;
    public bool isStartWaitting_Reward = false;
    public bool isInterLastSuccess = false;
    public bool isIOS = false;

    private string _rewardPlacement;
    private string _reward;

    #region SETUP
    private void Awake()
    {
        if (ins != null)
        {
            Destroy(this.gameObject);
            return;
        }
        ins = this;
        DontDestroyOnLoad(this.gameObject);

        EnsureAdManager();

#if UNITY_IOS || UNITY_IPHONE
        isIOS = true;
#endif
    }

    /// <summary>
    /// 抖音广告的真正入口是 AdManager（AdManager → TikTokPlatform → TTSDK）。
    /// 原工程只在场景里挂了 MaxManager，AdManager 从未挂载过，
    /// 所以这里在运行时补建一个，避免「代码改好了但广告永不初始化」。
    /// 若以后有人在场景里手动挂了 AdManager，则以场景里的为准，不会重复创建。
    /// </summary>
    private void EnsureAdManager()
    {
        if (AdManager.Instance != null)
        {
            return;
        }

        var go = new GameObject("AdManager(抖音)");
        var mgr = go.AddComponent<AdManager>();

        // AddComponent 会同步执行 AdManager.Awake，Start 在下一帧执行，
        // 所以这里赋值能赶上它的 Start。
        mgr.adPlatformType = AdPlatformType.TickTok;
        mgr.AppId = this.ttAppId;
        if (this.ttVideoAdIds != null && this.ttVideoAdIds.Count > 0)
        {
            mgr.videoAdIdList = new List<string>(this.ttVideoAdIds);
        }
        if (this.ttInterAdIds != null && this.ttInterAdIds.Count > 0)
        {
            mgr.interAdIdList = new List<string>(this.ttInterAdIds);
        }

        Debug.Log("[广告] 已自动创建 AdManager（抖音广告入口）");
    }

    /// <summary>
    /// 抖音广告实例由 AdManager 在 Start 中创建（并完成 TT.InitSDK），这里只做就绪检查。
    /// </summary>
    public void Init()
    {
        EnsureAdManager();

        if (AdManager.Instance == null)
        {
            Debug.LogWarning("[广告] 场景中未找到 AdManager，抖音广告不可用");
            return;
        }

        if (string.IsNullOrEmpty(this.ttAppId))
        {
            Debug.LogWarning("[广告] 未填写抖音 AppID（MaxManager.ttAppId），广告可播但埋点/转化回传不可用");
        }
        if ((this.ttVideoAdIds == null || this.ttVideoAdIds.Count == 0)
            || (this.ttInterAdIds == null || this.ttInterAdIds.Count == 0))
        {
            Debug.LogWarning("[广告] 抖音广告位 ID 未配置（MaxManager.ttVideoAdIds / ttInterAdIds），激励视频与插屏不会真正播放");
        }
    }

    private void FixedUpdate()
    {
        timeWatchAds += Time.deltaTime;
        timeWatchAdsInter += Time.deltaTime;
    }
    #endregion

    #region Interstitial Ad Methods

    public void LoadInterstitial()
    {
        // 抖音插屏在 CreateInterstitialAd 时已自动 Load，并由 OnClose/OnError 后自动重建，无需手动预加载。
    }

    public bool IsLoadInterstitial()
    {
        // 抖音无法同步查询「已就绪」，返回 true 表示可以尝试展示（展示失败会自动跳过并回调）。
        return true;
    }

    public void ShowInterstitial(string placement = "", Action OnFinish = null, bool isSkip = false)
    {
        try
        {
            isStartWaitting_Inter = true;
            isInterLastSuccess = false;

            bool isFail_CappingTimeInter = timeWatchAds < PluginManager.ins.Capping_Inter || timeWatchAdsInter < PluginManager.ins.Capping_Inter;

            if (Application.isEditor
                || DataManager.ins.gameSave.isNoAds
                || GameManager.ins.isRemoveAllAds
                || isFail_CappingTimeInter
                || isSkip)
            {
                isStartWaitting_Inter = false;
                isInterLastSuccess = true;
                OnFinish?.Invoke();
                return;
            }

            var mgr = AdManager.Instance;
            if (mgr == null)
            {
                Debug.LogError("[广告] AdManager 未就绪，跳过插屏");
                isStartWaitting_Inter = false;
                isInterLastSuccess = false;
                OnFinish?.Invoke();
                return;
            }

            OnInter_Finish = OnFinish;
            FirebaseManager.ins.ads_inter_click();
            AppsflyerEventRegister.af_inters_ad_eligible();

            DataManager.ins.gameSave.amountWin_AfterShowInter = 0;
            DataManager.ins.gameSave.amountLose_AfterShowInter = 0;

            bool shown = mgr.ShowInterstitialAd(() =>
            {
                // 插屏关闭：恢复状态并继续游戏流程
                isStartWaitting_Inter = false;
                isInterLastSuccess = true;
                showingAds = false;
                timeWatchAdsInter = 0;

                var cb = OnInter_Finish;
                OnInter_Finish = null;
                cb?.Invoke();
            });

            if (shown)
            {
                showingAds = true;
                FirebaseManager.ins.ads_inter_start_show();
                AppsflyerEventRegister.af_inters_displayed();
            }
            else
            {
                // 抖音频控/未加载完成：本次不播，必须立刻继续流程，否则 UI 会一直等插屏
                Debug.LogWarning("[广告] 插屏本次未展示（频控或未加载完成），跳过");
                isStartWaitting_Inter = false;
                isInterLastSuccess = false;

                var cb = OnInter_Finish;
                OnInter_Finish = null;
                cb?.Invoke();
            }
        }
        catch (Exception e)
        {
            Debug.LogError("[广告] 插屏出错：" + e);
            isStartWaitting_Inter = false;
            isInterLastSuccess = false;
            showingAds = false;

            var cb = OnInter_Finish;
            OnInter_Finish = null;
            cb?.Invoke();
        }
    }

    #endregion

    #region Rewarded Ad Methods

    public bool isRewardedVideoAvailable()
    {
        // 抖音激励视频在点击时才创建并播放，无法预先判断是否「已就绪」。
        // 这里恒返回 true，任何返回 false 的情况都要靠 OnFail 回调处理；
        // 注意 Form_Loading 里有 WaitUntil(isRewardedVideoAvailable)，返回 false 会导致加载界面卡死。
        return true;
    }

    public void LoadRewardedAd()
    {
        // 抖音激励视频由 TTSDK 内部管理并在关闭后自动重建，无需手动预加载。
    }

    public bool ShowRewardedAd(string placement = "", string reward = "", Action OnFinish = null, Action OnFail = null)
    {
        _rewardPlacement = placement;
        _reward = reward;

        try
        {
            isStartWaitting_Reward = true;
            OnRewardAds_Finish = OnFinish;
            OnRewardAds_Fail = OnFail;
            recieveReward = false;

            // 编辑器 / 已购免广告：直接发奖
            if (Application.isEditor || GameManager.ins.isRemoveAllAds)
            {
                isStartWaitting_Reward = false;
                FirebaseManager.ins.ads_reward_complete(_rewardPlacement, reward);
                OnRewardAds_Finish?.Invoke();
                OnRewardAds_Finish = null;
                return true;
            }

            var mgr = AdManager.Instance;
            if (mgr == null)
            {
                Debug.LogError("[广告] AdManager 未就绪，无法播放激励视频");
                isStartWaitting_Reward = false;
                showingAds = false;
                FirebaseManager.ins.ads_reward_fail(_rewardPlacement, reward, "AdManager 未就绪");
                OnRewardAds_Fail?.Invoke();
                OnRewardAds_Fail = null;
                ShowRewardAdNotAvailable();
                return false;
            }

            FirebaseManager.ins.ads_reward_click(_rewardPlacement, reward);
            AppsflyerEventRegister.af_rewarded_ad_eligible();

            showingAds = true;
            FirebaseManager.ins.ads_reward_start_show(_rewardPlacement, reward);

            mgr.ShowRewardedVideoAd(
                () =>
                {
                    // 看完：发奖
                    recieveReward = true;
                    isStartWaitting_Reward = false;
                    showingAds = false;
                    timeWatchAds = 0;

                    Debug.Log("[广告] 激励视频已看完，发放奖励");
                    FirebaseManager.ins.ads_reward_displayed(_rewardPlacement, _reward);
                    FirebaseManager.ins.ads_reward_complete(_rewardPlacement, _reward);
                    AppsflyerEventRegister.af_rewarded_displayed();
                    AppsflyerEventRegister.af_rewarded_ad_completed();

                    var cb = OnRewardAds_Finish;
                    OnRewardAds_Finish = null;
                    OnRewardAds_Fail = null;
                    cb?.Invoke();
                },
                (err) =>
                {
                    // 中途关闭 / 加载失败 / 无广告填充
                    isStartWaitting_Reward = false;
                    showingAds = false;
                    recieveReward = false;
                    timeWatchAds = 0;

                    Debug.LogWarning("[广告] 激励视频未完成：" + err);
                    FirebaseManager.ins.ads_reward_fail(_rewardPlacement, _reward, err);

                    var fail = OnRewardAds_Fail;
                    OnRewardAds_Finish = null;
                    OnRewardAds_Fail = null;
                    fail?.Invoke();

                    ShowRewardAdNotAvailable();
                });

            return true;
        }
        catch (Exception e)
        {
            Debug.LogError("[广告] 激励视频出错：" + e);
            isStartWaitting_Reward = false;
            showingAds = false;
            OnRewardAds_Fail?.Invoke();
            OnRewardAds_Fail = null;
            OnRewardAds_Finish = null;
            ShowRewardAdNotAvailable();
            return false;
        }
    }

    private void ShowRewardAdNotAvailable()
    {
        if (SceneManager.ins != null
            && SceneManager.ins.obj_RewardAdsNotAvailable != null
            && SceneManager.ins.obj_RewardAdsNotAvailable.activeSelf == false)
        {
            SceneManager.ins.obj_RewardAdsNotAvailable.SetActive(true);
        }
    }

    #endregion

    #region Banner Ad Methods（抖音小游戏无横幅广告，保留空实现以兼容原有调用）

    public void ReloadBanner()
    {
        // 抖音没有 Banner，保持 isBannerShowing = false 即可，
        // LocationIndicator 等 UI 偏移逻辑会根据该值自动归零。
        isBannerShowing = false;
    }

    public void ShowBanner()
    {
        isBannerShowing = false;
    }

    public void HideBanner()
    {
        isBannerShowing = false;
    }

    #endregion
}

[System.Serializable]
public class ImpressionData
{
    public string CountryCode;
    public string NetworkName;
    public string AdUnitIdentifier;
    public string Placement;
    public double Revenue;
    public string AdFormat;
}
