package com.xq.rexue;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URL;
import java.net.URLEncoder;
import java.util.zip.Inflater;

/**
 * 热血精灵王 协议客户端（Java 版，实现见根目录 core/ 的 Python 版）
 *   HTTP /loginquick -> /select -> TCP 9001: cs_version -> cs_account_heart -> cs_account_login
 *   发送: u16 len | u8 0 | u16 proto | args
 *   接收: u32 len | u8 1 | u32 ulen | zlib  -> u16 proto | body
 */
public class ProtoClient {

    public String host = "110.42.5.38";
    public int httpPort = 12380;
    public int gamePort = 9001;
    public int serverId = 1;
    public String serverName = "";

    public String account = "";
    public String password = "";
    public String devid = "";
    public String qdevid = "";
    public String mac = "02:00:00:00:00:00";

    private String accessCode = "";
    private String uid = "";
    private int accid = 0;
    private int validTime = 0;
    private String ticket = "";
    private int loginHistory = 10;
    private int age = 18;

    private Socket sock;
    private InputStream sin;
    private OutputStream sout;
    private byte[] pending = new byte[0];

    // ---------- 状态读取 ----------
    public int getAccid() { return accid; }
    public String getUid() { return uid; }
    public String getAccessCode() { return accessCode; }
    public boolean isConnected() { return sock != null && sock.isConnected() && !sock.isClosed(); }

