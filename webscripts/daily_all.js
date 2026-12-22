// 每日一键 —— 签到 / 每日奖励 / 活动 / 宝箱
// 返回码文案来自 libgame.so 各 sc_ 分支 + 游戏语言表 assets/language/language_zh.ini
const CODE_TEXT = {
  11949: {2: '已签过到', 3: '未达到签到条件', 4: '未知错误'},
  11947: {2: '已领取过了', 3: '未达到领取条件', 4: '未知错误'},
  14801: {0: '已加入卡洛斯的队列（报名成功）', 5: '队伍中有人次数不够', 6: '队伍中有人正在战场',
          7: '队伍中有人等级不够', 8: '10秒内只能进行1次匹配', 9: '10秒内只能进行1次匹配',
          21: '您处于挂机惩罚中', 22: '队伍中有成员处于挂机惩罚中'},
  21211: {2: '已报名（同一次登录内重复报名）', 3: '没有报名权限', 4: '排位赛训练师您或者您的队友报名次数不够了',
          5: '排位赛您的队伍段位差距过大', 6: '排位赛您的队伍未能转换为排位赛队形',
          7: '排位赛您的队伍等级不足', 8: '您的队伍人数不满足排位赛要求'},
  16217: {0: '未执行（一键挑战失败；需要 VIP≥9 且宝箱已领）'}
};
// 各协议「成功」的返回码（没列的默认 1）
const OK_CODE = {14801: [0], 21211: [1, 2]};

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
  const code = b.length ? b[0] : -1;
  const success = (OK_CODE[pid0] || [1]).indexOf(code) >= 0;
  const txt = (CODE_TEXT[pid0] && CODE_TEXT[pid0][code]) || (success ? '成功' : '返回码 ' + code);
  if (success) { api.ok(name + ': ' + txt); ok++; }
  else api.log(name + ': ' + txt);
  await api.sleep(150);
}
api.log('完成: ' + ok + ' 项成功 / ' + tasks.length);
