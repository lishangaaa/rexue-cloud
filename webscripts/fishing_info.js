// 钓鱼信息 —— PM_FishManager::cs_fishing_info (21801) + cs_fishing_creel_info (21809)
// 21801 读取顺序（反汇编确认）：u8,u8,u32,u8,u8,u32,u32,u32,u8,u8,u8,u8,u16,u8,u8,u16,u8
const seq = ['u8','u8','u32','u8','u8','u32','u32','u32','u8','u8','u8','u8','u16','u8','u8','u16','u8'];
function parse(hex) {
  const b = api.bytes(hex);
  const dv = new DataView(b.buffer);
  let p = 0; const out = [];
  for (const t of seq) {
    if (t === 'u8') { out.push(b[p]); p += 1; }
    else if (t === 'u16') { out.push(dv.getUint16(p)); p += 2; }
    else if (t === 'u32') { out.push(dv.getUint32(p)); p += 4; }
  }
  return { out, used: p, len: b.length };
}
const id = api.proto('PM_FishManager::cs_fishing_info') || 21801;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('钓鱼信息请求失败: ' + r.err); return; }
const p = parse(r.hex);
const f = p.out;
if (f[0] === 1) api.ok('钓鱼信息: 成功');
else api.log('钓鱼信息: 首字节 ' + f[0]);
api.log('  等级/次数等: ' + f.join(' '));
const id2 = api.proto('PM_FishManager::cs_fishing_creel_info') || 21809;
const r2 = api.call(id2, '', 8000);
if (r2.ok) api.log('鱼篓(21809) 原始: ' + r2.hex);
