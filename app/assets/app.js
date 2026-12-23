/* 精灵王助手 · 前端（WebView）：连接游戏 + UU 20 项功能面板 */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var CFG_KEYS = ['acc', 'pwd', 'devid', 'qdevid', 'host', 'httpPort', 'gamePort', 'serverId', 'uid'];
  var DEFAULTS = { host: '110.42.5.38', httpPort: '12380', gamePort: '9001', serverId: '1' };

  var connected = false, busy = false, runCount = 0;
  var logs = [], doneSet = {}, curCat = '通用', curFeature = null;

  // ---------------- 配置 ----------------
  function cfgGet(k) { try { return bridge.getCfg(k) || ''; } catch (e) { return ''; } }
  function cfgSet(k, v) { try { bridge.setCfg(k, v); } catch (e) {} }
  function fillInputs() {
    CFG_KEYS.forEach(function (k) { $(k).value = cfgGet(k) || (DEFAULTS[k] || ''); });
  }
  function saveInputs() {
    CFG_KEYS.forEach(function (k) { cfgSet(k, ($(k).value || '').trim()); });
  }
  function uidNum() {
    var t = (cfgGet('uid') || '').trim();
    if (!t) return 0;
    try { return t.toLowerCase().indexOf('0x') === 0 ? parseInt(t, 16) : (parseInt(t, 10) || 0); }
    catch (e) { return 0; }
  }

  // ---------------- 日志 ----------------
  function log(msg, kind) {
    logs.push({ m: String(msg), k: kind || '' });
    if (logs.length > 300) logs.shift();
    renderLogs();
  }
  function renderLogs() {
    $('logCount').textContent = '日志 ' + logs.length + ' 条';
    var list = $('logList');
    if (!logs.length) { list.innerHTML = '<div class="empty">还没有日志</div>'; return; }
    list.innerHTML = logs.map(function (x) {
      return '<div class="l ' + x.k + '">' + esc(x.m) + '</div>';
    }).join('');
    list.scrollTop = list.scrollHeight;
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  // ---------------- 字节工具 ----------------
  function hexBytes(h) {
    var out = new Uint8Array((h || '').length >> 1);
    for (var i = 0; i < out.length; i++) out[i] = parseInt(h.substr(i * 2, 2), 16);
    return out;
  }
  function hexOf(b) {
    var s = '';
    for (var i = 0; i < b.length; i++) s += (b[i] < 16 ? '0' : '') + b[i].toString(16);
    return s;
  }
  var H = {
    u8: function (v) { return (v & 255).toString(16).padStart(2, '0'); },
    u16: function (v) { return H.u8(v >> 8) + H.u8(v); },
    u32: function (v) { return H.u16((v >>> 16) & 0xffff) + H.u16(v & 0xffff); },
    u64: function (v) {
      var x = BigInt(v);
      return H.u32(Number((x >> 32n) & 0xffffffffn)) + H.u32(Number(x & 0xffffffffn));
    }
  };
  function rU8(b, o) { return b[o]; }
  function rU16(b, o) { return (b[o] << 8) | b[o + 1]; }
  function rU32(b, o) { return ((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0; }
  function rU64(b, o) { return BigInt(rU32(b, o)) * 4294967296n + BigInt(rU32(b, o + 4)); }

  // ---------------- 登录 ----------------
  function setConnected(ok, text) {
    connected = ok;
    var p = $('connPill');
    p.className = 'pill ' + (ok ? 'on' : 'off');
    p.querySelector('span').textContent = text || (ok ? '已连接' : '未连接');
    $('loginCard').hidden = ok;
    $('dash').hidden = !ok;
    $('btnLogout').hidden = !ok;
    $('stUid').textContent = uidNum() ? ('0x' + uidNum().toString(16)) : '未设置';
  }

  function doLogin() {
    if (busy) return;
    saveInputs();
    var acc = $('acc').value.trim(), pwd = $('pwd').value;
    if (!acc || !pwd) { showMsg('请填写账号和密码', 'err'); return; }
    busy = true; $('btnLogin').disabled = true; showMsg('正在连接…', '');
    setTimeout(function () {
      var r;
      try {
        r = bridge.login(acc, pwd, $('devid').value.trim(), $('qdevid').value.trim(),
          $('host').value.trim(), parseInt($('httpPort').value || '12380', 10),
          parseInt($('gamePort').value || '9001', 10), parseInt($('serverId').value || '1', 10));
      } catch (e) { r = 'ERR:' + e; }
      busy = false; $('btnLogin').disabled = false;
      if (r.indexOf('OK:') !== 0) { showMsg(r.replace(/^ERR:/, '登录失败：'), 'err'); return; }
      showMsg('已连接', 'ok');
      setConnected(true, '已连接');
      log('登录成功 ' + r.slice(3), 'sys');
      loadRole();
      renderGrid();
    }, 30);
  }
  function doLogout() {
    try { bridge.logout(); } catch (e) {}
    setConnected(false);
    $('stRole').textContent = '—';
    doneSet = {}; runCount = 0; $('stRun').textContent = '0';
    renderGrid();
    log('已断开', 'sys');
  }
  function showMsg(t, k) { $('loginMsg').textContent = t; $('loginMsg').className = 'msg ' + (k || ''); }

  function loadRole() {
    var r = call(10101);
    if (r.err || !r.b || r.b.length < 6) return;
    var b = r.b, rid = rU32(b, 0), nl = rU16(b, 4), name = '';
    try { name = new TextDecoder().decode(b.slice(6, 6 + nl)); } catch (e) {}
    $('stRole').textContent = name || ('#' + rid);
    log('角色：' + (name || '?') + ' (' + rid + ')', 'sys');
  }

  function tryRelogin() {
    var r = bridge.login($('acc').value.trim(), $('pwd').value.trim(), $('devid').value.trim(),
      $('qdevid').value.trim(), $('host').value.trim(), parseInt($('httpPort').value || '12380', 10),
      parseInt($('gamePort').value || '9001', 10), parseInt($('serverId').value || '1', 10));
    if (r.indexOf('OK:') === 0) { log('自动重连成功', 'sys'); return true; }
    return false;
  }

  // ---------------- 协议调用 ----------------
  function call(proto, argsHex, timeout) {
    if (!connected) return { err: '未连接' };
    var r = bridge.call(proto, argsHex || '', timeout || 8000);
    if (r.indexOf('OK:') === 0) return { b: hexBytes(r.slice(3)) };
    if (/Broken pipe|连接已断开|未连接|超时|EOF|Socket/i.test(r)) {
      log('连接断开，自动重连…', 'sys');
      if (tryRelogin()) {
        r = bridge.call(proto, argsHex || '', timeout || 8000);
        if (r.indexOf('OK:') === 0) return { b: hexBytes(r.slice(3)) };
      }
    }
    return { err: r.replace(/^ERR:/, '') };
  }

  // ---------------- 结果渲染小工具 ----------------
  function out(html) { $('sheetOut').innerHTML = html; }
  function kv(pairs) {
    return '<div class="kv">' + pairs.map(function (p) {
      return '<div><b>' + esc(p[1]) + '</b><span>' + esc(p[0]) + '</span></div>';
    }).join('') + '</div>';
  }
  function bar(label, val, max) {
    var pct = max > 0 ? Math.max(0, Math.min(100, (val / max) * 100)) : 0;
    return '<div class="bar"><div class="bl"><span>' + esc(label) + '</span><span>' + esc(String(val)) +
      '</span></div><div class="bt"><div class="bf" style="width:' + pct.toFixed(1) + '%"></div></div></div>';
  }
  function codeText(proto, b) { return b && b.length ? ('返回码 ' + b[0]) : '无返回'; }

  // ---------------- 20 项功能 ----------------
  var FEATURES = [
    {
      id: 'carlos', name: '自动飞机', cat: '通用', icon: '✈️', desc: '卡洛斯 14807 / 14801', act: '读取信息',
      run: function () {
        var r = call(14807); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b; var n = rU16(b, 8), list = [];
        for (var i = 0; i < n; i++) list.push(rU32(b, 10 + i * 4));
        out(kv([['次数', rU16(b, 0)], ['已用', rU16(b, 2)], ['可买', rU16(b, 4)], ['飞机等级', rU16(b, 6)],
          ['胜利气体', rU32(b, 10 + n * 4)], ['列表', list.join(' / ')]]));
      }
    },
    {
      id: 'miwen', name: '秘闻升级', cat: '通用', icon: '📖', desc: '秘闻 24001', act: '读取秘闻',
      run: function () {
        var r = call(24001); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b, o = 0, n1 = rU16(b, o); o += 2;
        var skills = []; for (var i = 0; i < n1; i++) { skills.push(rU16(b, o)); o += 2; }
        var n2 = rU16(b, o); o += 2;
        var totems = []; for (var j = 0; j < n2; j++) { totems.push(rU16(b, o)); o += 2; }
        out(kv([['技能', n1 + ' 项'], ['图腾', n2 + ' 项']]) +
          '<div class="sheet-out">技能等级：' + esc(skills.join(' ')) + '\n图腾等级：' + esc(totems.join(' ')) + '</div>');
      }
    },
    {
      id: 'mini', name: '迷你伙伴进阶', cat: '通用', icon: '🤝', desc: '迷你伙伴 23316', act: '读取伙伴',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(23316, H.u64(u) + H.u8(0)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['请求精灵', String(rU64(b, 0))], ['下标', b[8]], ['伙伴 uid', String(rU64(b, 9))],
          ['值1', rU16(b, 17)], ['值2', rU16(b, 19)], ['值3', rU16(b, 21)]]));
      }
    },
    {
      id: 'conquest', name: '海洋占点', cat: '通用', icon: '🏝️', desc: '征服之岛 21505', act: '读取信息',
      run: function () {
        var r = call(21505); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b; var n = rU16(b, 8), list = [];
        for (var i = 0; i < n; i++) list.push(rU32(b, 10 + i * 4));
        out(kv([['次数', rU16(b, 0)], ['已用', rU16(b, 2)], ['可买', rU16(b, 4)], ['飞机等级', rU16(b, 6)],
          ['胜利气体', rU32(b, 10 + n * 4)], ['列表', list.join(' / ')]]));
      }
    },
    {
      id: 'tower', name: '一键闯关', cat: '通用', icon: '🗼', desc: '无尽塔 23602', act: '读取时间',
      run: function () {
        var r = call(23602); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['开始', rU32(b, 0)], ['结束', rU32(b, 4)], ['展示', rU32(b, 8)]]));
      }
    },
    {
      id: 'gerbook', name: '精灵殿堂', cat: '通用', icon: '🏛️', desc: '精灵图鉴 23213', act: '读取图鉴',
      run: function () {
        var r = call(23213); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['字节数', r.b.length], ['首字节', r.b[0]]]));
      }
    },
    {
      id: 'gacha', name: '批量扭蛋', cat: '通用', icon: '🎰', desc: '召唤商店 12020', act: '读取商店',
      run: function () {
        var r = call(12020); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b, html = '';
        for (var i = 0; i < 3; i++) html += '<div class="sheet-out">商店' + (i + 1) + ' 刷新：' +
          rU32(b, i * 12) + ' / ' + rU32(b, i * 12 + 4) + ' / ' + rU32(b, i * 12 + 8) + '</div>';
        out(html);
      }
    },
    {
      id: 'crystal', name: '一键晶体', cat: '粉宠', icon: '💎', desc: '晶体 21306', act: '读取晶体',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(21306, H.u64(u)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b; if (b.length < 12) return out('返回：' + codeText(21306, b));
        var n = rU16(b, 10), html = '', o = 12;
        for (var i = 0; i < n && o + 20 <= b.length; i++, o += 20) {
          html += bar('类型 ' + b[o] + ' · 品质 ' + b[o + 1] + ' · 等级 ' + rU16(b, o + 2), rU16(b, o + 2), 10);
        }
        out(kv([['返回码', b[0]], ['晶体种类', n]]) + html);
      }
    },
    {
      id: 'qualification', name: '资质升级', cat: '粉宠', icon: '📊', desc: '资质预览 10498', act: '读取资质',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(10498, H.u64(u)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['精灵', String(rU64(b, 0))], ['数值', b.length >= 10 ? rU16(b, 8) : -1]]));
      }
    },
    {
      id: 'infinite', name: '无限进化', cat: '粉宠', icon: '♾️', desc: '无限进化 13811', act: '读取进化',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(13811, H.u64(u)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b, n = rU16(b, 8), html = '', o = 10, max = 0, vals = [];
        for (var i = 0; i < n && o + 17 <= b.length; i++, o += 17) { var v = Number(rU64(b, o + 9)); vals.push([b[o], v]); if (v > max) max = v; }
        vals.forEach(function (x) { html += bar('属性 ' + x[0], x[1], max); });
        out(kv([['属性条数', n]]) + html);
      }
    },
    {
      id: 'awake', name: '刷觉醒', cat: '粉宠', icon: '✨', desc: '觉醒 20601', act: '试觉醒 1 阶',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(20601, H.u64(u) + H.u8(1)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['返回码', b[0]], ['精灵', b.length >= 14 ? String(rU64(b, 5)) : '—'], ['阶段', b.length >= 14 ? b[13] : '—']]));
      }
    },
    {
      id: 'soul', name: '神装洗灵', cat: '神宠', icon: '🔮', desc: '神装洗灵 18725', act: '试洗灵',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(18725, H.u64(u) + H.u16(0)); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['返回码', r.b[0]]]));
      }
    },
    {
      id: 'zcrystal', name: '纯晶洗练', cat: '粉宠', icon: '🔷', desc: '纯晶洗练 10690', act: '查看洗练',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(10690, H.u64(u)); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['返回码', r.b[0]]]));
      }
    },
    {
      id: 'talent', name: '一键天赋', cat: '粉宠', icon: '🧠', desc: '天赋 14601', act: '读取天赋',
      run: function () {
        var r = call(14601); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b, n = rU16(b, 0), cnt = 0, o = 2;
        for (var i = 0; i < n && o + 8 <= b.length; i++, o += 8) if (rU32(b, o + 4) > 0) cnt++;
        out(kv([['天赋数', n], ['已学', cnt]]) + bar('已学天赋', cnt, n));
      }
    },
    {
      id: 'training', name: '暗金特训', cat: '粉宠', icon: '🏋️', desc: '暗金特训 23501', act: '读取特训',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(23501, H.u64(u)); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['精灵', String(rU64(b, 0))], ['训练营', rU16(b, 8)], ['字节', b.length]]));
      }
    },
    {
      id: 'coord', name: '协调训练', cat: '粉宠', icon: '🎯', desc: '协调训练 21720', act: '读取训练',
      run: function () {
        var r = call(21720); if (r.err) return out('错误: ' + esc(r.err));
        var b = r.b;
        out(kv([['可训练精灵', rU16(b, 0)], ['字节', b.length]]));
      }
    },
    {
      id: 'pink', name: '粉宠装备', cat: '粉宠', icon: '🛡️', desc: '粉宠装备 10678', act: '试升星',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(10678, H.u64(u) + H.u64(0) + H.u16(0) + H.u32(0)); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['返回码', r.b[0]]]));
      }
    },
    {
      id: 'sweep', name: '一键扫荡', cat: '通用', icon: '⚔️', desc: '一键扫荡 16312', act: '试扫荡',
      run: function () {
        var r = call(16312, '', 5000); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['字节', r.b.length], ['首字节', r.b[0]]]));
      }
    },
    {
      id: 'ditto', name: '百变怪转换', cat: '通用', icon: '🔄', desc: '百变怪转换 18407', act: '试转换',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(18407, H.u64(u) + H.u32(0)); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['返回码', r.b[0]]]));
      }
    },
    {
      id: 'dynamax', name: '神宠极巨化', cat: '神宠', icon: '💥', desc: '神宠 18605', act: '读取属性',
      run: function () {
        var u = uidNum(); if (!u) return out('请先在高级设置填写精灵 UID');
        var r = call(18605, H.u64(u) + H.u8(0)); if (r.err) return out('错误: ' + esc(r.err));
        out(kv([['字节', r.b.length], ['首字节', r.b[0]]]));
      }
    }
  ];

  // ---------------- 界面渲染 ----------------
  function renderGrid() {
    var g = $('featureGrid'), list = FEATURES.filter(function (f) { return f.cat === curCat; });
    if (curCat === '日志') { g.hidden = true; $('logPane').hidden = false; return; }
    g.hidden = false; $('logPane').hidden = true;
    g.innerHTML = list.map(function (f) {
      return '<button class="fcard ' + (doneSet[f.id] ? 'done' : '') + '" data-id="' + f.id + '" data-cat="' + f.cat + '">' +
        '<span class="dot"></span><span class="fi">' + f.icon + '</span>' +
        '<span class="fn">' + esc(f.name) + '</span><span class="fd">' + esc(f.desc) + '</span></button>';
    }).join('');
    Array.prototype.forEach.call(g.querySelectorAll('.fcard'), function (el) {
      el.onclick = function () { openSheet(el.getAttribute('data-id')); };
    });
  }

  function openSheet(id) {
    var f = FEATURES.filter(function (x) { return x.id === id; })[0];
    if (!f) return;
    curFeature = f;
    $('sheetIco').textContent = f.icon;
    $('sheetName').textContent = f.name;
    $('sheetDesc').textContent = f.desc;
    $('sheetBody').innerHTML = '<div class="sheet-actions"><button class="btn primary" id="btnAct">' + esc(f.act) + '</button></div>';
    $('sheetOut').innerHTML = '';
    $('sheet').hidden = false; $('sheetMask').hidden = false; document.body.classList.add('locked');
    $('btnAct').onclick = function () { runFeature(f); };
  }
  function closeSheet() { $('sheet').hidden = true; $('sheetMask').hidden = true; document.body.classList.remove('locked'); curFeature = null; }

  function runFeature(f) {
    var btn = $('btnAct');
    if (btn) { btn.disabled = true; btn.textContent = '执行中…'; }
    setTimeout(function () {
      try { f.run(); doneSet[f.id] = true; runCount++; $('stRun').textContent = runCount; log('已执行：' + f.name, 'ok'); }
      catch (e) { out('执行异常: ' + esc(e && e.message ? e.message : e)); log('异常：' + f.name + ' ' + e, 'err'); }
      if (btn) { btn.disabled = false; btn.textContent = f.act; }
      renderGrid();
    }, 20);
  }

  // ---------------- 事件绑定 ----------------
  function boot() {
    fillInputs();
    CFG_KEYS.forEach(function (k) {
      $(k).addEventListener('change', function () { cfgSet(k, ($(k).value || '').trim()); if (k === 'uid') $('stUid').textContent = uidNum() ? ('0x' + uidNum().toString(16)) : '未设置'; });
    });
    $('btnLogin').onclick = doLogin;
    $('btnLogout').onclick = doLogout;
    $('connPill').onclick = function () { if (!connected) $('acc').focus(); };
    $('sheetClose').onclick = closeSheet;
    $('sheetMask').onclick = closeSheet;
    $('btnClearLog').onclick = function () { logs = []; renderLogs(); };
    Array.prototype.forEach.call($('tabs').querySelectorAll('button'), function (b) {
      b.onclick = function () {
        curCat = b.getAttribute('data-cat');
        Array.prototype.forEach.call($('tabs').querySelectorAll('button'), function (x) { x.classList.toggle('on', x === b); });
        renderGrid();
      };
    });
    setConnected(false);
    renderLogs();
    log('就绪：填写账号 → 登录游戏 → 点功能卡片', 'sys');
    setInterval(function () { if (connected) { try { bridge.heartbeat(); } catch (e) {} } }, 20000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
