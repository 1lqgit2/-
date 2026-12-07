using System;

public abstract class IAdPlatform
{
    /* 调起侧边栏 */
    public abstract void NavigateToScene(Action onSuccess, Action<string> onFail);

    /* 激励视频广告 */
    public abstract void ShowRewardedVideoAd(string adId, Action onSuccess, Action<string> onFail);

    /* 插屏广告
     * 返回值：是否真的发起了展示。
     * 抖音插屏有自身频控（广告模块启动 15s 内、两次展示间隔 30s 内、尚未加载完成都会直接跳过不播），
     * 调用方必须据此决定要不要继续后续流程，否则「看完插屏再继续」的逻辑会因为等不到关闭回调而卡死。
     * onClose：插屏关闭（看完或提前关掉）后回调。 */
    public abstract bool ShowInterstitialAd(string adId, Action onClose = null);

    /** 游戏分享 */
    public abstract void ShareGame(Action<bool> callBack);
}
