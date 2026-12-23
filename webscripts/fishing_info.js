// 钓鱼信息 —— PM_FishManager::cs_fishing_info (21801) + cs_fishing_creel_info (21809)
// 字段按 sc_fishing_info 的读取顺序（反汇编核对）：
//   u8 渔场id, u8 钓鱼等级, u32 经验, u8 剩余次数, u8 状态(0 未开竿/1 钓鱼中),
//   u32 开竿时间, u32 上钩时间, u32 超时时间, u8 鱼篓已用, u8 鱼篓等级,
//   u8 鱼竿等级, u8 剩余可买次数, u16 购买消耗, u8 已买次数, u8 鱼竿皮肤,
//   u16 数量 + 数量×u8（已解锁鱼竿等级）
const POOL = { 1: '南海渔场', 2: '月湖渔场', 3: '河谷渔场' };
const fmtTs = (v) => {
  if (!v) return '无';
  const d = new Date(v * 1000);
  const p = (n) => (n < 10 ? '0' + n : '' + n);
  return p(d.getMonth() + 1) + '-' + p(d.getDate()) + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());
};

const id = api.proto('PM_FishManager::cs_fishing_info') || 21801;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('钓鱼信息请求失败: ' + r.err); return; }
const b = api.bytes(r.hex);
let p = 0;
const u8 = () => b[p++];
const u16 = () => { const v = (b[p] << 8) | b[p + 1]; p += 2; return v; };
const u32 = () => { const v = ((b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3]) >>> 0; p += 4; return v; };
try {
  const pool = u8();
  const fishLv = u8();
  const exp = u32();
  const left = u8();
  const state = u8();
  const tsStart = u32();
  const tsBite = u32();
  const tsTimeout = u32();
  const creelUse = u8();
  const creelLv = u8();
  const rodLv = u8();
  const leftBuy = u8();
  const cost = u16();
  const bought = u8();
  const skin = u8();
  const n = u16();
  const rods = [];
  for (let i = 0; i < n; i++) rods.push(u8());
  api.ok('钓鱼信息: ' + (POOL[pool] || ('渔场' + pool)) + ' 钓鱼等级 ' + fishLv + ' 经验 ' + exp + ' 剩余次数 ' + left + ' 状态 ' + (state === 1 ? '钓鱼中' : '未开竿'));
  api.log('  开竿时间 ' + fmtTs(tsStart) + ' | 上钩时间 ' + fmtTs(tsBite) + ' | 超时时间 ' + fmtTs(tsTimeout));
  api.log('  鱼篓已用 ' + creelUse + ' 鱼篓等级 ' + creelLv + ' | 鱼竿等级 ' + rodLv + ' 皮肤 ' + skin + ' 已解锁鱼竿 ' + (rods.length ? rods.join(',') : '无'));
  api.log('  购买次数: 已买 ' + bought + ' 次，还可买 ' + leftBuy + ' 次，每次 ' + cost + ' 钻');
} catch (e) {
  api.log('钓鱼信息解析中断: ' + e);
}

const id2 = api.proto('PM_FishManager::cs_fishing_creel_info') || 21809;
const r2 = api.call(id2, '', 8000);
if (r2.ok) {
  const b2 = api.bytes(r2.hex);
  let q = 0;
  const q8 = () => b2[q++];
  const q16 = () => { const v = (b2[q] << 8) | b2[q + 1]; q += 2; return v; };
  const q32 = () => { const v = ((b2[q] << 24) | (b2[q + 1] << 16) | (b2[q + 2] << 8) | b2[q + 3]) >>> 0; q += 4; return v; };
  try {
    const cnt = q16();
    const fishes = [];
    for (let i = 0; i < cnt; i++) fishes.push({ a: q8(), b: q32(), c: q16() });
    const expAdd = q32();
    api.ok('鱼篓: 鱼 ' + cnt + ' 条，钓鱼经验加成 ' + expAdd);
    for (let i = 0; i < fishes.length; i++) {
      api.log('  第 ' + (i + 1) + ' 条: 类别 ' + fishes[i].a + ' 数值 ' + fishes[i].b + ' 数量 ' + fishes[i].c);
    }
  } catch (e) {
    api.log('鱼篓解析中断: ' + e);
  }
}
