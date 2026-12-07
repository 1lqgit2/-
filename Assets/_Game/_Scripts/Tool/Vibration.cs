using UnityEngine;
using System.Collections;

public static class Vibration
{

#if UNITY_ANDROID && !UNITY_EDITOR
    public static AndroidJavaClass unityPlayer = new AndroidJavaClass("com.unity3d.player.UnityPlayer");
    public static AndroidJavaObject currentActivity = unityPlayer.GetStatic<AndroidJavaObject>("currentActivity");
    public static AndroidJavaObject vibrator = currentActivity.Call<AndroidJavaObject>("getSystemService", "vibrator");
#else
    public static AndroidJavaClass unityPlayer;
    public static AndroidJavaObject currentActivity;
    public static AndroidJavaObject vibrator;
#endif

    // 注意：UnityEngine.Handheld 在 WebGL 平台根本不存在（不在 WebGL 的参考程序集里），
    // 抖音小游戏走 WebGL 出包时会报 CS0103: The name 'Handheld' does not exist。
    // 所以非 Android 分支要整体排除掉 UNITY_WEBGL，WebGL 上震动直接空实现。
    public static void Vibrate()
    {
        if (isAndroid())
            vibrator.Call("vibrate");
#if !UNITY_WEBGL
        else
            Handheld.Vibrate();
#endif
    }


    public static void Vibrate(long milliseconds)
    {
        if (isAndroid())
            vibrator.Call("vibrate", milliseconds);
#if !UNITY_WEBGL
        else
            Handheld.Vibrate();
#endif
    }

    public static void Vibrate(long[] pattern, int repeat)
    {
        if (isAndroid())
            vibrator.Call("vibrate", pattern, repeat);
#if !UNITY_WEBGL
        else
            Handheld.Vibrate();
#endif
    }

    public static bool HasVibrator()
    {
        return isAndroid();
    }

    public static void Cancel()
    {
        if (isAndroid())
            vibrator.Call("cancel");
    }

    private static bool isAndroid()
    {
#if UNITY_ANDROID && !UNITY_EDITOR
	return true;
#else
        return false;
#endif
    }
}
