// 每日一键 —— 签到 / 每日奖励 / 活动 / 宝箱 / 签到扩展 / 好友送体力
// 返回码文案来自 webscripts/code_text.json（tools/code_text.py 从 libgame.so 自动提取）
// 本地兜底文案（旧 APK 没有 api.result / api.codeOf 时用）
const CT = {"16904": {"other": "已经签到过"}, "11949": {"2": "已签过到", "3": "未达到签到条件", "4": "未知错误"}, "11947": {"2": "已领取过了", "3": "未达到领取条件", "4": "未知错误"}, "21211": {"3": "没有报名权限", "4": "排位赛训练师您或者您的队友报名次数不够了", "5": "排位赛您的队伍段位差距过大", "6": "排位赛您的队伍未能转换为排位赛队形", "7": "排位赛您的队伍等级不足", "8": "您的队伍人数不满足排位赛要求"}, "14801": {"0": "您加入了卡洛斯的队列！", "1": "10秒内只能进行1次匹配", "21": "您处于挂机惩罚中", "22": "队伍中有成员处于挂机惩罚中", "5": "队伍中有人次数不够", "6": "队伍中有人正在战场", "7": "队伍中有人等级不够"}, "12017": {"2": "没有免费次数了", "other": "未知错误"}, "16912": {"2": "已经签到过"}, "16914": {"other": "次数不足"}, "11749": {"0": "赠送失败", "1": "赠送成功"}, "11406": {"3": "同类型碎片太多了，先合成一下再来领取吧～"}};
const OKC = { 16904: [1], 14801: [0], 21211: [1, 2] };
const codeOf = api.codeOf || (hex => { const b = api.bytes(hex || ''); return b.length ? b[0] : -1; });
const result = api.result || ((id, c) => {
  const okc = OKC[id] || [1];
  const ok = okc.indexOf(c) >= 0;
  let t = (CT[id] || {})[String(c)];
  if (!t && !ok) t = (CT[id] || {}).other;
  if (!t) t = ok ? '成功' : ('返回码 ' + c);
  return { ok: ok, text: String(t).replace(/%d|%s/g, String(c)) };
});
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
  const code = codeOf(r.hex);
  const res = result(id, code);
  if (res.ok) { api.ok(name + ': ' + res.text); ok++; }
  else api.log(name + ': 返回码 ' + code + ' → ' + res.text);
  await api.sleep(150);
}
api.log('完成: ' + ok + ' 项成功 / ' + tasks.length);
