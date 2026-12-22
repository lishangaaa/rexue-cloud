// 每日签到 —— PM_NewDailyRewardDataManager::cs_dSign_sign (16904)
// 响应首字节 1=成功，其它=失败码
const id = api.proto('PM_NewDailyRewardDataManager::cs_dSign_sign') || 16904;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('签到请求失败: ' + r.err); return; }
const b = api.bytes(r.hex);
if (b[0] === 1) api.ok('每日签到: 成功');
else api.err('每日签到: 失败（码 ' + b[0] + '）');
