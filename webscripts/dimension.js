// 维度空间信息 —— PM_DimensionSpaceManager::cs_DimensionSpace_info (23901) + cs_DimensionSpace_maininfo (23905)
// 23901 读取顺序：u8 状态, u32 开始, u32 结束, u8 所选星级, u8 首次进入
// 23905 读取顺序：u16 关卡, u32 怪物, u16 品质, u16 奖励关卡, PM_RewardInfo,
//                 u8 星级, u32 维度之力, u32 攻击%, u32 生命%, u8 次数,
//                 u16 星级数 ×u8, u16 上关
const b1 = api.call(api.proto('PM_DimensionSpaceManager::cs_DimensionSpace_info') || 23901, '', 8000);
if (!b1.ok) { api.err('维度空间状态请求失败: ' + b1.err); return; }
{
  const b = api.bytes(b1.hex);
  const dv = new DataView(b.buffer);
  const state = b[0];
  const start = dv.getUint32(1);
  const end = dv.getUint32(5);
  const star = b[9];
  const first = b[10];
  const st = { 0: '未开启', 1: '已开启', 2: '进行中' }[state] || state;
  api.ok('维度空间: ' + st + ' | 所选星级 ' + star + ' | 首次 ' + first);
  if (start) {
    const f = (t) => new Date(t * 1000).toLocaleString();
    api.log('  时间: ' + f(start) + ' ~ ' + f(end));
  }
}

const b2 = api.call(api.proto('PM_DimensionSpaceManager::cs_DimensionSpace_maininfo') || 23905, '', 8000);
if (!b2.ok) { api.log('进度 23905: ' + b2.err); return; }
{
  const b = api.bytes(b2.hex);
  let p = 0;
  const u8 = () => b[p++];
  const u16 = () => { const v = (b[p] << 8) | b[p + 1]; p += 2; return v; };
  const u32 = () => { const v = ((b[p] << 24) | (b[p + 1] << 16) | (b[p + 2] << 8) | b[p + 3]) >>> 0; p += 4; return v; };
  const reward = () => {
    for (let i = 0; i < 5; i++) u32();
    const n = u16();
    const items = [];
    for (let i = 0; i < n; i++) { items.push([u16(), u16(), u8(), u16()]); }
    const m = u16();
    const gers = [];
    for (let i = 0; i < m; i++) { gers.push([u16(), u16(), u16()]); }
    return { items, gers };
  };
  try {
    const dung = u16(); const mon = u32(); const q = u16(); const rdung = u16();
    const rw = reward();
    const star = u8(); const power = u32(); const atk = u32(); const hp = u32(); const cnt = u8();
    const ns = u16(); const stars = []; for (let i = 0; i < ns; i++) stars.push(u8());
    const last = u16();
    api.ok('维度空间进度: 关卡 ' + dung + ' | 怪物 ' + mon + '(品质' + q + ') | 剩余次数 ' + cnt);
    api.log('  维度之力 ' + power + ' | 攻击 ' + atk + '% | 生命 ' + hp + '% | 星级 ' + star + ' | 上关 ' + last);
    api.log('  奖励关卡 ' + rdung + ' | 星级列表 [' + stars.join(',') + ']');
    api.log('  奖励: 道具 ' + rw.items.length + ' / 精灵 ' + rw.gers.length);
  } catch (e) {
    api.log('解析中断，原始: ' + b2.hex.slice(0, 120));
  }
}
