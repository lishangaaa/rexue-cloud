// 签到扩展 —— 七天签到奖励 16908 / 月签到标记 16912 / 签到抽奖 16914
const tasks = [
  ['七天签到奖励', 'PM_NewDailyRewardDataManager::cs_dSign_get_sevenReward', 16908],
  ['月签到标记',   'PM_NewDailyRewardDataManager::cs_dSign_mark_mon',       16912],
  ['签到抽奖',     'PM_NewDailyRewardDataManager::cs_dSign_draw',           16914]
];
let ok = 0;
for (const [name, pn, pid0] of tasks) {
  const id = api.proto(pn) || pid0;
  const r = api.call(id, '', 8000);
  if (!r.ok) { api.err(name + ': 请求失败 ' + r.err); continue; }
  const code = api.codeOf(r.hex);
  const res = api.result(id, code);
  if (res.ok) { api.ok(name + ': ' + res.text); ok++; }
  else api.log(name + ': 返回码 ' + code + ' → ' + res.text);
  await api.sleep(150);
}
api.log('完成: ' + ok + ' 项成功 / ' + tasks.length);
