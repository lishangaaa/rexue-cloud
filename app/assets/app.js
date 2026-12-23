/* 精灵王助手 · 前端（WebView）：连接游戏 + UU 20 项功能面板 */
(function () {
  'use strict';

  var $ = function (id) { return document.getElementById(id); };
  var CFG_KEYS = ['acc', 'pwd', 'devid', 'qdevid', 'host', 'httpPort', 'gamePort', 'serverId', 'uid'];
  var DEFAULTS = { host: '110.42.5.38', httpPort: '12380', gamePort: '9001', serverId: '1' };

  var connected = false, busy = false, runCount = 0, logs = [], doneSet = {}, curCat = '通用', gestureGuardUntil = 0;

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
    $('logCount').textContent = '日志 ' + logs.length + ' 条';
    if (!$('logPane').hidden) renderLogs();   // 不在日志页时只记不动 DOM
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
      // 防止「点登录」的同一个点击落到刚渲染出来的卡片上（用时间戳判断，不屏蔽整个面板）
      gestureGuardUntil = Date.now() + 700;
      log('登录成功 ' + r.slice(3), 'sys');
      loadRole();
      autoPet();
      renderGrid();
    }, 30);
  }
  function doLogout() {
    if (kb.run) { kb.run = false; log('自动飞机：已停止（断开连接）', 'sys'); }
    if (cq.run) { cq.run = false; }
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
    myRoleId = rid;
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
    if (Date.now() < gestureGuardUntil) return;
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
    sheetOpenedAt = Date.now();
    Array.prototype.forEach.call($('sheetBody').querySelectorAll('.petitem'), function (b) {
      b.onclick = function () {
        if (Date.now() - sheetOpenedAt < 250) return;
        setPet(b.getAttribute('data-uid'));
        log('已选择精灵 #' + ' uid=0x' + BigInt(b.getAttribute('data-uid')).toString(16), 'sys');
        closeSheet();
      };
    });
    $('sheet').hidden = false; $('sheetMask').hidden = false;
    document.body.classList.add('locked');
    $('sheet').scrollTop = 0;
  }

  // ---------------- 卡洛斯自动飞机（148xx 推送解析 + 自动循环） ----------------
  var myRoleId = 0;
  var kb = { run: false, players: {}, mines: {}, self: null, lastAtk: 0, lastMov: 0, lastSelf: 0, nAtk: 0, nPush: 0,
             lastBeat: 0, warSig: '', warLogAt: 0, reloginSeen: 0, lastRoleTry: 0, skip: {},
             needSign: false, lastSign: 0 };

  function Kb(b) { this.b = b; this.i = 0; }
  Kb.prototype.u8 = function () { return this.b[this.i++]; };
  Kb.prototype.u16 = function () { var v = (this.b[this.i] << 8) | this.b[this.i + 1]; this.i += 2; return v; };
  Kb.prototype.u32 = function () { var b = this.b, i = this.i; this.i += 4; return ((b[i] << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]) >>> 0; };
  Kb.prototype.skip = function (n) { this.i += n; };
  Kb.prototype.str = function () { var n = this.u16(); var s = ''; try { s = new TextDecoder().decode(this.b.slice(this.i, this.i + n)); } catch (e) {} this.i += n; return s; };

  function kPart(r) {
    var p = {};
    p.start_x = r.u16(); p.start_y = r.u16(); p.end_x = r.u16(); p.end_y = r.u16();
    p.fly = r.u8(); p.type = r.u8(); p.target = r.u8(); p.blood = r.u8();
    p.reborn_sec = r.u32(); p.name = r.str(); p.start_sec = r.u32();
    r.skip(16); p.level = r.u16(); p.speed = r.u16();
    var n = r.u16(); for (var k = 0; k < n; k++) { r.u32(); r.u32(); }
    return p;
  }
  function kPlayer(r) { var p = { role_id: r.u32(), server_id: r.u32() }; var q = kPart(r); for (var k in q) p[k] = q[k]; return p; }
  function kMine(r, withTarg) {
    var m = {};
    if (withTarg) m.targ = r.u8();
    m.owner = r.u8(); m.attacker = r.u8(); m.defender = r.u8();
    m.gas = r.u32(); m.now_gas = r.u32(); m.a_gas = r.u32(); m.d_gas = r.u32(); m.own_sec = r.u32();
    m.pos_x = r.u16(); m.pos_y = r.u16();
    return m;
  }
  function kBomb(r) {
    var b = {};
    b.server_id = r.u32(); b.role_id = r.u32(); b.skill_pos = r.u8();
    b.start_x = r.u16(); b.start_y = r.u16(); b.start_sec = r.u32(); b.end_sec = r.u32();
    b.target_server = r.u32(); b.target_role = r.u32(); b.owner_type = r.u8();
    return b;
  }
  function kWarUpdate(b) {
    var r = new Kb(b), n = r.u16(), out = [];
    for (var i = 0; i < n; i++) out.push(kPlayer(r));
    return out;
  }
  function kMineList(b, start, m) {
    if (m > 16) return [];
    var total = b.length - start, k = total - 28 * m;
    if (k < 0 || k > m) return [];
    for (var mask = 0; mask < (1 << m); mask++) {
      var pc = 0; for (var q = 0; q < m; q++) if (mask & (1 << q)) pc++;
      if (pc !== k) continue;
      var r = new Kb(b.slice(start, start + total)), out = [], ok = true;
      for (var i = 0; i < m; i++) {
        var mm;
        try {
          var mid = r.u8();
          var targ = ((mask >> i) & 1) ? r.u8() : null;
          mm = { id: mid, targ: targ };
          mm.owner = r.u8(); mm.attacker = r.u8(); mm.defender = r.u8();
          mm.gas = r.u32(); mm.now_gas = r.u32(); mm.a_gas = r.u32(); mm.d_gas = r.u32(); mm.own_sec = r.u32();
          mm.pos_x = r.u16(); mm.pos_y = r.u16();
        } catch (e) { ok = false; break; }
        if (mm.owner > 50 || mm.attacker > 50 || mm.defender > 50) { ok = false; break; }
        out.push(mm);
      }
      if (ok && r.i === total) return out;
    }
    return [];
  }
  function kUpdate(b) {
    var r = new Kb(b), n = r.u16(), ps = [];
    for (var i = 0; i < n; i++) ps.push(kPlayer(r));
    var m = r.u16(), mines = [];
    if (m) mines = kMineList(b, r.i, m);
    return { players: ps, mines: mines };
  }
  function kWarBase(b) {
    var r = new Kb(b), code = r.u8();
    var o = { code: code, mines: [], players: [], bombs: [] };
    if (code !== 0 && code !== 1) return o;
    try {
      o.time = r.u32(); o.coords = [r.u16(), r.u16(), r.u16(), r.u16()];
      var m = r.u16();
      for (var i = 0; i < m; i++) { var mm = kMine(r, true); mm.id = mm.targ; o.mines.push(mm); }
      var n = r.u16();
      for (var j = 0; j < n; j++) o.players.push(kPlayer(r));
      var nb = r.u16();
      for (var t = 0; t < nb; t++) o.bombs.push(kBomb(r));
    } catch (e) {}
    return o;
  }
  function kSelf(b) {
    var r = new Kb(b), me = kPlayer(r), n = r.u16();
    me.skills = [];
    for (var i = 0; i < n; i++) me.skills.push({ pos: r.u8(), skill_id: r.u16(), use_time: r.u32(), cd: r.u16() });
    return me;
  }
  function kKey(p) { return p.role_id + ':' + p.server_id; }

  function krOnPush(proto, b) {
    try {
      if (proto === 14817 || proto === 14828) {
        var d = proto === 14817 ? { players: kWarUpdate(b), mines: [] } : kUpdate(b);
        for (var i = 0; i < d.players.length; i++) {
          var pl = d.players[i];
          kb.players[kKey(pl)] = pl;
          if (pl.role_id === myRoleId) kb.self = pl;
        }
        for (var j = 0; j < d.mines.length; j++) kb.mines[d.mines[j].id] = d.mines[j];
        var desc = d.players.map(function (pp) {
          return (pp.role_id === myRoleId ? '★' : '') + (pp.name || '?') + ' 血' + pp.blood +
            ' 坐标(' + pp.start_x + ',' + pp.start_y + ') 型' + pp.type + ' 飞' + pp.fly;
        }).join('｜');
        var sig = d.players.length + '|' + d.mines.length + '|' + desc;
        if (sig !== kb.warSig || Date.now() - kb.warLogAt > 15000) {
          kb.warSig = sig; kb.warLogAt = Date.now();
          log('战场更新：玩家 ' + d.players.length + ' 个' + (proto === 14828 ? '，矿点 ' + d.mines.length + ' 个' : '') +
              (desc ? '：' + desc : ''));
        }
      } else if (proto === 14816) {
        var w = kWarBase(b);
        for (var a = 0; a < w.players.length; a++) { kb.players[kKey(w.players[a])] = w.players[a]; if (w.players[a].role_id === myRoleId) kb.self = w.players[a]; }
        for (var c = 0; c < w.mines.length; c++) kb.mines[w.mines[c].id] = w.mines[c];
        log('战场基础信息：矿点 ' + w.mines.length + ' 个，玩家 ' + w.players.length + ' 个，导弹 ' + w.bombs.length + ' 枚');
      } else if (proto === 14821) {
        var me = kSelf(b);
        if (me.role_id === myRoleId) kb.self = me;
      } else if (proto === 14810) {
        var kn = new Kb(b);
        log('战斗播报：' + kn.u32() + '(' + kn.u32() + ') ↔ ' + kn.u32() + '(' + kn.u32() + ') 结果 ' + kn.u8());
      } else if (proto === 14823) {
        log('移动结果：返回码 ' + (b.length ? b[0] : '?'));
      } else if (proto === 14824 + 1) {
        log('攻击结果：返回码 ' + (b.length ? b[0] : '?'));
      }
    } catch (e) { log('解析推送 ' + proto + ' 失败：' + e, 'err'); }
  }

  function krAct() {
    var me = kb.self;
    if (!me || me.blood <= 0) return;
    var now = Date.now();
    var mx = me.start_x, my = me.start_y, mt = me.type;
    var cands = [];
    for (var k in kb.players) {
      var p = kb.players[k];
      if (p.role_id === me.role_id && p.server_id === me.server_id) continue;
      if (kb.skip[k] && now - kb.skip[k] < 6000) continue;
      if (p.blood > 0 && p.start_x === mx && p.start_y === my && p.type !== mt) cands.push(p);
    }
    if (cands.length) {
      var t = cands[0];
      kb.lastAtk = now; kb.nAtk++;
      var r = call(14824, H.u32(t.role_id) + H.u32(t.server_id) + H.u8(t.target || 0));
      if (r.err) { log('攻击请求失败：' + r.err, 'err'); return; }
      var code = r.b.length ? r.b[0] : -1;
      log('攻击 ' + (t.name || '?') + '(' + t.role_id + ') → ' + (code === 1 ? '成功（击杀）' : '返回码 ' + code));
      if (code === 1) t.blood = 0; else kb.skip[kKey(t)] = now;
      return;
    }
    if (now - kb.lastMov > 8000) {
      var want = null, fallback = null;
      for (var id in kb.mines) {
        var m = kb.mines[id];
        if (m.pos_x === mx && m.pos_y === my) continue;
        if (!fallback) fallback = m;
        if (want) continue;
        for (var kk in kb.players) {
          var pp = kb.players[kk];
          if (pp.blood > 0 && pp.type !== mt && pp.start_x === m.pos_x && pp.start_y === m.pos_y) { want = m; break; }
        }
      }
      if (!want) want = fallback;
      if (want) {
        kb.lastMov = now;
        var r2 = call(14822, H.u8(want.id));
        log('移动到 ' + want.id + ' 号矿点' + (r2.err ? '（' + r2.err + '）' : ''));
      }
    }
  }

  function krPoll(waitMs) {
    var s = bridge.poll(waitMs);
    if (s.indexOf('OK:') !== 0) return null;
    var t = s.slice(3);
    if (!t) return null;
    var k = t.indexOf(':');
    return { proto: parseInt(t.slice(0, k), 10), b: hexBytes(t.slice(k + 1)) };
  }

  function krLoop() {
    if (!kb.run) return;
    try {
      // 掉线重登后：上一场数据作废，重新报名（3 秒最多一次，避免一直失败时空转）
      if (reloginCount !== kb.reloginSeen) {
        kb.reloginSeen = reloginCount;
        kb.players = {}; kb.mines = {}; kb.self = null; kb.warSig = ''; kb.needSign = true;
      }
      if (kb.needSign && connected && Date.now() - kb.lastSign > 3000) {
        kb.needSign = false; kb.lastSign = Date.now();
        log('自动飞机：已重新登录 → 重新报名 14801', 'sys');
        var rs = call(14801);
        if (rs.err) kb.needSign = true;
        else log('报名返回码 ' + (rs.b.length ? rs.b[0] : '?'));
      }
      if (!myRoleId && connected && Date.now() - kb.lastRoleTry > 5000) {
        kb.lastRoleTry = Date.now();
        loadRole();
      }
      var f = krPoll(100);
      if (f) { kb.nPush++; krOnPush(f.proto, f.b); }
      if (!kb.self && Date.now() - kb.lastSelf > 2000 && connected) {
        kb.lastSelf = Date.now();
        var r = call(14820);
        if (!r.err) { var me = kSelf(r.b); if (me.role_id === myRoleId) kb.self = me; }
      }
      if (kb.self && kb.self.blood <= 0 && Date.now() - kb.lastSelf > 5000 && connected) {
        kb.lastSelf = Date.now();
        var rz = call(14820);
        if (!rz.err) { var mz = kSelf(rz.b); if (mz.role_id === myRoleId) kb.self = mz; }
      }
      if (kb.self && kb.self.blood > 0 && Date.now() - kb.lastAtk > 900) krAct();
      if (Date.now() - kb.lastBeat > 10000) {
        kb.lastBeat = Date.now();
        log('自动飞机运行中：推送 ' + kb.nPush + ' 条，攻击 ' + kb.nAtk + ' 次，' +
            (kb.self ? (kb.self.blood > 0 ? '已在战场' : '已阵亡等待复活') : '等待匹配…'));
      }
    } catch (e) { log('自动飞机异常：' + e, 'err'); kb.run = false; }
    if (kb.run) setTimeout(krLoop, 20);
  }

  function krStart() {
    if (kb.run) { log('自动飞机已经在运行'); return; }
    if (!connected) { log('还没连接游戏，先登录再点开始', 'err'); return; }
    if (!myRoleId) loadRole();
    kb.run = true; kb.players = {}; kb.mines = {}; kb.self = null; kb.warSig = ''; kb.skip = {};
    kb.lastAtk = 0; kb.lastMov = 0; kb.lastSelf = 0; kb.lastBeat = 0; kb.nAtk = 0; kb.nPush = 0;
    kb.reloginSeen = reloginCount; kb.needSign = false;
    log('自动飞机：开始 → 报名 14801', 'sys');
    var r = call(14801);
    if (r.err) log('报名失败：' + r.err, 'err');
    else log('报名返回码 ' + (r.b.length ? r.b[0] : '?') + (r.b.length && r.b[0] === 0 ? '（已进队列）' : ''));
    krLoop();
  }
  function krStop() {
    if (!kb.run) return;
    kb.run = false;
    log('自动飞机：已停止（收到推送 ' + kb.nPush + ' 条，攻击 ' + kb.nAtk + ' 次）', 'sys');
  }

  // ---------------- 征服之岛自动（215xx 推送解析 + 自动打/占点） ----------------
  var cq = { run: false, players: {}, centers: {}, bosses: [], me: null,
             nPush: 0, nAtk: 0, nMove: 0, nOcc: 0, lastAtk: 0, lastMove: 0, lastOcc: 0, lastBeat: 0,
             lastReborn: 0, warLogAt: 0, warSig: '', target: 0, skip: {}, reloginSeen: 0,
             needSign: false, lastSign: 0 };

  function cqParseWar(b) {
    var r = new Kb(b), n = r.u16(), ps = [];
    for (var i = 0; i < n; i++) {
      var p = {};
      p.server_id = r.u32(); p.role_id = r.u32(); p.name = r.str();
      p.level = r.u16(); p.fly = r.u8(); r.skip(16);
      p.type = r.u8(); p.blood = r.u8(); p.reborn_sec = r.u32();
      p.x = r.u16(); p.y = r.u16(); p.ex = r.u16(); p.ey = r.u16();
      p.certre = r.u8(); p.start_sec = r.u32(); p.speedadd = r.u16(); r.skip(8);
      p.speed = r.u16(); p.tail = r.u16();
      ps.push(p);
    }
    var m = r.u16(), cs = [];
    for (var j = 0; j < m; j++) {
      var c = {};
      c.id = r.u8(); c.owner = r.u8(); c.att = r.u8(); c.def = r.u8(); c.state = r.u8();
      c.x = r.u16(); c.y = r.u16(); c.own_sec = r.u32();
      cs.push(c);
    }
    var k = r.u16(), bs = [];
    for (var t = 0; t < k; t++) {
      var q = { id: r.u8(), pos: [r.u16(), r.u16(), r.u16(), r.u16(), r.u16(), r.u16()] };
      r.skip(16); q.a = r.u16(); q.b = r.u8();
      bs.push(q);
    }
    return { players: ps, centers: cs, bosses: bs };
  }

  function cqKey(p) { return p.server_id + ':' + p.role_id; }

  function cqOnPush(proto, b) {
    try {
      if (proto === 21528) {
        var d = cqParseWar(b);
        cq.players = {}; cq.centers = {}; cq.bosses = d.bosses; cq.me = null;
        for (var i = 0; i < d.players.length; i++) {
          cq.players[cqKey(d.players[i])] = d.players[i];
          if (d.players[i].role_id === myRoleId) cq.me = d.players[i];
        }
        for (var j = 0; j < d.centers.length; j++) cq.centers[d.centers[j].id] = d.centers[j];
        var mine = 0, foe = 0;
        for (var k in cq.players) {
          if (!cq.me) break;
          if (cq.players[k].blood > 0) { if (cq.players[k].type === cq.me.type) mine++; else foe++; }
        }
        var sig = d.players.length + '|' + mine + '|' + foe + '|' + (cq.me ? cq.me.blood : -1) + '|' + d.centers.length;
        if (sig !== cq.warSig || Date.now() - cq.warLogAt > 15000) {
          cq.warSig = sig; cq.warLogAt = Date.now();
          log('征服之岛战场：玩家 ' + d.players.length + ' 个（我方存活 ' + mine + '，敌方存活 ' + foe + '），据点 ' +
              d.centers.length + ' 个' + (cq.me ? ('，我的血 ' + cq.me.blood) : '（还没找到自己）'));
        }
      } else if (proto === 21509) {
        var v = (b.length >= 2) ? ((b[0] << 8) | b[1]) : -1;
        log('征服之岛：匹配信号（值 ' + v + '）', 'sys');
        if (connected) call(21510);
      } else if (proto === 21511) {
        log('征服之岛：战场基础信息 → 返回码 ' + (b.length ? b[0] : '?'));
      } else if (proto === 21513) {
        log('征服之岛：角色详情 ' + b.length + ' 字节');
      } else if (proto === 21523) {
        log('占点结果：返回码 ' + (b.length ? b[0] : '?'));
      } else if (proto === 21525) {
        log('复活结果：返回码 ' + (b.length ? b[0] : '?'));
      } else if (proto >= 21500 && proto < 21600) {
        log('征服之岛推送 ' + proto + '（' + b.length + ' 字节）' + hexBytes(b).slice(0, 20));
      }
    } catch (e) { log('解析征服之岛推送 ' + proto + ' 失败：' + e, 'err'); }
  }

  function cqAct() {
    var me = cq.me;
    if (!me) return;
    var now = Date.now();
    if (me.blood <= 0) {
      if (now - cq.lastReborn > 6000) {
        cq.lastReborn = now;
        var rr = call(21524);
        log('已阵亡 → 尝试复活 21524 → ' + (rr.err ? rr.err : ('返回码 ' + (rr.b.length ? rr.b[0] : '?'))));
      }
      return;
    }
    // 1) 打最近的敌人（不同阵营、活着）；返回码非 0 的目标跳过 12 秒
    if (now - cq.lastAtk > 1200) {
      var best = null, bd = 1e9;
      for (var k in cq.players) {
        var p = cq.players[k];
        if (p.type === me.type || p.blood <= 0) continue;
        if (p.role_id === me.role_id && p.server_id === me.server_id) continue;
        if (cq.skip[k] && now - cq.skip[k] < 12000) continue;
        var d = Math.abs(p.x - me.x) + Math.abs(p.y - me.y);
        if (d < bd) { bd = d; best = p; }
      }
      if (best) {
        cq.lastAtk = now; cq.nAtk++;
        var r = call(21520, H.u32(best.server_id) + H.u32(best.role_id) + H.u8(best.certre));
        if (r.err) { log('攻击请求失败：' + r.err, 'err'); return; }
        var code = r.b.length ? r.b[0] : -1;
        log('攻击 ' + (best.name || '?') + '(' + best.role_id + ') → 返回码 ' + code);
        if (code !== 0) { cq.skip[cqKey(best)] = now; return; }
        return;
      }
    }
    // 2) 没人可打 → 去占最近的、还不属于己方的据点
    var target = null, td = 1e9;
    for (var id in cq.centers) {
      var c = cq.centers[id];
      if (c.owner === me.type) continue;
      var dd = Math.abs(c.x - me.x) + Math.abs(c.y - me.y);
      if (dd < td) { td = dd; target = c; }
    }
    cq.target = target ? target.id : 0;
    if (!target) return;
    var arrived = td <= 300;
    if (!arrived && now - cq.lastMove > 8000) {
      cq.lastMove = now; cq.nMove++;
      var rm = call(21514, H.u8(target.id));
      var rmt = rm.err ? rm.err : ('返回码 ' + (rm.b.length ? rm.b[0] : '?'));
      log('前往 ' + target.id + ' 号据点（' + rmt + '），距离 ' + td);
    }
    if (arrived && now - cq.lastOcc > 4000) {
      cq.lastOcc = now; cq.nOcc++;
      var ro = call(21522, H.u8(target.id));
      if (ro.err) log('占点请求失败：' + ro.err, 'err');
      else log('占点 ' + target.id + ' 号 → 返回码 ' + (ro.b.length ? ro.b[0] : '?'));
    }
  }

  function cqLoop() {
    if (!cq.run) return;
    try {
      if (reloginCount !== cq.reloginSeen) {
        cq.reloginSeen = reloginCount;
        cq.players = {}; cq.centers = {}; cq.bosses = []; cq.me = null; cq.warSig = ''; cq.needSign = true;
      }
      if (cq.needSign && connected && Date.now() - cq.lastSign > 3000) {
        cq.needSign = false; cq.lastSign = Date.now();
        log('征服之岛：已重新登录 → 重新报名 21501', 'sys');
        var rr0 = call(21501);
        if (rr0.err) cq.needSign = true;
        else log('报名返回码 ' + (rr0.b.length ? rr0.b[0] : '?'));
      }
      var f = krPoll(100);
      if (f) { cq.nPush++; cqOnPush(f.proto, f.b); }
      if (cq.me && Date.now() - cq.lastAtk > 500) cqAct();
      if (Date.now() - cq.lastBeat > 10000) {
        cq.lastBeat = Date.now();
        log('征服之岛运行中：推送 ' + cq.nPush + ' 条，攻击 ' + cq.nAtk + ' 次，移动 ' + cq.nMove + ' 次，占点 ' + cq.nOcc + ' 次' +
            (cq.me ? ('，我的血 ' + cq.me.blood) : '，等待进入战场…'));
      }
    } catch (e) { log('征服之岛异常：' + e, 'err'); cq.run = false; }
    if (cq.run) setTimeout(cqLoop, 20);
  }

  function cqStart() {
    if (cq.run) { log('征服之岛自动已经在运行'); return; }
    if (!connected) { log('还没连接游戏，先登录再点开始', 'err'); return; }
    cq.run = true; cq.players = {}; cq.centers = {}; cq.bosses = []; cq.me = null;
    cq.nPush = 0; cq.nAtk = 0; cq.nMove = 0; cq.nOcc = 0; cq.reloginSeen = reloginCount;
    cq.lastAtk = 0; cq.lastMove = 0; cq.lastOcc = 0; cq.lastBeat = 0; cq.skip = {};
    log('征服之岛：开始 → 报名 21501', 'sys');
    var r = call(21501);
    if (!r.err) {
      var t = '报名返回码 ' + (r.b.length ? r.b[0] : '?');
      if (r.b.length >= 5) t += '，剩余次数 ' + rU32(r.b, 1);
      log(t);
    }
    cqLoop();
  }
  function cqStop() {
    if (!cq.run) return;
    cq.run = false;
    log('征服之岛：已停止（推送 ' + cq.nPush + ' 条，攻击 ' + cq.nAtk + ' 次）', 'sys');
  }

  var reloginCount = 0;
  function tryRelogin() {
    var r = bridge.login($('acc').value.trim(), $('pwd').value.trim(), $('devid').value.trim(),
      $('qdevid').value.trim(), $('host').value.trim(), parseInt($('httpPort').value || '12380', 10),
      parseInt($('gamePort').value || '9001', 10), parseInt($('serverId').value || '1', 10));
    if (r.indexOf('OK:') === 0) { reloginCount++; log('自动重连成功', 'sys'); return true; }
    return false;
  }

  // ---------------- 协议调用 ----------------
  function call(proto, argsHex, timeout) {
    if (!connected) return { err: '未连接' };
    var r = bridge.call(proto, argsHex || '', timeout || 8000);
    if (r.indexOf('OK:') === 0) return { b: hexBytes(r.slice(3)) };
    // 任何失败（超时 / 断线 / 帧异常）都当断线处理：重连一次再重试
    log('请求 ' + proto + ' 失败（' + r.replace(/^ERR:/, '') + '），自动重连…', 'sys');
    if (tryRelogin()) {
      r = bridge.call(proto, argsHex || '', timeout || 8000);
      if (r.indexOf('OK:') === 0) return { b: hexBytes(r.slice(3)) };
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
      about: '卡洛斯战场：「开始自动」= 报名 → 监听推送 → 同点位打敌人（不同阵营）→ 同点没人就换岛（优先挑有敌人的矿点）。掉线会自动重连并重新报名。全程日志在「日志」页；「停止自动」可随时停。',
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
        } },
        { n: '开始自动', f: function () {
          krStart();
          return note('自动飞机已启动：报名 → 监听推送 → 同点位打敌人 / 没敌人就换岛。看「日志」页的实时输出；点「停止自动」结束。');
        } },
        { n: '停止自动', f: function () {
          krStop();
          return note('已停止自动飞机（推送 ' + kb.nPush + ' 条，攻击 ' + kb.nAtk + ' 次）');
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
        } },
        { n: '一键升级', f: function () {
          var r = call(24001); if (r.err) return E(r.err);
          var b = r.b, o = 0, n1 = rU16(b, o); o += 2;
          for (var i = 0; i < n1; i++) o += 2;
          var n2 = rU16(b, o); o += 2;
          var skUp = 0, ttUp = 0, skMax = 0, ttMax = 0, skFail = 0, ttFail = 0, stop = '';
          for (var si = 0; si < n1 && !stop; si++) {
            for (var k = 0; k < 12; k++) {
              var a = call(24003, H.u8(si));
              if (a.err) { stop = '技能升级出错：' + a.err; break; }
              var c = a.b.length ? a.b[0] : -1;
              if (c === 0) { skUp++; continue; }
              if (c === 1) skMax++; else skFail++;
              break;
            }
          }
          for (var ti = 0; ti < n2 && !stop; ti++) {
            for (var k2 = 0; k2 < 12; k2++) {
              var t = call(24005, H.u8(ti));
              if (t.err) { stop = '图腾升级出错：' + t.err; break; }
              var c2 = t.b.length ? t.b[0] : -1;
              if (c2 === 0) { ttUp++; continue; }
              if (c2 === 1) ttMax++; else ttFail++;
              break;
            }
          }
          var txt = kv([['技能升级', skUp + ' 次'], ['技能上限', skMax + ' 个'], ['技能失败', skFail + ' 个'],
            ['图腾升级', ttUp + ' 次'], ['图腾上限', ttMax + ' 个'], ['图腾失败', ttFail + ' 个']]);
          log('秘闻一键升级：技能 +' + skUp + '，图腾 +' + ttUp + (stop ? '（' + stop + '）' : ''));
          return txt + (stop ? note(stop) : note('升级次数为 0 一般是材料/碎片不足。'));
        } }
      ]
    },
    {
      id: 'mini', name: '迷你伙伴进阶', cat: '通用', icon: '🤝', desc: '迷你伙伴 23316',
      about: '读取当前精灵的迷你伙伴状态；进阶 = 23317(精灵uid, 下标, 道具uid, 个数)，突破 = 23319(精灵uid)。',
      fields: [
        { k: 'idx', t: '伙伴下标（从 0 开始）', def: '0' },
        { k: 'item', t: '道具 uid（进阶用）', def: '0' },
        { k: 'cnt', t: '道具个数', def: '1' }
      ],
      actions: [
        { n: '读取伙伴', f: function (v) {
          var e = needUid(); if (e) return e;
          var r = call(23316, H.u64(uidNum()) + H.u8(parseInt(v.idx, 10) || 0)); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['精灵 uid', String(rU64(b, 0))], ['伙伴 uid', String(rU64(b, 9))],
            ['值1', rU16(b, 17)], ['值2', rU16(b, 19)], ['值3', rU16(b, 21)]]);
        } },
        { n: '进阶一次', f: function (v) {
          var e = needUid(); if (e) return e;
          var args = H.u64(uidNum()) + H.u8(parseInt(v.idx, 10) || 0) +
            H.u64(parseInt(v.item, 10) || 0) + H.u8(parseInt(v.cnt, 10) || 1);
          var r = call(23317, args); if (r.err) return E(r.err);
          return kv([['返回码', r.b.length ? r.b[0] : '?']]) + note(r.b.length ? hexBytes(r.b).slice(0, 16) : '');
        } },
        { n: '一键进阶', f: function (v) {
          var e = needUid(); if (e) return e;
          var idx = parseInt(v.idx, 10) || 0, item = parseInt(v.item, 10) || 0, cnt = parseInt(v.cnt, 10) || 1;
          var ok = 0, last = -1, stop = '';
          for (var k = 0; k < 20; k++) {
            var r = call(23317, H.u64(uidNum()) + H.u8(idx) + H.u64(item) + H.u8(cnt));
            if (r.err) { stop = '出错：' + r.err; break; }
            last = r.b.length ? r.b[0] : -1;
            if (last === 0) { ok++; continue; }
            break;
          }
          log('迷你伙伴一键进阶：成功 ' + ok + ' 次，最后返回码 ' + last);
          return kv([['成功次数', ok], ['最后返回码', last]]) + (stop ? note(stop) : '');
        } },
        { n: '突破', f: function () {
          var e = needUid(); if (e) return e;
          var r = call(23319, H.u64(uidNum())); if (r.err) return E(r.err);
          return kv([['返回码', r.b.length ? r.b[0] : '?']]);
        } },
        { n: '解锁', f: function (v) {
          var r = call(23321, H.u8(parseInt(v.idx, 10) || 0)); if (r.err) return E(r.err);
          return kv([['返回码', r.b.length ? r.b[0] : '?']]);
        } }
      ]
    },
    {
      id: 'conquest', name: '海洋占点', cat: '通用', icon: '🏝️', desc: '征服之岛 21505 / 21501',
      about: '征服之岛：查看次数/胜利气体、报名取消报名；「开始自动」= 报名 → 收 21528 战场推送 → 打不同阵营的人 → 没人打就去占最近的不属于己方的据点（1~7 号）。',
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
        } },
        { n: '开始自动', f: function () {
          cqStart();
          return note('征服之岛自动已启动：报名 21501 → 收战场推送 21528 → 打不同阵营的人 / 去占据点。日志在「日志」页。');
        } },
        { n: '停止自动', f: function () {
          cqStop();
          return note('已停止征服之岛自动（推送 ' + cq.nPush + ' 条，攻击 ' + cq.nAtk + ' 次，移动 ' + cq.nMove + ' 次）');
        } }
      ]
    },
    {
      id: 'tower', name: '一键闯关', cat: '通用', icon: '🗼', desc: '无尽塔 23602 / 23617',
      about: '无尽塔：发起挑战（23617 返回战斗数据包），「循环挑战」会连续挑战直到返回的不是战斗数据或出错。',
      fields: [{ k: 'n', t: '最多挑战次数', def: '5' }],
      actions: [
        { n: '读取时间', f: function () {
          var r = call(23602); if (r.err) return E(r.err);
          var b = r.b;
          return kv([['开始', rU32(b, 0)], ['结束', rU32(b, 4)], ['展示', rU32(b, 8)]]);
        } },
        { n: '发起挑战', f: function () {
          var r = call(23617, '', 15000); if (r.err) return E(r.err);
          return kv([['返回字节', r.b.length]]) + note(r.b.length < 64 ? '返回很短，通常是失败返回码：' + hexBytes(r.b).slice(0, 32) : '拿到战斗数据包');
        } },
        { n: '循环挑战', f: function (v) {
          var n = parseInt(v.n, 10) || 5;
          if (n > 30) n = 30;
          var ok = 0, stop = '';
          for (var i = 0; i < n; i++) {
            var r = call(23617, '', 15000);
            if (r.err) { stop = '第 ' + (i + 1) + ' 次出错：' + r.err; break; }
            if (r.b.length < 64) { stop = '第 ' + (i + 1) + ' 次返回很短：' + hexBytes(r.b).slice(0, 32); break; }
            ok++;
            log('无尽塔挑战 #' + (i + 1) + ' 成功（返回 ' + r.b.length + ' 字节）');
          }
          log('无尽塔循环挑战结束：成功 ' + ok + ' 次' + (stop ? '，' + stop : ''));
          return kv([['成功次数', ok]]) + (stop ? note(stop) : note('全部挑战完成'));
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
  var curFeature = null, running = false, sheetOpenedAt = 0;

  function renderGrid() {
    var g = $('featureGrid');
    if (curCat === '日志') { g.hidden = true; $('logPane').hidden = false; renderLogs(); return; }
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
    if (Date.now() < gestureGuardUntil) return;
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
    sheetOpenedAt = Date.now();
  }
  function closeSheet() {
    $('sheet').hidden = true; $('sheetMask').hidden = true;
    document.body.classList.remove('locked');
    curFeature = null;
  }

  function runAction(f, idx) {
    if (running) return;
    if (Date.now() - sheetOpenedAt < 250) return;   // 防止打开面板的同一次点击直接触发按钮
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
        if (Date.now() < gestureGuardUntil) return;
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
