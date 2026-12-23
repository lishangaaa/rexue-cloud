package com.xq.rexue;

import android.content.Context;
import android.content.SharedPreferences;
import android.webkit.JavascriptInterface;

/** WebView JS 与 Java 之间的桥：配置存取 / 登录 / 协议调用 / 心跳。返回 String（"OK:.." / "ERR:.."）。 */
public class Bridge {

    private final ProtoClient pc = new ProtoClient();
    private final SharedPreferences sp;

    public Bridge(Context c) {
        this.sp = c.getSharedPreferences("rexue", Context.MODE_PRIVATE);
    }

    // ---------- 配置 ----------
    @JavascriptInterface
    public String getCfg(String k) { return sp.getString(k, ""); }

    @JavascriptInterface
    public void setCfg(String k, String v) { sp.edit().putString(k, v).apply(); }

    // ---------- 网络 ----------
    @JavascriptInterface
    public String httpGet(String url) {
        try { return "OK:" + pc.httpGet(url, 15000); }
        catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }

    // ---------- 协议 ----------
    @JavascriptInterface
    public String login(String account, String password, String devid, String qdevid,
                        String host, int httpPort, int gamePort, int serverId) {
        try {
            pc.account = account == null ? "" : account;
            pc.password = password == null ? "" : password;
            pc.devid = devid == null ? "" : devid;
            pc.qdevid = qdevid == null ? "" : qdevid;
            if (host != null && !host.isEmpty()) pc.host = host;
            if (httpPort > 0) pc.httpPort = httpPort;
            if (gamePort > 0) pc.gamePort = gamePort;
            if (serverId > 0) pc.serverId = serverId;
            String r = pc.login();
            return "OK:" + r + "|accid=" + pc.getAccid() + "|uid=" + pc.getUid()
                    + "|区服=" + pc.serverId + (pc.serverName.isEmpty() ? "" : "(" + pc.serverName + ")");
        } catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }

    @JavascriptInterface
    public String logout() {
        try { pc.close(); return "OK"; } catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }

    @JavascriptInterface
    public String status() {
        return pc.isConnected() ? "connected" : "disconnected";
    }

    @JavascriptInterface
    public String call(int proto, String argsHex, int timeoutMs) {
        try {
            byte[] args = ProtoClient.unhex(argsHex == null ? "" : argsHex);
            String body = pc.call(proto, args, timeoutMs <= 0 ? 8000 : timeoutMs);
            return "OK:" + body;
        } catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }

    @JavascriptInterface
    public String poll(int waitMs) {
        try { return "OK:" + pc.poll(waitMs); } catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }

    @JavascriptInterface
    public String heartbeat() {
        try { pc.heartbeat(); return "OK"; } catch (Throwable e) { return "ERR:" + e.getMessage(); }
    }
}
