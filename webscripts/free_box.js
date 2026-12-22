// 免费宝箱 —— TK_ShopManager::cs_box_free_open (12017, u8=1/2)
const id = api.proto('TK_ShopManager::cs_box_free_open') || 12017;
for (const a of ['01', '02']) {
  const no = parseInt(a, 16);
  const r = api.call(id, a, 8000);
  if (!r.ok) { api.err('宝箱 ' + no + ' 请求失败: ' + r.err); continue; }
  const b = api.bytes(r.hex);
  if (b[0] === 1) api.ok('免费宝箱 ' + no + ': 成功');
  else api.err('免费宝箱 ' + no + ': 失败（码 ' + b[0] + '）');
  await api.sleep(150);
}
