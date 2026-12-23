// webscripts 离线冒烟测试：用 probe_results/merged.json 里的真实响应 mock api.call，
// 验证脚本逻辑 + 返回码文案是否正确（不连服务器）。
// 用法: node tools/test_webscripts.js
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const probe = JSON.parse(fs.readFileSync(path.join(ROOT, 'probe_results/merged.json'), 'utf8'));
const codeTexts = JSON.parse(fs.readFileSync(path.join(ROOT, 'webscripts/code_text.json'), 'utf8'));
const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, 'webscripts/manifest.json'), 'utf8'));
const protos = JSON.parse(fs.readFileSync(path.join(ROOT, 'webscripts/protos.json'), 'utf8'));

const byProto = {};
for (const r of probe.results) {
  if (r.result === 'ok' && r.hex) byProto[String(r.proto)] = r.hex;
}

function bytesFromHex(hex) {
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) out[i] = parseInt(hex.substr(i * 2, 2), 16);
  return out;
}
function codeResult(proto, code) {
  const OK = { '14801': [0], '21211': [1, 2] };
  const okCodes = OK[String(proto)];
  const ent = codeTexts[String(proto)];
  const ok = okCodes ? okCodes.indexOf(code) >= 0
    : (ent && (ent.ok === 0 || ent.ok === 1) ? code === ent.ok : code === 1);
  let text = null;
  const m = ent && ent.code;
  if (m) {
    if (m[String(code)] !== undefined) text = m[String(code)];
    else if (!ok && m['other'] !== undefined) text = m['other'];
  }
  if (!text) text = ok ? '成功' : ('返回码 ' + code);
  if (typeof text === 'string') text = text.replace(/%d|%s/g, String(code));
  return { ok, text };
}

async function runOne(s) {
  const logs = [];
  const api = {
    log: (m) => logs.push('[log] ' + m),
    ok: (m) => logs.push('[OK ] ' + m),
    err: (m) => logs.push('[ERR] ' + m),
    sleep: () => Promise.resolve(),
    proto: (name) => (protos[name] ? protos[name] : 0),
    call: (proto) => {
      const hex = byProto[String(proto)];
      if (hex === undefined) return { ok: false, err: 'mock: 无该协议 ok 响应' };
      return { ok: true, hex };
    },
    bytes: bytesFromHex,
    uid: () => 0x1234567,
    result: (proto, code) => codeResult(proto, code),
    codeOf: (hex) => { const b = bytesFromHex(hex || ''); return b.length ? b[0] : -1; }
  };
  const code = fs.readFileSync(path.join(ROOT, 'webscripts', s.file), 'utf8');
  const fn = new Function('api', 'return (async () => {\n' + code + '\n})();');
  await fn(api);
  console.log('=== ' + s.name + ' (' + s.file + ')');
  for (const l of logs) console.log('  ' + l);
}

(async () => {
  for (const s of manifest.scripts) {
    try { await runOne(s); } catch (e) { console.log('=== ' + s.name + ' 执行异常: ' + e); }
  }
})();
