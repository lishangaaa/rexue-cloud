# UU 助手网站（pikaqiu.pw）逆向分析

采样时间：2026-12-23 18:19 ~ 18:5x（账号 your-account，区服 1 测试服1，角色「示例角色」480 级）

## 0. 结论（先看这一节）

- 站点是 **FastAPI（uvicorn）+ Caddy** 的服务端渲染单页应用，**游戏协议逻辑全部在服务端**，
  前端（`/app` 的 21 个 JS 文件）只做表单/日志渲染，所有动作都是 `POST /api/<模块>/<动作>`。
  所以「源码」只拿得到前端；能照搬的是**前端注释里写死给玩家看的规则/协议号**。
- **登录后 `licensed=true` 但卡密 `state=active, expires=2026-12-13 23:36`，已过期**，
  `/api/*` 除 `session` / `user/login` / `account/notice` 外全部回 `403 卡密未激活、已到期或已停用`，
  无法调用任何功能接口做黑盒比对（要能比就得续卡密）。
- 从前端注释 + 代码里挖到的**硬信息**（可直接照搬，见 §3）：
  协调训练 = **21720/21722**（不是我们之前用的 166xx）；扭蛋 = **12003 cs_box_shop(卡池, draw_type=2)**
  卡池 **24001 精灵 / 24002 装备 / 24100 神装**；极巨化读神宠用 **18601/18603**；
  晶体的信息用 21306/21307（0x533a/0x533b，与我们已经做的一致）；纯晶洗练 10 连 = 10692（0x29c4）+
  10693 确认/取消 index=0（0x29c5）；觉醒刷新 count=10 + 命中才 20605 置换、不中 20608 取消。

## 1. 登录态 / 接口约定

| 项 | 值 |
|---|---|
| 会话 cookie | `__Host-uu_session=<preauth token>` → 登录后换成正式 token（HttpOnly, SameSite=lax, Secure） |
| CSRF | 页面 `<meta name="control-token">` → 所有 POST 带 `X-Control-Token: <token>` |
| 登录 | `POST /api/user/login {username,password}` → `{ok:true}` |
| 注册 | `POST /api/user/register {username,password,code}`（code 为 `UU-` 开头卡密） |
| 公告 | `POST /api/account/notice {accepted:true}`；没接受前 `/app` 302 回 `/login` |
| 会话查询 | `GET /api/session`：`licensed/assistant_authenticated/license/notice_required/variant_capabilities/...` |
| 踢下线 | 其它设备登录 → 409 `{detail:{code:'SESSION_KICKED'}}`，前端跳 `/login?kicked=1` |
| 状态/轮询 | `GET /api/status?protocol=2&view=..`；日志流 `GET /api/events?protocol=2&view=..`（SSE） |
| 互斥 | 同一时刻只允许一个模块在跑（前端 `exclusiveInFlight` 锁），角色卡密有权益位 `features.*` |

`GET /api/session` 里还看到：`variant_id=huihui`（慧慧神宠服，client_build 9.9.90）、
`features=[spirit,carlos,conquest,adventure,mini,equipment,soul,myth,training,ocean,ocean_sweep,qualification,infinite,awake,zcrystal,coord,gacha,ditto,crystal,talent,dynamax]`、
`equipment_operations=[star,charge,refine]`、`adventure_modes=[1,2,4,5]`、`ball_names=[特级球20429,公园球20428,狩猎球20427,GS球20426]`
（球 id 与账号 1 级/高级球）；权益是**分档**的：`feature_minimum={mini:week, ... soul:month, ocean_sweep:year, qualification:quarter, infinite:quarter}`。

## 2. 页面功能清单（25 个导航）

通用页：账号总览 / 精灵殿堂（捕获）/ 自动飞机（卡洛斯）/ 自动闯关（冒险）/ 迷你伙伴 / 秘闻强化 /
自动扭蛋 / 一键日常 / 无尽深渊 / 海洋占点 / 装备升级 / 百变转化。
粉宠页：一键晶体 / 一键天赋 / 精灵特训 / 一键觉醒 / 纯晶洗炼 / 协调训练 / 资质进化 / 无限进化。
神宠页：神装洗灵 / 极巨化。

