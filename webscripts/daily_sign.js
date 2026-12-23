// 每日签到 —— PM_NewDailyRewardDataManager::cs_dSign_sign (16904)
const id = api.proto('PM_NewDailyRewardDataManager::cs_dSign_sign') || 16904;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('签到请求失败: ' + r.err); return; }
const code = api.codeOf(r.hex);
const res = api.result(id, code);
if (res.ok) api.ok('每日签到: ' + res.text);
else api.log('每日签到: 返回码 ' + code + ' → ' + res.text);
