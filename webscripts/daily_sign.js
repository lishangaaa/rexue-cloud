// 每日签到 —— PM_NewDailyRewardDataManager::cs_dSign_sign (16904)
const id = api.proto('PM_NewDailyRewardDataManager::cs_dSign_sign') || 16904;
const r = api.call(id, '', 8000);
if (!r.ok) { api.err('签到失败: ' + r.err); return; }
api.ok('每日签到 -> ' + r.hex);