    // ---------- HTTP 基础 ----------
    private static String readAll(InputStream in) throws IOException {
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] b = new byte[8192];
        int n;
        while ((n = in.read(b)) > 0) bos.write(b, 0, n);
        return new String(bos.toByteArray(), "UTF-8");
    }

    public String httpGet(String url, int timeoutMs) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(timeoutMs);
        c.setReadTimeout(timeoutMs);
        c.setRequestProperty("Accept", "*/*");
        c.setRequestProperty("Accept-Encoding", "identity");
        int code = c.getResponseCode();
        if (code != 200) throw new RuntimeException("HTTP " + code);
        String s = readAll(c.getInputStream());
        c.disconnect();
        return s;
    }

    public String httpPostForm(String url, String form, String verHeader) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(15000);
        c.setRequestMethod("POST");
        c.setDoOutput(true);
        c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8");
        if (verHeader != null) c.setRequestProperty("X-Rexue-Client-Version", verHeader);
        byte[] data = form.getBytes("UTF-8");
        c.setFixedLengthStreamingMode(data.length);
        OutputStream o = c.getOutputStream();
        o.write(data);
        o.close();
        int code = c.getResponseCode();
        String s = readAll(code >= 400 ? c.getErrorStream() : c.getInputStream());
        c.disconnect();
        if (code != 200) throw new RuntimeException("HTTP " + code + " " + s);
        return s;
    }

    // ---------- 登录 ----------
    private String shellAuth() throws Exception {
        String url = "http://" + host + ":" + httpPort + "/shell/auth/login";
        String form = "account=" + URLEncoder.encode(account, "UTF-8")
                + "&password=" + URLEncoder.encode(password, "UTF-8")
                + "&device_id=" + URLEncoder.encode(devid, "UTF-8")
                + "&qdevid=";
        JSONObject o = new JSONObject(httpPostForm(url, form, "9.9.90"));
        if (o.optInt("result", -1) != 0)
            throw new RuntimeException("shell auth 失败: " + o.optString("message"));
        String ac = o.optString("access_code", "");
        if (ac.isEmpty()) throw new RuntimeException("access_code 为空");
        accessCode = ac;
        if (!o.optString("uid", "").isEmpty()) uid = o.optString("uid");
        return ac;
    }

    public String login() throws Exception {
        if (!account.isEmpty() && !password.isEmpty()) shellAuth();
        if (accessCode.isEmpty()) {
            accessCode = "";
            throw new RuntimeException("没有 access_code，请填写账号密码");
        }
        // 1) loginquick
        String q = "uid=" + URLEncoder.encode(uid, "UTF-8")
                + "&access_code=" + URLEncoder.encode(accessCode, "UTF-8")
                + "&accounttype=0&client_version=9.9.90"
                + "&devid=" + URLEncoder.encode(devid, "UTF-8")
                + "&version=9.9.8"
                + "&qdevid=" + URLEncoder.encode(qdevid, "UTF-8");
        JSONObject o = new JSONObject(httpGet("http://" + host + ":" + httpPort + "/loginquick?" + q, 15000));
        if (o.optInt("result", -1) != 0) throw new RuntimeException("loginquick 失败");
        accid = o.optInt("accid", 0);
        ticket = o.optString("login_ticket", "");
        validTime = Integer.parseInt(o.optString("valid_time", "0"));
        age = o.optInt("age", 18);
        loginHistory = Integer.parseInt(o.optString("login_history", "10"));
        serverName = "";
        for (String ln : o.optString("server_list", "").split("\n")) {
            String[] p = ln.split(",");
            if (p.length >= 5) {
                try {
                    if (Integer.parseInt(p[2].trim()) == serverId) { serverName = p[1].trim(); break; }
                } catch (Exception ignore) {}
            }
        }
        // 2) select
        httpGet("http://" + host + ":" + httpPort + "/select?accid=" + accid + "&serverID=" + serverId, 15000);
        // 3) socket
        close();
        sock = new Socket();
        sock.connect(new InetSocketAddress(host, gamePort), 10000);
        sock.setSoTimeout(10000);
        sin = sock.getInputStream();
        sout = sock.getOutputStream();
        pending = new byte[0];
        sendPacket(12301, concat(u16(5), "9.9.8".getBytes("UTF-8")));
        waitFor(12302, 8000);
        sendPacket(10013, new byte[0]);
        sendPacket(10001, loginArgs());
        Frame f = waitFor(10002, 8000);
        int code = u16(f.body);
        if (code != 1) throw new RuntimeException("登录失败 code=" + code);
        return "OK";
    }

    private byte[] loginArgs() throws Exception {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        b.write(u32(accid));
        b.write(u32(validTime));
        b.write(str(uid));
        b.write(str(ticket));
        b.write(str(mac == null || mac.isEmpty() ? "02:00:00:00:00:00" : mac));
        b.write(u16(loginHistory));
        b.write(str(devid));
        b.write(u16(0));
        b.write(str(qdevid));
        b.write(u32(age));
        return b.toByteArray();
    }

    // ---------- 收发 ----------
    private void sendPacket(int proto, byte[] args) throws Exception {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        b.write(0);
        b.write(proto >> 8 & 0xff);
        b.write(proto & 0xff);
        b.write(args);
        byte[] body = b.toByteArray();
        int total = body.length + 2;
        ByteArrayOutputStream f = new ByteArrayOutputStream();
        f.write(total >> 8 & 0xff);
        f.write(total & 0xff);
        f.write(body);
        sout.write(f.toByteArray());
        sout.flush();
    }

    private void readFully(byte[] buf) throws IOException {
        int need = buf.length, off = 0;
        if (pending.length > 0) {
            int take = Math.min(pending.length, need);
            System.arraycopy(pending, 0, buf, 0, take);
            off = take; need -= take;
            byte[] np = new byte[pending.length - take];
            System.arraycopy(pending, take, np, 0, np.length);
            pending = np;
        }
        while (need > 0) {
            int n = sin.read(buf, off, need);
            if (n < 0) throw new IOException("连接已断开");
            off += n; need -= n;
        }
    }

    static class Frame { int proto; byte[] body; }

    private Frame readFrame() throws Exception {
        byte[] h = new byte[4];
        readFully(h);
        int total = ((h[0] & 0xff) << 24) | ((h[1] & 0xff) << 16) | ((h[2] & 0xff) << 8) | (h[3] & 0xff);
        if (total < 6 || total > 4 * 1024 * 1024) throw new IOException("异常帧长度 " + total);
        byte[] payload = new byte[total - 4];
        readFully(payload);
        if (payload[0] != 1) throw new IOException("压缩标志 " + payload[0]);
        int ulen = ((payload[1] & 0xff) << 24) | ((payload[2] & 0xff) << 16) | ((payload[3] & 0xff) << 8) | (payload[4] & 0xff);
        Inflater inf = new Inflater();
        inf.setInput(payload, 5, payload.length - 5);
        byte[] d = new byte[ulen];
        int n = 0;
        while (n < ulen && !inf.finished()) {
            int r = inf.inflate(d, n, ulen - n);
            if (r == 0) { if (inf.needsInput() || inf.needsDictionary()) break; }
            n += r;
        }
        inf.end();
        if (n < 2) throw new IOException("空响应");
        byte[] body = new byte[n - 2];
        System.arraycopy(d, 2, body, 0, n - 2);
        Frame f = new Frame();
        f.proto = ((d[0] & 0xff) << 8) | (d[1] & 0xff);
        f.body = body;
        return f;
    }

    private final java.util.ArrayList<Frame> inbox = new java.util.ArrayList<Frame>();

    private Frame waitFor(int proto, int timeoutMs) throws Exception {
        long deadline = System.currentTimeMillis() + timeoutMs;
        while (true) {
            long rem = deadline - System.currentTimeMillis();
            if (rem <= 0) throw new RuntimeException("超时 " + proto);
            sock.setSoTimeout((int) Math.max(1, rem));
            Frame f = readFrame();
            if (f.proto == proto) return f;
            inbox.add(f);   // 不是我要的响应 —— 可能是推送，留给 poll()
        }
    }

    /** 取一条服务端推送帧：返回 "proto:hex"，等不到返回 ""。 */
    public String poll(int waitMs) throws Exception {
        if (sock == null) throw new RuntimeException("未连接");
        long deadline = System.currentTimeMillis() + Math.max(0, waitMs);
        while (true) {
            if (!inbox.isEmpty()) {
                Frame f = inbox.remove(0);
                return f.proto + ":" + hex(f.body);
            }
            if (sin != null && sin.available() > 0) {
                Frame f = readFrame();
                return f.proto + ":" + hex(f.body);
            }
            if (System.currentTimeMillis() >= deadline) return "";
            Thread.sleep(15);
        }
    }

    // ---------- 对外 ----------
    public String call(int proto, byte[] args, int timeoutMs) throws Exception {
        if (sock == null) throw new RuntimeException("未连接");
        sendPacket(proto, args == null ? new byte[0] : args);
        Frame f = waitFor(proto + 1, timeoutMs);
        return hex(f.body);
    }

    public void heartbeat() throws Exception {
        if (sock != null) sendPacket(10013, new byte[0]);
    }

    public void close() {
        try { if (sock != null) sock.close(); } catch (Exception e) {}
        sock = null; sin = null; sout = null; pending = new byte[0]; inbox.clear();
    }

    // ---------- 小工具 ----------
    public static byte[] u16(int v) { return new byte[]{(byte) (v >> 8 & 0xff), (byte) (v & 0xff)}; }
    public static byte[] u32(int v) { return new byte[]{(byte) (v >> 24 & 0xff), (byte) (v >> 16 & 0xff), (byte) (v >> 8 & 0xff), (byte) (v & 0xff)}; }
    public static byte[] str(String s) throws Exception {
        byte[] b = s == null ? new byte[0] : s.getBytes("UTF-8");
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        o.write(u16(b.length)); o.write(b); return o.toByteArray();
    }
    public static byte[] concat(byte[] a, byte[] b) throws Exception {
        ByteArrayOutputStream o = new ByteArrayOutputStream(); o.write(a); o.write(b); return o.toByteArray();
    }
    public static int u16(byte[] b) { return b.length >= 2 ? ((b[0] & 0xff) << 8) | (b[1] & 0xff) : -1; }
    public static String hex(byte[] b) {
        if (b == null) return "";
        StringBuilder sb = new StringBuilder(b.length * 2);
        for (byte x : b) { int v = x & 0xff; if (v < 16) sb.append('0'); sb.append(Integer.toHexString(v)); }
        return sb.toString();
    }
    public static byte[] unhex(String s) {
        if (s == null) return new byte[0];
        s = s.trim();
        int n = s.length() / 2;
        byte[] b = new byte[n];
        for (int i = 0; i < n; i++) b[i] = (byte) Integer.parseInt(s.substring(i * 2, i * 2 + 2), 16);
        return b;
    }
}
