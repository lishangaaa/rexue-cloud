// 每日一键 —— 签到 / 每日奖励 / 活动 / 宝箱
const tasks = [
  ['每日签到',   'PM_NewDailyRewardDataManager::cs_dSign_sign', 16904, ''],
  ['每日奖励',   'ItemManager::cs_daily_draw',                  11005, '01'],
  ['活动签到',   'TK_MoneyEevntManager::cs_activity_sign_up',    11949, ''],
  ['活动奖励',   'TK_MoneyEevntManager::cs_activity_sign_get_reward', 11947, ''],
  ['世界BOSS',   'PM_AdvBossMananger::cs_exboss_onekey',         16217, ''],
  ['双打签到',   'PM_DoubleBattleManager::cs_doublematch_sign',  21211, ''],
  ['卡洛斯签到', 'PM_KarosManager::cs_carlos_sign',              14801, ''],
  ['免费宝箱1',  'TK_ShopManager::cs_box_free_open',             12017, '01'],
  ['免费宝箱2',  'TK_ShopManager::cs_box_free_open',             12017, '02']
];
let ok = 0;
for (const [name, pn, pid0, args] of tasks) {
  const id = api.proto(pn) || pid0;
  const r = api.call(id, args, 8000);
  if (!r.ok) { api.err(name + ': 请求失败 ' + r.err); continue; }
  const b = api.bytes(r.hex);
  if (b[0] === 1) { api.ok(name + ': 成功'); ok++; }
  else api.log(name + ': 返回码 ' + b[0] + '（可能已领过/条件不满足）');
  await api.sleep(150);
}
api.log('完成: ' + ok + ' 项成功 / ' + tasks.length);
