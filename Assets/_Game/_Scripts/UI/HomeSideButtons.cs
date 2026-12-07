using System;
using UnityEngine;
using UnityEngine.UI;
using TTSDK;
using TTSDK.UNBridgeLib.LitJson;

/// <summary>
/// 首页左侧两个浮动按钮：
///  · 电视/星星图标 → 激励视频确认框，看完发金币
///  · 三道杠图标   → 抖音侧边栏引导面板（Resources/cebianPanel）
///
/// 显示规则（重要）：
///  1. 这两个按钮是 Form_Home 预制体的子物体，只在首页场景 Form_Home 存在，
///     游戏内场景 / Loading 场景都不会实例化它，所以不会出现在别的界面。
///  2. 任何弹窗（Canvas_Popup，sortingOrder 10 &gt; Canvas_Form 4）打开时，
///     按钮自动淡出并停止接收点击，绝不压在其他界面之上。
/// </summary>
public class HomeSideButtons : MonoBehaviour
{
    [Tooltip("看完激励视频发放的金币数量")]
    public int rewardGold = 200;

    /// <summary>已实例化的侧边栏面板（跨按钮共享，避免重复创建）</summary>
    private static GameObject sidebarPanel;

    private CanvasGroup group;

    private void Awake()
    {
        // 运行时自建 CanvasGroup，用 alpha 让位而不是 SetActive(false)，
        // 这样脚本不会因为自己被隐藏而停止 Update。
        group = GetComponent<CanvasGroup>();
        if (group == null) group = gameObject.AddComponent<CanvasGroup>();
    }

    private void LateUpdate()
    {
        if (group == null) return;

        bool covered = IsCoveredByOtherUI();
        float target = covered ? 0f : 1f;

        if (!Mathf.Approximately(group.alpha, target)) group.alpha = target;
        group.blocksRaycasts = !covered;
        group.interactable = !covered;
    }

    /// <summary>上方是否已经压了别的界面（弹窗 / 侧边栏面板 / 输入封锁层）</summary>
    private static bool IsCoveredByOtherUI()
    {
        if (sidebarPanel != null && sidebarPanel.activeInHierarchy) return true;
        if (SceneManager.ins == null) return false;

        Canvas popup = SceneManager.ins.popupCanvas;
        if (popup == null) return false;

        Transform parent = popup.transform;
        for (int i = 0; i < parent.childCount; i++)
        {
            GameObject child = parent.GetChild(i).gameObject;
            if (child.activeInHierarchy) return true;
        }
        return false;
    }

    #region 激励视频
    /// <summary>电视图标：看激励视频领金币</summary>
    public void OnClickRewardAd()
    {
        AdConfirm.Show(() =>
        {
            if (DataManager.ins == null)
            {
                Debug.LogError("[广告] DataManager 未就绪，金币发放失败");
                return;
            }

            DataManager.ins.ChangeGold(rewardGold, "home_reward_ad");
            Debug.Log("[广告] 首页激励视频完成，发放金币 " + rewardGold);
        });
    }
    #endregion

    #region 抖音侧边栏
    /// <summary>三道杠图标：打开侧边栏引导面板</summary>
    public void OnClickSideBar()
    {
        if (sidebarPanel != null)
        {
            sidebarPanel.SetActive(true);
            sidebarPanel.transform.SetAsLastSibling();
            return;
        }

        GameObject prefab = Resources.Load<GameObject>("cebianPanel");
        if (prefab == null)
        {
            Debug.LogError("[侧边栏] 未找到 cebianPanel 预制体（应在 Assets/AdSDK/Resources 下）");
            return;
        }

        // 挂到弹窗画布上：Canvas_Popup 的 sortingOrder 比 Canvas_Form 高，
        // 面板必然覆盖首页所有元素（含这两个按钮），不会出现按钮压在面板上的情况。
        Transform parent = null;
        if (SceneManager.ins != null && SceneManager.ins.popupCanvas != null)
            parent = SceneManager.ins.popupCanvas.transform;
        else
        {
            Canvas own = GetComponentInParent<Canvas>();
            if (own != null) parent = own.transform;
        }

        sidebarPanel = Instantiate(prefab, parent, false);
        sidebarPanel.name = "cebianPanel";
        sidebarPanel.transform.localScale = Vector3.one;
        sidebarPanel.transform.SetAsLastSibling();
        sidebarPanel.SetActive(true);

        BindSidebarButtons(sidebarPanel);
    }

    /// <summary>
    /// cebianPanel 预制体本身的两个按钮没有绑定任何事件（工程遗留的半成品），
    /// 这里在实例化后补上：close 关闭面板，go 跳转抖音侧边栏。
    /// </summary>
    private void BindSidebarButtons(GameObject panel)
    {
        Button closeBtn = FindButton(panel.transform, "box/close");
        if (closeBtn != null)
        {
            closeBtn.onClick.RemoveAllListeners();
            closeBtn.onClick.AddListener(CloseSideBar);
        }
        else
        {
            Debug.LogWarning("[侧边栏] 未找到 close 按钮，面板将依赖返回键关闭");
        }

        Button goBtn = FindButton(panel.transform, "box/go");
        if (goBtn != null)
        {
            goBtn.onClick.RemoveAllListeners();
            goBtn.onClick.AddListener(NavigateToSideBar);
        }
        else
        {
            Debug.LogWarning("[侧边栏] 未找到 go 按钮");
        }
    }

    private static Button FindButton(Transform root, string path)
    {
        Transform t = root.Find(path);
        if (t == null) return null;
        Button b = t.GetComponent<Button>();
        return b != null ? b : t.gameObject.AddComponent<Button>();
    }

    /// <summary>关闭侧边栏面板</summary>
    public void CloseSideBar()
    {
        if (sidebarPanel != null) sidebarPanel.SetActive(false);
    }

    /// <summary>跳转抖音侧边栏</summary>
    public void NavigateToSideBar()
    {
        try
        {
            var data = new JsonData { ["scene"] = "sidebar" };
            TT.NavigateToScene(data,
                () => Debug.Log("[侧边栏] 跳转成功"),
                () => Debug.Log("[侧边栏] 跳转完成"),
                (errCode, errMsg) => Debug.LogWarning("[侧边栏] 跳转失败 errCode=" + errCode + " errMsg=" + errMsg));
        }
        catch (Exception e)
        {
            Debug.LogWarning("[侧边栏] 当前环境不支持跳转侧边栏：" + e.Message);
        }
    }
    #endregion
}
