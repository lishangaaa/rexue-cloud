// 每日一键 —— 签到 / 每日奖励 / 活动 / 宝箱 / 签到扩展 / 好友送体力
// 返回码文案来自 webscripts/code_text.json（tools/code_text.py 从 libgame.so 自动提取）
const tasks = [
  ['每日签到',   'PM_NewDailyRewardDataManager::cs_dSign_sign', 16904, ''],
  ['每日奖励',   'ItemManager::cs_daily_draw',                  11005, '01'],
  ['活动签到',   'TK_MoneyEevntManager::cs_activity_sign_up',    11949, ''],
  ['活动奖励',   'TK_MoneyEevntManager::cs_activity_sign_get_reward', 11947, ''],
  ['世界BOSS',   'PM_AdvBossMananger::cs_exboss_onekey',         16217, ''],
  ['双打签到',   'PM_DoubleBattleManager::cs_doublematch_sign',  21211, ''],
  ['卡洛斯签到', 'PM_KarosManager::cs_carlos_sign',              14801, ''],
  ['免费宝箱1',  'TK_ShopManager::cs_box_free_open',             12017, '01'],
  ['免费宝箱2',  'TK_ShopManager::cs_box_free_open',             12017, '02'],
  ['七天签到奖', 'PM_NewDailyRewardDataManager::cs_dSign_get_sevenReward', 16908, ''],
  ['月签到标记', 'PM_NewDailyRewardDataManager::cs_dSign_mark_mon', 16912, ''],
  ['签到抽奖',   'PM_NewDailyRewardDataManager::cs_dSign_draw',  16914, ''],
  ['好友送体力', 'TK_FriendManager::cs_friend_send_all_enargy',  11749, '']
];
let ok = 0;
for (const [name, pn, pid0, args] of tasks) {
  const id = api.proto(pn) || pid0;
  const r = api.call(id, args, 8000);
  if (!r.ok) { api.err(name + ': 请求失败 ' + r.err); continue; }
  const code = api.codeOf(r.hex);
  const res = api.result(id, code);
  if (res.ok) { api.ok(name + ': ' + res.text); ok++; }
  else api.log(name + ': 返回码 ' + code + ' → ' + res.text);
  await api.sleep(150);
}
api.log('完成: ' + ok + ' 项成功 / ' + tasks.length);
