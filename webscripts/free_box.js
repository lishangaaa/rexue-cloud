// 免费宝箱 —— TK_ShopManager::cs_box_free_open (12017, u8=1/2)
const id = api.proto('TK_ShopManager::cs_box_free_open') || 12017;
for (const a of ['01', '02']) {
  const no = parseInt(a, 16);
  const r = api.call(id, a, 8000);
  if (!r.ok) { api.err('宝箱 ' + no + ' 请求失败: ' + r.err); continue; }
  const code = api.codeOf(r.hex);
  const res = api.result(id, code);
  if (res.ok) api.ok('免费宝箱 ' + no + ': ' + res.text);
  else api.log('免费宝箱 ' + no + ': 返回码 ' + code + ' → ' + res.text);
  await api.sleep(150);
}
