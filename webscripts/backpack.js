// 背包清单 —— ItemManager::cs_item_bag (10601)
// 结构：u16 total | u16 表类型 | u16 条数 | 每条 u64 uid + u16 id + u16 f42 + u8 f44 + u32 count
//       + u32 f76 + u32 f92 + u8 f96 + u8 f97 + u8 f98 + u16 f100
//       + u16 属性数 ×(u8,u8,u32) + u16 命格数 ×(u16,u64) + u16 + u16 + u64
const id = api.proto('ItemManager::cs_item_bag') || 10601;
const r = api.call(id, '', 10000);
if (!r.ok) { api.err('请求失败: ' + r.err); return; }
const b = api.bytes(r.hex);
let p = 0;
const u8 = () => b[p++];
const u16 = () => { const v = (b[p] << 8) | b[p + 1]; p += 2; return v; };
const u32 = () => { const v = ((b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3]) >>> 0; p += 4; return v; };
const u64 = () => { const hi = u32(); const lo = u32(); return hi * 4294967296 + lo; };

const total = u16();
const table = u16();
const n = u16();
const group = {};
let done = 0;
try {
  for (let k = 0; k < n; k++) {
    u64();                       // uid
    const iid = u16();           // 物品 id
    u16(); u8(); const cnt = u32(); u32(); u32(); u8(); u8(); u8(); u16();
    const na = u16(); for (let a = 0; a < na; a++) { u8(); u8(); u32(); }
    const nd = u16(); for (let d = 0; d < nd; d++) { u16(); u64(); }
    u16(); u16(); u64();
    group[iid] = (group[iid] || 0) + cnt;
    done++;
  }
} catch (e) { api.log('解析中断在第 ' + done + ' 条'); }
api.ok('背包: ' + done + '/' + n + ' 条，' + Object.keys(group).length + ' 种');
const top = Object.entries(group).sort((x, y) => y[1] - x[1]).slice(0, 12);
for (const [iid, cnt] of top) api.log('  物品 ' + iid + ' ×' + cnt);
if (Object.keys(group).length > top.length) api.log('  …共 ' + Object.keys(group).length + ' 种');
