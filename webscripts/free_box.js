// 免费宝箱 —— TK_ShopManager::cs_box_free_open (12017, u8=1/2)
const id = api.proto('TK_ShopManager::cs_box_free_open') || 12017;
for (const a of ['01', '02']) {
  const r = api.call(id, a, 8000);
  const no = parseInt(a, 16);
  if (r.ok) api.ok('宝箱 ' + no + ' -> ' + r.hex);
  else api.err('宝箱 ' + no + ' 失败: ' + r.err);
  await api.sleep(150);
}