每块都是 3 个接口：`<模块>/catalog|read|status`（读）、`<模块>/start`（开始）、`<模块>/stop`（停止）；
`awake|zcrystal|crystal|coord` 走 `.../pet` 读单个精灵。核心配置都带 `pet_uid`。

## 3. 前端注释里披露的规则与协议号（可直接照搬）

| 功能 | 注释/代码里的关键信息 |
|---|---|
| 一键觉醒 `awake.js` | 只读取阵容里的粉宠(18 种)+暗金宠(17 种)，共 **5 个觉醒阶段**；目标只匹配最高 VII 级档；未解锁阶段按 1→5 自动解锁；除品阶(+0/+2/+4/+7/+10)、觉醒石、金币外，**允许消耗自身模板 +0 或 `gercost_remap(706)` 对应的原始小粉宠 +0**；**刷新固定发 count=10 的 10 连请求**，命中勾选目标即替换、全未命中则取消暂存。→ 对应 20603(uid,stage,count=10) → 20605 置换 / 20608 取消（我们脚本已按此结构） |
| 一键晶体 `crystal.js` | 读阵容粉宠/暗金宠（**0x533a/0x533b = 21306/21307**，与我们实现一致）；**11 项晶体**：物理宠含 6 粉碎重击、法术宠含 12 敏锐思维，开/休/生/伤/杜 按觉醒自动解锁；逐项升到 **7 阶满级**；金币或源质晶簇不足立即停 |
| 协调训练 `coord.js` | **读训练营 0x54d8/0x54d9 = 21720/21721**（不是 166xx！166xx 是训练师职业）；6 种属性（灵巧/感知/精神/耐力/智力/力量），物理宠无智力、法术宠无力量（每宠 5 项）；自动吞噬 + 突破至满级（Mega 50 / 闪光 75 / 粉宠 100）；**吞噬顺序**：7 星未上阵/未佩戴/未入镜且 level≤600：非粉宠(普通70→Mega71→闪光72) → 原始/低级小粉宠(73 rank 0..9) → 闪光三转+0/+1/+2(73 rank 10..12)；绝不消耗三转以上闪光最终形态(rank≥13)或暗金宠 |
| 极巨化 `dynamax.js` | 读全部已有神宠 **0x48a9/0x48ab = 18601/18603** 与专属极巨化材料库存；可勾选多只，目标等级默认 **150 满级**；按最小溢出方案批量投料 |
| 自动扭蛋 `gacha.js` | 三个卡池：**精灵 24001 / 装备 24002 / 神装 24100**；固定用「钻石购买10次」入口 **cs_box_shop draw_type=2**（即 12003），按池顺序连抽，钻石不足/异常立即停 |
| 纯晶洗炼 `zcrystal.js` | 选精灵后才加载三枚纯晶+洗炼石；词条区间：赤金 力量%/智力% 10~50、力量/智力 48~240、破甲/法穿 120~600、攻击 20k~100k；湛蓝 耐力%/精神% 10~50、耐力/精神 48~240、护甲/法抗 240~1200、生命 60k~300k；苍翠 感知%/灵巧% 10~50、速度 30~150、感知/灵巧 48~240、暴击/命中/韧性/闪避 20~100；**每批固定 count=10 的 10 连（0x29c4 = 10692，耗 50 洗炼石）**，命中区间首选最高值自动替换（0x29c5 = 10693），全未命中发 **index=0 取消暂存** |
| 一键天赋 `talent.js` | 读训练师天赋资源与整体进度，按序自动升满（1 阶→进阶突破→2 阶），缺智慧装置/奇异方块时跳过对应节点继续 |
| 精灵特训 `training.js` | 先读阵容选粉宠/暗金宠，**7 类各选至少一项**（camps = 11,12,21,31,32,41,42）；config={pet_uid, attributes:{camp:[选项]}} |
| 迷你伙伴 `mini.js` | 伙伴分普通(1)/EX(2)；普通伙伴只吃普通材料不吃 EX，EX 伙伴优先吃 EX 再吃普通 |
| 百变转化 `ditto.js` | 仅转化 **未进阶(+0)且未上阵/助战/冠军赛/家园/魔镜/穿戴装备** 的最低级小百变怪，按等级从低到高依次换成选定小粉宠 |
| 神装洗灵 `soul.js` | 只洗一件已穿戴神装；目标带 `target_soul_types` + `attributes:[{type,min_value}]`；有 `max_refreshes`；月卡及以上 |
| 精灵殿堂 `main.js` | catalog 里每个目标有 `targets[] / name / category_label / form_label / plus_values`；博客目标条件「名称+形态+加号」三者都匹配；自动捕获只认 4 种球（20426~20429）；`formation/tags/switch` 用来换标签页 |
| 海洋占点 `ocean.js` | 有 `ocean/list`、`ocean/challenge` 两个只读接口；值是 BigInt 大数（K/M/B… 格式化）；`ocean_sweep` 年卡才开 |
| 装备升级 `equipment.js` | 只做 6 件已穿戴装备；操作 `star`（升星）/`refine`（暗金精炼）/`charge`（专属充能：四个槽位，按槽位顺序充，满级或材料用完停） |

