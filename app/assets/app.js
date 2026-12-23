/* 精灵王助手 · 前端（WebView）：连接游戏 + UU 20 项功能面板 */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var CFG_KEYS = ['acc', 'pwd', 'devid', 'qdevid', 'host', 'httpPort', 'gamePort', 'serverId', 'uid'];
  var DEFAULTS = { host: '110.42.5.38', httpPort: '12380', gamePort: '9001', serverId: '1' };

  var connected = false, busy = false, runCount = 0, logs = [], doneSet = {}, curCat = '通用';

  function cfgGet(k) { try { return bridge.getCfg(k) || ''; } catch (e) { return ''; } }
  function cfgSet(k, v) { try { bridge.setCfg(k, v); } catch (e) {} }
  function fillInputs() {
    CFG_KEYS.forEach(function (k) { $(k).value = cfgGet(k) || (DEFAULTS[k] || ''); });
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
  var H = {
    u8: function (v) { return (v & 255).toString(16).padStart(2, '0'); },
    u16: function (v) { return H.u8(v >> 8) + H.u8(v); },
    u32: function (v) { return H.u16((v >>> 16) & 0xffff) + H.u16(v & 0xffff); },
    u64: function (v) {
      var x = BigInt(v);
      return H.u32(Number((x >> 32n) & 0xffffffffn)) + H.u32(Number(x & 0xffffffffn));
    }
  };
  function rU16(b, o) { return (b[o] << 8) | b[o + 1]; }
  function rU32(b, o) { return ((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0; }
  function rU64(b, o) { return BigInt(rU32(b, o)) * 4294967296n + BigInt(rU32(b, o + 4)); }

  // ---------------- 连接 ----------------
  function setConnected(ok, text) {
    connected = ok;
    var p = $('connPill');
    p.className = 'pill ' + (ok ? 'on' : 'off');
    p.querySelector('span').textContent = text || (ok ? '已连接' : '未连接');
    $('loginCard').hidden = ok;
    $('introCard').hidden = ok;
    $('dash').hidden = !ok;
    $('btnLogout').hidden = !ok;
    updatePetLabel();
  }
  function showMsg(t, k) { $('loginMsg').textContent = t; $('loginMsg').className = 'msg ' + (k || ''); }

  function doLogin() {
    if (busy) return;
    CFG_KEYS.forEach(function (k) { cfgSet(k, ($(k).value || '').trim()); });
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
      // 防止「点登录」的同一个点击落到刚渲染出来的功能卡片上
      $('dash').style.pointerEvents = 'none';
      setTimeout(function () { $('dash').style.pointerEvents = ''; }, 600);
      log('登录成功 ' + r.slice(3), 'sys');
      loadRole();
      autoPet();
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
  function loadRole() {
    var r = call(10101);
    if (r.err || !r.b || r.b.length < 6) return;
    var b = r.b, rid = rU32(b, 0), nl = rU16(b, 4), name = '';
    try { name = new TextDecoder().decode(b.slice(6, 6 + nl)); } catch (e) {}
    $('stRole').textContent = name || ('#' + rid);
    log('角色：' + (name || '?') + ' (' + rid + ')', 'sys');
  }
  // ---------------- 精灵（10450 列表 + 选择） ----------------
  function parsePetList(b) {
    if (!b || b.length < 2) return [];
    var n = rU16(b, 0), p = 2, out = [];
    for (var i = 0; i < n && p + 13 <= b.length; i++, p += 13) {
      out.push({ uid: rU64(b, p), slot: b[p + 8] });
    }
    return out;
  }
  function updatePetLabel() {
    var u = uidNum();
    var t = u ? ('0x' + u.toString(16)) : '未选择（点右边按钮）';
    if ($('curPet')) $('curPet').textContent = t;
    $('stUid').textContent = u ? ('0x' + u.toString(16)) : '未设置';
  }
  function setPet(uid) {
    var hex = '0x' + BigInt(uid).toString(16);
    cfgSet('uid', hex);
    $('uid').value = hex;
    updatePetLabel();
  }
  function autoPet() {
    var r = call(10450);
    if (r.err) { log('读取精灵列表失败：' + r.err, 'err'); return; }
    var pets = parsePetList(r.b);
    if (!pets.length) { log('精灵列表为空', 'err'); return; }
    if (!uidNum()) {
      setPet(pets[0].uid);
      log('已自动获取精灵：共 ' + pets.length + ' 只，默认选 1 号', 'sys');
    } else {
      log('精灵列表：共 ' + pets.length + ' 只（当前已选 ' + uidNum() + '）', 'sys');
    }
  }
  function openPetPicker() {
    var r = call(10450);
    if (r.err) { log('读取精灵列表失败：' + r.err, 'err'); return; }
    var pets = parsePetList(r.b);
    $('sheetIco').textContent = '🐾';
    $('sheetName').textContent = '选择精灵';
    $('sheetDesc').textContent = '共 ' + pets.length + ' 只 · 点一只选中';
    $('sheetAbout').textContent = '点下面任意一只，它的 UID 就会自动填入（所有需要精灵的功能都会用它）。';
    $('sheetFields').innerHTML = '';
    $('sheetOut').innerHTML = '';
    $('sheetBody').innerHTML = pets.length
      ? '<div class="petlist">' + pets.map(function (p) {
          return '<button class="petitem" data-uid="' + p.uid + '"><b>#' + p.slot + ' 精灵</b>' +
            '<span>0x' + p.uid.toString(16) + '</span></button>';
        }).join('') + '</div>'
      : '<div class="sub">没有可选的精灵</div>';
    Array.prototype.forEach.call($('sheetBody').querySelectorAll('.petitem'), function (b) {
      b.onclick = function () {
        setPet(b.getAttribute('data-uid'));
        log('已选择精灵 #' + ' uid=0x' + BigInt(b.getAttribute('data-uid')).toString(16), 'sys');
        closeSheet();
      };
    });
    $('sheet').hidden = false; $('sheetMask').hidden = false;
    document.body.classList.add('locked');
    $('sheet').scrollTop = 0;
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

  // ---------------- 输出小工具 ----------------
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
  function note(t) { return '<p class="sheet-about">' + esc(t) + '</p>'; }

  function E(t) { return '<div style="color:var(--red);font-size:12.5px">' + esc(t) + '</div>'; }
  function needUid() { return uidNum() ? null : E('请先在「高级设置」填写精灵 UID（例如 0x1234567）'); }

  // ---------------- 20 项功能 ----------------
  var FEATURES = [
    {
      id: 'carlos', name: '自动飞机', cat: '通用', icon: '✈️', desc: '卡洛斯 14807 / 14801',
      about: '卡洛斯战场：查看今日场次、报名参战。全自动打飞机（报名→监听→换岛→攻击）请用桌面脚本 scripts/卡洛斯/卡洛斯自动.py auto。',
      actions: [
        { n: '读取状态', f: function () {
          var r = call(14807); if (r.err) return E(r.err);
          var b = r.b, n = rU16(b, 8), list = [];
          for (var i = 0; i < n; i++) list.push(rU32(b, 10 + i * 4));
          return kv([['今日次数', rU16(b, 0)], ['已用', rU16(b, 2)], ['可购买', rU16(b, 4)], ['飞机等级', rU16(b, 6)],
            ['胜利气体', rU32(b, 10 + n * 4)], ['奖励档', list.join(' / ')]]);
        } },
        { n: '报名参战', f: function () {
          var r = call(14801); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]) + note('0 = 已加入卡洛斯队列');
        } }
      ]
    },
    {
      id: 'miwen', name: '秘闻升级', cat: '通用', icon: '📖', desc: '秘闻 24001 / 24003 / 24005',
      about: '读取秘闻技能与图腾等级，可对指定下标升级（需要材料）。',
      fields: [{ k: 'idx', t: '下标（从 0 开始）', def: '0' }],
      actions: [
        { n: '读取秘闻', f: function () {
          var r = call(24001); if (r.err) return E(r.err);
          var b = r.b, o = 0, n1 = rU16(b, o), sk = [];
          o += 2;
          for (var i = 0; i < n1; i++) { sk.push(rU16(b, o)); o += 2; }
          var n2 = rU16(b, o); o += 2; var tt = [];
          for (var j = 0; j < n2; j++) { tt.push(rU16(b, o)); o += 2; }
          return kv([['技能', n1 + ' 项'], ['图腾', n2 + ' 项']]) + note('技能等级：' + sk.join(' ') + '　图腾等级：' + tt.join(' '));
        } },
        { n: '升级技能', f: function (v) {
          var r = call(24003, H.u8(parseInt(v.idx, 10) || 0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } },
        { n: '升级图腾', f: function (v) {
          var r = call(24005, H.u8(parseInt(v.idx, 10) || 0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]) + note('0 = 升级成功');
        } }
      ]
    },
    {
      id: 'mini', name: '迷你伙伴进阶', cat: '通用', icon: '🤝', desc: '迷你伙伴 23316',
      about: '读取当前精灵的迷你伙伴状态（需要精灵 UID）。',
      actions: [
        { n: '读取伙伴', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(23316, H.u64(uidNum()) + H.u8(0)); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['精灵 uid', String(rU64(b, 0))], ['伙伴 uid', String(rU64(b, 9))],
            ['值1', rU16(b, 17)], ['值2', rU16(b, 19)], ['值3', rU16(b, 21)]]);
        } }
      ]
    },
    {
      id: 'conquest', name: '海洋占点', cat: '通用', icon: '🏝️', desc: '征服之岛 21505 / 21501',
      about: '征服之岛：查看剩余次数与胜利气体，可报名 / 取消报名。',
      actions: [
        { n: '读取状态', f: function () {
          var r = call(21505); if (r.err) return E(r.err);
          var b = r.b, n = rU16(b, 8), list = [];
          for (var i = 0; i < n; i++) list.push(rU32(b, 10 + i * 4));
          return kv([['今日次数', rU16(b, 0)], ['已用', rU16(b, 2)], ['可购买', rU16(b, 4)], ['飞机等级', rU16(b, 6)],
            ['胜利气体', rU32(b, 10 + n * 4)], ['奖励档', list.join(' / ')]]);
        } },
        { n: '报名', f: function () {
          var r = call(21501); if (r.err) return E(r.err);
          var t = '返回码 ' + r.b[0];
          if (r.b.length >= 5) t += '，剩余次数 ' + rU32(r.b, 1);
          return kv([['报名', t]]);
        } },
        { n: '取消报名', f: function () {
          var r = call(21507); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'tower', name: '一键闯关', cat: '通用', icon: '🗼', desc: '无尽塔 23602 / 23617',
      about: '无尽塔：查看活动时间，可尝试发起挑战。',
      actions: [
        { n: '读取时间', f: function () {
          var r = call(23602); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['开始', rU32(b, 0)], ['结束', rU32(b, 4)], ['展示', rU32(b, 8)]]);
        } },
        { n: '发起挑战', f: function () {
          var r = call(23617, '', 15000); if (r.err) return E(r.err);
          return kv([['返回字节', r.b.length]]);
        } }
      ]
    },
    {
      id: 'gerbook', name: '精灵殿堂', cat: '通用', icon: '🏛️', desc: '精灵图鉴 23213 / 23222 / 23228',
      about: '精灵图鉴（殿堂）数据读取。',
      actions: [
        { n: '读取图鉴', f: function () {
          var r = call(23213); if (r.err) return E(r.err);
          return kv([['字节数', r.b.length], ['首字节', r.b[0]]]);
        } },
        { n: '限时图鉴', f: function () {
          var r = call(23222); if (r.err) return E(r.err);
          return kv([['字节数', r.b.length]]);
        } },
        { n: '限时奖励', f: function () {
          var r = call(23228); if (r.err) return E(r.err);
          return kv([['字节数', r.b.length]]);
        } }
      ]
    },
    {
      id: 'gacha', name: '批量扭蛋', cat: '通用', icon: '🎰', desc: '召唤商店 12020 / 12003',
      about: '召唤商店：卡池 24001 精灵 / 24002 装备 / 24100 神装。十连抽用 12003 (draw_type=2，消耗钻石)。',
      fields: [{ k: 'pool', t: '卡池（24001/24002/24100）', def: '24001' }, { k: 'n', t: '抽几次', def: '1' }],
      actions: [
        { n: '读取商店', f: function () {
          var r = call(12020); if (r.err) return E(r.err);
          var b = r.b, html = '';
          for (var i = 0; i < 3; i++) html += '<div class="sheet-about">商店' + (i + 1) + ' 刷新：' +
            rU32(b, i * 12) + ' / ' + rU32(b, i * 12 + 4) + ' / ' + rU32(b, i * 12 + 8) + '</div>';
          return html;
        } },
        { n: '十连抽', f: function (v) {
          var pool = parseInt(v.pool, 10) || 24001, times = Math.min(20, Math.max(1, parseInt(v.n, 10) || 1));
          var lines = [], ok = 0;
          for (var k = 0; k < times; k++) {
            var r = call(12003, H.u32(pool) + H.u8(2), 12000);
            if (r.err) { lines.push('第' + (k + 1) + '次失败：' + r.err); break; }
            var b = r.b, code = b[0];
            if (code !== 1) { lines.push('第' + (k + 1) + '次返回码 ' + code + '，停止'); break; }
            ok++;
            var n = rU16(b, 1), got = [];
            for (var i = 0; i < n && 3 + i * 5 + 5 <= b.length; i++) {
              var o = 3 + i * 5, vv = rU32(b, o + 1);
              got.push('物品' + (vv >>> 16) + '×' + (vv & 0xffff));
            }
            lines.push('第' + (k + 1) + '次：' + got.join(' '));
          }
          return kv([['成功', ok + ' 次']]) + note(lines.join('\n') || '无');
        } }
      ]
    },
    {
      id: 'sweep', name: '一键扫荡', cat: '通用', icon: '⚔️', desc: '一键扫荡 16312',
      about: '战役一键扫荡（服务端 163xx 模块可能没开，返回超时属正常）。',
      actions: [
        { n: '扫荡', f: function () {
          var r = call(16312, '', 6000); if (r.err) return E(r.err);
          return kv([['字节', r.b.length], ['首字节', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'ditto', name: '百变怪转换', cat: '通用', icon: '🔄', desc: '百变怪转换 18407',
      about: '把一只百变怪转换成指定精灵（18407：精灵 uid + 目标精灵 id）。',
      fields: [{ k: 'target', t: '目标精灵 id', def: '7001' }],
      actions: [
        { n: '转换', f: function (v) {
          var e = needUid(); if (e) return e;
          var target = parseInt(v.target, 10) || 0;
          var r = call(18407, H.u64(uidNum()) + H.u32(target)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]) + note('1 = 成功');
        } }
      ]
    }
    ,
    {
      id: 'crystal', name: '一键晶体', cat: '粉宠', icon: '💎', desc: '晶体 21306 / 21301 / 21303',
      about: '读取精灵的 6 类晶体（品质/等级/经验）。「逐项升级」会按 1→N 对每类晶体发升级请求，遇失败即停。',
      actions: [
        { n: '读取晶体', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(21306, H.u64(uidNum())); if (r.err) return E(r.err);
          var b = r.b;
          if (b.length < 12) return kv([['返回码', b[0]]]) + note('没有晶体数据');
          var n = rU16(b, 10), html = kv([['返回码', b[0]], ['晶体种类', n]]), o = 12;
          for (var i = 0; i < n && o + 20 <= b.length; i++, o += 20) {
            html += bar('类型 ' + b[o] + ' · 品质 ' + b[o + 1] + ' · 等级 ' + rU16(b, o + 2), rU16(b, o + 2), 10);
          }
          return html;
        } },
        { n: '逐项升级', f: function () {
          var e = needUid(); if (e) return e;
          var lines = [], cnt = 0;
          for (var t = 1; t <= 12; t++) {
            var r = call(21301, H.u8(t) + H.u64(0) + H.u64(uidNum()));
            if (r.err) { lines.push('类型' + t + ': ' + r.err); break; }
            lines.push('类型' + t + ': 返回码 ' + r.b[0]);
            if (r.b[0] === 0) cnt++; else break;
          }
          return note(lines.join('\n'));
        } }
      ]
    },
    {
      id: 'qualification', name: '资质升级', cat: '粉宠', icon: '📊', desc: '资质 10498 / 10496',
      about: '读取资质升级预览；10496 需要主宠 / 副宠两只精灵的 UID。',
      fields: [{ k: 'sub', t: '副宠 UID', def: '' }],
      actions: [
        { n: '读取预览', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(10498, H.u64(uidNum())); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['精灵 uid', String(rU64(b, 0))], ['数值', b.length >= 10 ? rU16(b, 8) : '—']]);
        } },
        { n: '升级（主+副）', f: function (v) {
          var e = needUid(); if (e) return e;
          var sub = v.sub ? (parseInt(v.sub, 0) || 0) : 0;
          if (!sub) return E('请填写副宠 UID');
          var r = call(10496, H.u64(uidNum()) + H.u64(sub) + H.u32(0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'infinite', name: '无限进化', cat: '粉宠', icon: '♾️', desc: '无限进化 13811 / 13816 / 13813',
      about: '读取无限进化属性（10 条），可预览 / 尝试进化。',
      actions: [
        { n: '读取进化', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(13811, H.u64(uidNum())); if (r.err) return E(r.err);
          var b = r.b, n = rU16(b, 8), html = kv([['属性条数', n]]), o = 10, max = 0, vals = [];
          for (var i = 0; i < n && o + 17 <= b.length; i++, o += 17) { var vv = Number(rU64(b, o + 9)); vals.push([b[o], vv]); if (vv > max) max = vv; }
          vals.forEach(function (x) { html += bar('属性 ' + x[0], x[1], max); });
          return html;
        } },
        { n: '预览', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(13816, H.u64(uidNum()) + H.u16(0) + H.u16(0) + H.u64(0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]], ['字节', r.b.length]]);
        } },
        { n: '进化', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(13813, H.u64(uidNum()) + H.u16(0) + H.u16(0) + H.u64(0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b.length > 8 ? r.b[8] : r.b[0]]]);
        } }
      ]
    },
    {
      id: 'awake', name: '刷觉醒', cat: '粉宠', icon: '✨', desc: '觉醒 20601 / 20603 / 20605 / 20608',
      about: '觉醒阶段 1~5：先「觉醒」解锁，再「刷新 10 连」出候选技能，命中目标用「置换」，不中「取消暂存」。',
      fields: [{ k: 'stage', t: '觉醒阶段 (1-5)', def: '1' }],
      actions: [
        { n: '觉醒', f: function (v) {
          var e = needUid(); if (e) return e;
          var stage = parseInt(v.stage, 10) || 1;
          var r = call(20601, H.u64(uidNum()) + H.u8(stage)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]], ['阶段', r.b.length >= 14 ? r.b[13] : stage]]);
        } },
        { n: '刷新 10 连', f: function (v) {
          var e = needUid(); if (e) return e;
          var stage = parseInt(v.stage, 10) || 1;
          var r = call(20603, H.u64(uidNum()) + H.u8(stage) + H.u8(10)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]], ['字节', r.b.length]]);
        } },
        { n: '取消暂存', f: function (v) {
          var e = needUid(); if (e) return e;
          var stage = parseInt(v.stage, 10) || 1;
          var r = call(20608, H.u64(uidNum()) + H.u8(stage)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'zcrystal', name: '纯晶洗练', cat: '粉宠', icon: '🔷', desc: '纯晶洗练 10690 / 10692 / 10693',
      about: '纯晶洗练：查看当前洗练属性、发 10 连洗练（10692，消耗 50 洗炼石）、确认（10693）。',
      actions: [
        { n: '查看洗练', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(10690, H.u64(uidNum())); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]], ['字节', r.b.length]]);
        } },
        { n: '洗练 10 连', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(10692, H.u64(uidNum()) + H.u8(0) + H.u8(10)); if (r.err) return E(r.err);
          return kv([['返回码', r.b.length ? r.b[0] : '无']]);
        } },
        { n: '确认', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(10693, H.u64(uidNum()) + H.u8(0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'talent', name: '一键天赋', cat: '粉宠', icon: '🧠', desc: '天赋 14601 / 14604',
      about: '读取天赋（109 项）与已学数量，可对指定天赋 id 发学习请求（14604）。',
      fields: [{ k: 'tid', t: '天赋 id', def: '12001' }],
      actions: [
        { n: '读取天赋', f: function () {
          var r = call(14601); if (r.err) return E(r.err);
          var b = r.b, n = rU16(b, 0), cnt = 0, o = 2;
          for (var i = 0; i < n && o + 8 <= b.length; i++, o += 8) if (rU32(b, o + 4) > 0) cnt++;
          return kv([['天赋数', n], ['已学', cnt]]) + bar('已学天赋', cnt, n);
        } },
        { n: '学习天赋', f: function (v) {
          var r = call(14604, H.u32(parseInt(v.tid, 10) || 0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'training', name: '暗金特训', cat: '粉宠', icon: '🏋️', desc: '暗金特训 23501',
      about: '读取暗金特训信息（7 个训练营 × 6 条）。',
      actions: [
        { n: '读取特训', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(23501, H.u64(uidNum())); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['精灵 uid', String(rU64(b, 0))], ['训练营', rU16(b, 8)], ['字节', b.length]]);
        } }
      ]
    },
    {
      id: 'coord', name: '协调训练', cat: '粉宠', icon: '🎯', desc: '协调训练 21720 / 21722',
      about: '读取协调训练（57 个可训练精灵）。',
      actions: [
        { n: '读取训练', f: function () {
          var r = call(21720); if (r.err) return E(r.err);
          return kv([['可训练精灵', rU16(r.b, 0)], ['字节', r.b.length]]);
        } }
      ]
    },
    {
      id: 'pink', name: '粉宠装备', cat: '粉宠', icon: '🛡️', desc: '粉宠装备 10678',
      about: '粉宠装备升星（10678：精灵 uid + 装备 uid + u16 + u32）。',
      actions: [
        { n: '试升星', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(10678, H.u64(uidNum()) + H.u64(0) + H.u16(0) + H.u32(0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'soul', name: '神装洗灵', cat: '神宠', icon: '🔮', desc: '神装洗灵 18725',
      about: '神装洗灵（18725：精灵 uid + u16 槽位）。',
      fields: [{ k: 'slot', t: '槽位', def: '0' }],
      actions: [
        { n: '洗灵', f: function (v) {
          var e = needUid(); if (e) return e;
          var slot = parseInt(v.slot, 10) || 0;
          var r = call(18725, H.u64(uidNum()) + H.u16(slot)); if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    },
    {
      id: 'dynamax', name: '神宠极巨化', cat: '神宠', icon: '💥', desc: '神宠 18605 / 18631',
      about: '读取神宠属性；给神宠投极巨化经验（18631：uid + 两个 u16）。',
      fields: [{ k: 'a', t: '参数1', def: '0' }, { k: 'b', t: '参数2', def: '0' }],
      actions: [
        { n: '读取属性', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(18605, H.u64(uidNum()) + H.u8(0)); if (r.err) return E(r.err);
          return kv([['字节', r.b.length], ['首字节', r.b[0]]]);
        } },
        { n: '投经验', f: function (v) {
          var e = needUid(); if (e) return e;
          var r = call(18631, H.u64(uidNum()) + H.u16(parseInt(v.a, 10) || 0) + H.u16(parseInt(v.b, 10) || 0));
          if (r.err) return E(r.err);
          return kv([['返回码', r.b[0]]]);
        } }
      ]
    }
  ];

  // ---------------- 界面 ----------------
  var curFeature = null, running = false;

  function renderGrid() {
    var g = $('featureGrid');
    if (curCat === '日志') { g.hidden = true; $('logPane').hidden = false; return; }
    g.hidden = false; $('logPane').hidden = true;
    var list = FEATURES.filter(function (f) { return f.cat === curCat; });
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
    var f = null;
    for (var i = 0; i < FEATURES.length; i++) if (FEATURES[i].id === id) f = FEATURES[i];
    if (!f) return;
    curFeature = f;
    $('sheetIco').textContent = f.icon;
    $('sheetName').textContent = f.name;
    $('sheetDesc').textContent = f.desc || '';
    $('sheetAbout').textContent = f.about || '';
    $('sheetFields').innerHTML = (f.fields || []).map(function (fd) {
      var dv = fd.def === '@uid' ? (cfgGet('uid') || '') : (fd.def || '');
      return '<label>' + esc(fd.t) + '<input data-fk="' + fd.k + '" value="' + esc(dv) + '"></label>';
    }).join('');
    $('sheetBody').innerHTML = '<div class="sheet-actions">' + f.actions.map(function (a, i) {
      return '<button class="btn primary" data-act="' + i + '">' + esc(a.n) + '</button>';
    }).join('') + '</div>';
    $('sheetOut').innerHTML = '';
    Array.prototype.forEach.call($('sheetBody').querySelectorAll('[data-act]'), function (b) {
      b.onclick = function () { runAction(f, parseInt(b.getAttribute('data-act'), 10)); };
    });
    $('sheet').hidden = false; $('sheetMask').hidden = false;
    document.body.classList.add('locked');
    $('sheet').scrollTop = 0;
  }
  function closeSheet() {
    $('sheet').hidden = true; $('sheetMask').hidden = true;
    document.body.classList.remove('locked');
    curFeature = null;
  }

  function runAction(f, idx) {
    if (running) return;
    var a = f.actions[idx];
    var v = { uid: uidNum() };
    Array.prototype.forEach.call($('sheetFields').querySelectorAll('input[data-fk]'), function (el) {
      v[el.getAttribute('data-fk')] = (el.value || '').trim();
    });
    running = true;
    var btns = $('sheetBody').querySelectorAll('button');
    Array.prototype.forEach.call(btns, function (b) { b.disabled = true; });
    $('sheetOut').innerHTML = '<div style="color:var(--sub)">执行中…</div>';
    setTimeout(function () {
      try {
        var html = a.f(v);
        $('sheetOut').innerHTML = html || '';
        doneSet[f.id] = true; runCount++; $('stRun').textContent = runCount;
        log('已执行：' + f.name + ' · ' + a.n, 'ok');
      } catch (e) {
        $('sheetOut').innerHTML = E('执行异常：' + (e && e.message ? e.message : e));
        log(f.name + ' · ' + a.n + ' 异常：' + e, 'err');
      }
      running = false;
      Array.prototype.forEach.call(btns, function (b) { b.disabled = false; });
      renderGrid();
    }, 20);
  }

  // ---------------- 启动 ----------------
  function boot() {
    fillInputs();
    CFG_KEYS.forEach(function (k) {
      $(k).addEventListener('change', function () {
        cfgSet(k, ($(k).value || '').trim());
        if (k === 'uid') $('stUid').textContent = uidNum() ? ('0x' + uidNum().toString(16)) : '未设置';
      });
    });
    $('btnLogin').onclick = doLogin;
    $('btnLogout').onclick = doLogout;
    $('btnPickPet').onclick = openPetPicker;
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
    log('就绪：填账号 → 登录 → 选功能卡片 → 点按钮执行', 'sys');
    setInterval(function () { if (connected) { try { bridge.heartbeat(); } catch (e) {} } }, 20000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
