/* 热血脚本助手 —— WebView 前端逻辑 */
(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);

  const DEFAULTS = {
    repo: 'lishangaaa/rexue-cloud',
    branch: 'main',
    host: '110.42.5.38',
    httpPort: '12380',
    gamePort: '9001',
    serverId: '1'
  };

  let protos = null;      // name -> proto id
  let codeTexts = null;   // proto -> {code: text}（webscripts/code_text.json）
  let scripts = [];       // manifest scripts
  let connected = false;

  // ---------- 配置存取 ----------
  function cfgGet(k) {
    try { return bridge.getCfg(k) || ''; } catch (e) { return ''; }
  }
  function cfgSet(k, v) {
    try { bridge.setCfg(k, v); } catch (e) {}
  }

  function fillInputs() {
    $('repo').value = cfgGet('repo') || DEFAULTS.repo;
    $('branch').value = cfgGet('branch') || DEFAULTS.branch;
    $('host').value = cfgGet('host') || DEFAULTS.host;
    $('httpPort').value = cfgGet('httpPort') || DEFAULTS.httpPort;
    $('gamePort').value = cfgGet('gamePort') || DEFAULTS.gamePort;
    $('serverId').value = cfgGet('serverId') || DEFAULTS.serverId;
    $('acc').value = cfgGet('acc');
    $('pwd').value = cfgGet('pwd');
    $('devid').value = cfgGet('devid');
    $('qdevid').value = cfgGet('qdevid');
  }

  function saveFromInputs() {
    ['repo', 'branch', 'host', 'httpPort', 'gamePort', 'serverId', 'acc', 'pwd', 'devid', 'qdevid']
      .forEach(k => cfgSet(k, $(k).value.trim()));
  }

  ['repo', 'branch', 'host', 'httpPort', 'gamePort', 'serverId', 'acc', 'pwd', 'devid', 'qdevid']
    .forEach(k => {
      const el = $(k);
      if (el) el.addEventListener('change', () => cfgSet(k, el.value.trim()));
    });

  // ---------- 日志 ----------
  function log(msg, cls) {
    const box = $('log');
    const empty = box.querySelector('.log-empty');
    if (empty) empty.remove();
    const line = document.createElement('span');
    line.className = 'ln' + (cls ? ' ' + cls : '');
    const t = new Date();
    const hh = String(t.getHours()).padStart(2, '0');
    const mm = String(t.getMinutes()).padStart(2, '0');
    const ss = String(t.getSeconds()).padStart(2, '0');
    line.innerHTML = '<span class="t">' + hh + ':' + mm + ':' + ss + '</span>' + esc(msg);
    box.appendChild(line);
    box.scrollTop = box.scrollHeight;
  }
  function esc(s) {
    return String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  }

  // ---------- 连接状态 ----------
  function setConnected(on, text) {
    connected = on;
    const p = $('connPill');
    p.className = 'pill ' + (on ? 'on' : 'off');
    p.querySelector('span').textContent = text || (on ? '已连接' : '未连接');
  }

  // ---------- 登录 ----------
  function randomHex(n) {
    let s = '';
    const chars = '0123456789abcdef';
    for (let i = 0; i < n; i++) s += chars[Math.floor(Math.random() * 16)];
    return s;
  }
  function ensureDevices() {
    let devid = $('devid').value.trim();
    let qdevid = $('qdevid').value.trim();
    if (!devid) {
      devid = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
        const r = Math.random() * 16 | 0;
        return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
      });
      $('devid').value = devid;
      cfgSet('devid', devid);
    }
    if (!qdevid) {
      qdevid = randomHex(32);
      $('qdevid').value = qdevid;
      cfgSet('qdevid', qdevid);
    }
  }

  function doLogin() {
    saveFromInputs();
    ensureDevices();
    const acc = $('acc').value.trim();
    const pwd = $('pwd').value.trim();
    if (!acc || !pwd) { log('请填写账号和密码', 'err'); return; }
    const msg = $('loginMsg');
    msg.className = 'msg';
    msg.textContent = '登录中…';
    $('btnLogin').disabled = true;
    log('开始登录 ' + acc + ' …', 'sys');
    // 让界面先刷新一次再进入阻塞的 Java 调用
    setTimeout(() => {
      const r = bridge.login(acc, pwd, $('devid').value.trim(), $('qdevid').value.trim(),
        $('host').value.trim(), parseInt($('httpPort').value || '12380', 10),
        parseInt($('gamePort').value || '9001', 10),
        parseInt($('serverId').value || '1', 10));
      $('btnLogin').disabled = false;
      if (r.indexOf('OK:') === 0) {
        const parts = r.slice(3).split('|');
        setConnected(true, '已连接');
        msg.className = 'msg ok';
        msg.textContent = parts.slice(1).join(' ');
        log('登录成功 ' + parts.slice(1).join(' '), 'ok');
      } else {
        setConnected(false, '未连接');
        msg.className = 'msg bad';
        msg.textContent = r.replace('ERR:', '登录失败: ');
        log(r, 'err');
      }
    }, 60);
  }

  function doLogout() {
    try { bridge.logout(); } catch (e) {}
    setConnected(false, '未连接');
    $('loginMsg').textContent = '';
    log('已断开连接', 'sys');
  }

  // ---------- GitHub 脚本 ----------
  function ghFetchFile(path) {
    // 走 api.github.com（设备上 raw.githubusercontent / jsdelivr 被墙）
    const repo = ($('repo').value.trim() || DEFAULTS.repo);
    const branch = $('branch').value.trim() || DEFAULTS.branch;
    const url = 'https://api.github.com/repos/' + repo + '/contents/' + path + '?ref=' + encodeURIComponent(branch);
    const r = bridge.httpGet(url);
    if (r.indexOf('OK:') !== 0) return null;
    try {
      const j = JSON.parse(r.slice(3));
      if (!j.content) return null;
      const bin = atob(j.content.replace(/\s/g, ''));
      const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
      return new TextDecoder().decode(bytes);
    } catch (e) { return null; }
  }

  function refreshScripts() {
    saveFromInputs();
    const msg = $('srcMsg');
    msg.textContent = '加载中…';
    log('从 GitHub 刷新脚本清单…', 'sys');
    setTimeout(() => {
      const txt = ghFetchFile('webscripts/manifest.json');
      if (txt === null) {
        msg.textContent = '加载失败（api.github.com 不通或无此文件）';
        log('加载脚本清单失败', 'err');
        return;
      }
      let data;
      try { data = JSON.parse(txt); } catch (e) { msg.textContent = '清单格式错误'; return; }
      scripts = data.scripts || [];
      msg.textContent = '已加载 ' + scripts.length + ' 个脚本';
      $('scriptCount').textContent = scripts.length + ' 个';
      renderScripts();
      log('脚本清单已加载: ' + scripts.length + ' 个', 'ok');
      loadProtos();
      loadCodeTexts();
    }, 60);
  }

  function loadProtos() {
    if (protos) return;
    const txt = ghFetchFile('webscripts/protos.json');
    if (txt !== null) {
      try { protos = JSON.parse(txt); log('协议表已加载 (' + Object.keys(protos).length + ' 条)', 'sys'); }
      catch (e) { protos = {}; }
    }
  }

  function loadCodeTexts() {
    if (codeTexts) return;
    const txt = ghFetchFile('webscripts/code_text.json');
    if (txt !== null) {
      try { codeTexts = JSON.parse(txt); log('返回码文案已加载 (' + Object.keys(codeTexts).length + ' 条)', 'sys'); }
      catch (e) { codeTexts = {}; }
    }
  }

  function codeResult(proto, code) {
    // 返回 { ok, text }：1 默认成功（14801=0、21211=2），其余查文案表
    const OK = { '14801': [0], '21211': [1, 2] };
    const okCodes = OK[String(proto)];
    const ent = codeTexts && codeTexts[String(proto)];
    const ok = okCodes ? okCodes.indexOf(code) >= 0
      : (ent && ent.ok === 0 || ent && ent.ok === 1 ? code === ent.ok : code === 1);
    let text = null;
    const m = ent && ent.code;
    if (m) {
      if (m[String(code)] !== undefined) text = m[String(code)];
      else if (!ok && m['other'] !== undefined) text = m['other'];
    }
    if (!text) text = ok ? '成功' : ('返回码 ' + code);
    if (typeof text === 'string') text = text.replace(/%d|%s/g, String(code));
    return { ok: ok, text: text };
  }

  function renderScripts() {
    const list = $('scriptList');
    list.innerHTML = '';
    if (!scripts.length) { list.innerHTML = '<div class="empty">没有可用的脚本</div>'; return; }
    scripts.forEach((s, i) => {
      const item = document.createElement('div');
      item.className = 'item';
      item.innerHTML =
        '<div class="ico">' + esc(s.icon || '📜') + '</div>' +
        '<div class="meta"><div class="name">' + esc(s.name || s.file) +
        (s.category ? ' <span class="chip">' + esc(s.category) + '</span>' : '') + '</div>' +
        '<div class="desc">' + esc(s.desc || '') + '</div></div>';
      const btn = document.createElement('button');
      btn.className = 'btn primary run';
      btn.textContent = '运行';
      btn.onclick = () => runScript(s);
      item.appendChild(btn);
      list.appendChild(item);
    });
  }

  function bytesFromHex(hex) {
    const out = new Uint8Array(hex.length / 2);
    for (let i = 0; i < out.length; i++) out[i] = parseInt(hex.substr(i * 2, 2), 16);
    return out;
  }

  function tryRelogin() {
    const r = bridge.login($('acc').value.trim(), $('pwd').value.trim(),
      $('devid').value.trim(), $('qdevid').value.trim(),
      $('host').value.trim(), parseInt($('httpPort').value || '12380', 10),
      parseInt($('gamePort').value || '9001', 10),
      parseInt($('serverId').value || '1', 10));
    if (r.indexOf('OK:') === 0) { setConnected(true, '已连接'); log('自动重连成功', 'sys'); return true; }
    return false;
  }

  function makeApi() {
    return {
      log: (m) => log(String(m)),
      ok: (m) => log(String(m), 'ok'),
      err: (m) => log(String(m), 'err'),
      sleep: (ms) => new Promise(r => setTimeout(r, ms)),
      proto: (name) => (protos && protos[name]) ? protos[name] : 0,
      call: (proto, argsHex, timeout) => {
        let r = bridge.call(proto, argsHex || '', timeout || 8000);
        if (r.indexOf('OK:') === 0) return { ok: true, hex: r.slice(3) };
        if (/Broken pipe|连接已断开|未连接|超时|EOF|Socket/i.test(r)) {
          log('连接断开，自动重连…', 'sys');
          if (tryRelogin()) {
            r = bridge.call(proto, argsHex || '', timeout || 8000);
            if (r.indexOf('OK:') === 0) return { ok: true, hex: r.slice(3) };
          }
        }
        return { ok: false, err: r };
      },
      callName: (name, argsHex, timeout) => {
        const id = (protos && protos[name]) || 0;
        if (!id) return { ok: false, err: '未知协议 ' + name };
        return makeApi().call(id, argsHex, timeout);
      },
      bytes: bytesFromHex,
      uid: () => { const t = (cfgGet('uid') || '').trim(); if (!t) return 0; try { return t.toLowerCase().startsWith('0x') ? parseInt(t, 16) : parseInt(t, 10) || 0; } catch (e) { return 0; } },
      result: (proto, code) => codeResult(proto, code),
      codeOf: (hex) => { const b = bytesFromHex(hex || ''); return b.length ? b[0] : -1; }
    };
  }

  async function runScript(s) {
    log('▶ 拉取脚本: ' + s.file, 'sys');
    const code = ghFetchFile('webscripts/' + s.file);
    if (code === null) { log('拉取失败: ' + s.file, 'err'); return; }
    log('▶ 开始运行「' + (s.name || s.file) + '」');
    await new Promise(res => setTimeout(res, 30));
    const api = makeApi();
    try {
      const fn = new Function('api', 'return (async () => {\n' + code + '\n})();');
      await fn(api);
      log('✔ 完成「' + (s.name || s.file) + '」', 'ok');
    } catch (e) {
      log('✘ ' + (e && e.message ? e.message : e), 'err');
    }
  }

  // ---------- 绑定 ----------
  window.addEventListener('load', () => {
    fillInputs();
    $('btnLogin').onclick = doLogin;
    $('btnLogout').onclick = doLogout;
    $('btnRefresh').onclick = refreshScripts;
    $('btnClearLog').onclick = () => { $('log').innerHTML = '<div class="log-empty">等待运行…</div>'; };
    // 心跳（连接后每 20s 一次）
    setInterval(() => { if (connected) { try { bridge.heartbeat(); } catch (e) {} } }, 20000);
    log('就绪。填账号 → 登录 → 刷新脚本 → 运行', 'sys');
  });
})();
