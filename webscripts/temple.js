// 神庙副本信息 —— PM_TempleReplicaManager::cs_templeReplica_info (9901)
// 结构：2 组 × [u16 条数 + 每条 (u16 id, PM_RewardInfo, u8 isLockRaw(0=锁), u16 数值)]
//       + u8 haveUp + u16 n + n×u16 标签表 + u16 m + m×(u8,u8,u8,RewardInfo,u32) + u8,u8,u32
const r = api.call(api.proto('PM_TempleReplicaManager::cs_templeReplica_info') || 9901, '', 8000);
if (!r.ok) { api.err('神庙信息请求失败: ' + r.err); return; }
const b = api.bytes(r.hex);
let p = 0;
const u8 = () => b[p++];
const u16 = () => { const v = (b[p] << 8) | b[p + 1]; p += 2; return v; };
const u32 = () => { const v = ((b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3]) >>> 0; p += 4; return v; };
const reward = () => {
  for (let i = 0; i < 5; i++) u32();
  const n = u16(); const items = [];
  for (let i = 0; i < n; i++) { items.push([u16(), u16(), u8(), u16()]); }
  const m = u16(); const gers = [];
  for (let i = 0; i < m; i++) { gers.push([u16(), u16(), u16()]); }
  return { items, gers };
};
const fmt = (rw) => {
  const parts = [];
  for (const it of rw.items) parts.push('道具' + it[0] + '×' + it[1]);
  for (const g of rw.gers) parts.push('精灵' + g[0] + ' Lv' + g[1]);
  return parts.join('，') || '无';
};
try {
  for (let g = 0; g < 2; g++) {
    const n = u16();
    api.log('第 ' + (g + 1) + ' 组（' + n + ' 槽）:');
    for (let i = 0; i < n; i++) {
      const id = u16(); const rw = reward(); const lock = u8(); const num = u16();
      api.log('  槽' + (i + 1) + ': id=' + id + ' 数值=' + num + ' ' + (lock === 0 ? '锁定' : '开放') + ' 奖励=' + fmt(rw));
    }
  }
  const haveUp = u8();
  const nt = u16(); const tags = []; for (let i = 0; i < nt; i++) tags.push(u16());
  api.log('have_up=' + haveUp + ' 标签表: [' + tags.join(',') + ']');
  const m = u16();
  for (let i = 0; i < m; i++) {
    const a = u8(); const t = u8(); const sel = u8(); const rw = reward(); const end = u32();
    api.log('  UP' + i + ': up_id=' + a + ' type=' + t + ' 选中=' + sel + ' 截止=' + end + ' 奖励=' + fmt(rw));
  }
  api.ok('神庙信息解析完成');
} catch (e) {
  api.log('解析中断: ' + e);
}