## 4. 本次照搬并落地的东西

1. **协调训练改回真身 21720/21722**（之前错把 166xx 训练师职业当协调训练）
   - `parse_balance_trainer_info`：`u16 条数 + 条数×(u32 精灵id, u32, u16 部位数, 部位数×BodyPart)`
     `BodyPart::Read = 5×u32 + RewardInfo::Read + u8 + u64`
     `RewardInfo::Read = 5×u32 + u16 n + n×(u16,u16,u8,u16) + u16 m + m×(u16,u16,u16)`
     实测 15677 字节**完全解完**：57 个精灵 × 5 个部位（部位 2..6，等级 0/5）。
   - `21722 cs_balancetrainer_levelup(u32 精灵id, u32 部位下标, u16 材料数 + n×u64 材料uid)`。
   - 原 166xx 脚本改名 `scripts/训练师/训练师.py`。
2. **扭蛋走 12003 cs_box_shop(卡池, draw_type)**：卡池 24001/24002/24100，draw_type=2 为钻石十连。
   实测 24001+draw_type=2 回 53B：码 01 + u16 10 + 10×(u8 类型, u32=物品id<<16|数量)（type 7 分支配对，
   与 `TK_ShopManager::sc_box_shop` 反汇编一致）。`召唤商店.py` 新增 `draw <卡池> [draw_type]` 命令。
   （注：这次实测真的抽了一次十连，扣了钻石。）
3. 备注写进了各脚本 docstring：觉醒 10 连语义、纯晶洗练 index=0 取消、极巨化 150 满级等。

## 5. 我们还没覆盖的 UU 功能（下一步候选）

- 精灵殿堂（自动捕获 / 4 种球 20426~20429 / formation tags）—— 协议 231xx 已定位，脚本未写
- 一键日常 `daily`、无尽深渊 `abyss`（161xx?）、装备升级 `equipment`（升星/充能/精炼）
- 海洋占点 `ocean`（只读 list/challenge + 扫荡）
- 百变转化 `ditto`（未定位协议）、秘闻强化 `myth`
- 精灵特训 7 类（11/12/21/31/32/41/42）的 catalog 规则

## 6. 复现所需命令

```sh
# 登录（cookie 到 /tmp/cj.txt）
curl -sk -c cj.txt https://pikaqiu.pw/login -o login.html
TOK=$(rg -o 'control-token" content="[^"]+' login.html | sed 's/.*content="//')
curl -sk -b cj.txt -c cj.txt -X POST https://pikaqiu.pw/api/user/login \
  -H "Content-Type: application/json" -H "X-Control-Token: $TOK" \
  -d '{"username":"your-account","password":"<密码>"}'
# 页面与脚本落地在 /tmp/app.html、/tmp/uu/*.js
```
