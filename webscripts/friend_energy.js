// 好友一键送体力 —— TK_FriendManager::cs_friend_send_all_enargy (11749)
const id = api.proto('TK_FriendManager::cs_friend_send_all_enargy') || 11749;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('请求失败: ' + r.err); return; }
const code = api.codeOf(r.hex);
const res = api.result(id, code);
if (res.ok) api.ok('好友一键送体力: ' + res.text);
else api.log('好友一键送体力: 返回码 ' + code + ' → ' + res.text);
