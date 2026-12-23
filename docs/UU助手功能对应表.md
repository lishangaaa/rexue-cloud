# UU 助手功能 ↔ 热血精灵王 协议对应表

整理时间：2026-12-23。依据：

- 截图（UU 助手首页）：三个标签页「通用 · 账号总览 / 粉宠 / 神宠」，下方 8 个功能按钮：
  **账号总览、精灵殿堂、自动飞机、自动闯关、迷你伙伴、秘闻强化、自动扭蛋、海洋占点**，
  以及用户提到的「自动抓精灵」。
- 客户端资源 `assets/ccbfiles/*.ccbi` 里的中文 label（下列「界面证据」一列）。
- `libgame.so` 里的协议模块/函数名 + `proto/proto_map.json`。

> 结论先行：这 10 个功能在客户端里都能找到对应系统，**协议层都能直接调**（全部是 cs_/sc_ 明文协议，
> 无签名校验），能不能「全自动」只取决于循环逻辑复杂度和是否有服务端风控（挂机惩罚等）。
> 「自动飞机」已经做完（`scripts/卡洛斯/卡洛斯自动.py`）；「自动抓精灵」「海洋占点」是 215/231 开头的一批协议，
> 结构和卡洛斯几乎同构，可直接复刻。

## 总表

| UU 助手功能 | 游戏内系统 | 协议模块 | 协议号 | 我们这边 |
|---|---|---|---|---|
| 账号总览 | 角色信息汇总（等级/货币/体力/次数） | TK_RoleData / ItemManager | 10101 等 | 已有 `scripts/账号/*` 多个脚本 |
| 粉宠 | 粉宠精灵 升星 / 分支升星 | TK_GerManager | 13801 / 13821 | 未做（参数带 CCArray，需要数组编码） |
| 神宠 | 神宠（极巨化 / 超极巨化 / 神宠装备锻造） | ItemManager / PM_GerGodEquipMentManager / PM_GodSpBreakUpManager | 10680、133xx 段 | 未做 |
| 精灵殿堂 | 精灵图鉴 / 精灵收藏榜（待确认） | PM_GerHandBookManager | 23201~23228 | 未做 |
| 自动飞机 | 卡洛斯（megawar 大战场） | PM_KarosManager | 14801~14899 | ✅ `scripts/卡洛斯/卡洛斯自动.py` |
| 自动闯关 | 主线战役（campaign 章节关卡） | PM_CampaignManager / PM_ChapterInterface | 16301~16326、10217/10219 | 未做 |
| 迷你伙伴 | 迷你伙伴（装备/突破/解锁） | PM_MiniEquipManeger | 23315 / 23317 / 23319 / 23321 | ✅ `scripts/迷你伙伴/迷你伙伴.py` |
| 秘闻强化 | 秘闻图腾（`gui_main_secret.ccbi`「普通秘闻权限的」「图腾可获取次数」） | PM_BlessManager / Proto_ancientMyth | 24000~24008、25112/25114 | ✅ `scripts/秘闻/秘闻.py` |
| 自动扭蛋 | 召唤/扭蛋（抽卡） | PM_CallShopInterface | 12020~12028 | ✅ `scripts/召唤商店/召唤商店.py`（协议，自动化待做） |
| 海洋占点 | 征服之岛（海岛占点，和卡洛斯同一套玩法类型） | PM_ConquestManager | 21501~21550 | ✅ `scripts/征服之岛/征服之岛.py`（自动化待做） |
| 自动抓精灵 | 精灵公园捕捉 | PM_NewParkManager（=PM_ParkManager） | 23101 / 23105 / 23107 / 23109 | 未做 |

## 逐条说明

### 1. 账号总览（通用标签）

助手首页默认页。游戏里就是角色总览：角色信息 10101（等级/名字/职业/战力）、货币、体力、每日次数、背包。
我们已有的脚本足够：`scripts/账号/角色信息.py`、`每日一键.py`（core/daily.py 14 项）、`背包清单.py`、`数据快照.py`。

### 2. 粉宠（标签页）

- 游戏内：**粉宠精灵**（`21321001`「【超级精灵】、【闪光精灵】、【粉宠精灵】才可以使用协调训练」）。
- 协议：`cs_pinkger_up_rank(ulong, CCArray*)` → 13801；`cs_pinkger_branch_up_rank(ulong, ushort, CCArray*)` → 13821。
- 资源：`obj_pinkger_change.ccbi`、`obj_ger_equipment_pink_starup.ccbi`。
- 现状：没做。难点在 CCArray（道具 id + 数量列表）的序列化格式，需要先看 `cs_pinkger_up_rank` 的 Write 序列反汇编再试。

### 3. 神宠（标签页）

- 游戏内：神宠 = 极巨化/超极巨化精灵（`21100882 神宠极巨化`、`50000151 激活神宠超极巨化能力后解锁皮肤`、`50000152 当前阵容未上阵神宠，无法前往`）。
- 协议：`cs_item_god_forge` 10680（神宠装备锻造，ItemManager）；`PM_GerGodEquipMentManager`、`PM_GodSpBreakUpManager` 是神宠装备/分解模块（各 3~7 个协议，号段未在 probe 里成功）。
- 现状：没做，先要用探测脚本补号段。

### 4. 精灵殿堂

- 名字在客户端资源里搜不到「殿堂」（7408 个 ccbi 全扫，0 命中），是 UU 助手自己起的名字。
- 最接近的系统：**精灵图鉴 / 精灵收藏榜**——
  - `gui_main_new_handbook.ccbi`：「通过扭蛋、礼盒、合成等方式获得新精灵并解锁精灵图鉴」
  - `gui_new_handbook_list.ccbi`：「精灵收藏榜单」
  - 协议：`PM_GerHandBookManager` 23201 `cs_gerBook_info(u8,u8)`、23204 `cs_gerBook_rank(u8)`、23207 `cs_gerBook_task`、
    23210 `commitTask`、23213 `cs_gerBook_ger(int,int)`、23215 `rankReward`、23218 `ability`、23222 `timeLimitInfo` 等。
- 另一候选是 `PM_MapHallsManager` 243xx（`gui_halls_reward.ccbi`「道馆徽章 / 道馆挑战奖励 / 道馆每日收益」= **道馆**，不是殿堂）。
- 倾向 232xx，等实测 23201 回包确认。

### 5. 自动飞机（已做）

- 游戏内：**卡洛斯**（`gui_megawar_*`，megawar 大战场）。`gui_megawar_apply.ccbi` 就叫「卡洛斯」。
- 协议：14801 报名 → 14802；14817 / 14828 / 14816 / 14821 战场推送；14824 攻击；14822 换岛；14845 复活；14859/14858 导弹。
- 我们已实现 `scripts/卡洛斯/卡洛斯自动.py`（解析在 `core/karos_battle.py`），2026-12-23 实测：
  - 报名（14801）→ 排队 → 几十秒后进战场，推送 14828 世界更新 + 14816 全量状态；
  - 14822 mov(矿点号) 返回 01 成功，人物坐标会开始移动（飞机在飞）；
  - **14824 攻击成功的三个条件（实测）**：①和目标在同一矿点坐标（同岛）；②目标 type(阵营) 和自己不同（type 每场随机 1/2）；③目标血 > 0。
    满足时 14825 返回 01，目标下一秒血 100→0（同场还会看到自己也被打到血 0 回基地 (5480,1300) 等复活）。
    不满足（打同阵营/不同岛/基地里）返回 06「打不动」。
  - 现在的自动逻辑：同点位、异阵营、活着 → 打；没有 → 挑一个有敌人的矿点发 14822 mov 飞过去（8 秒冷却）。
  - 复活 14845 要花钻石（码 0=钻石不足），脚本默认不花钻石，只有加 `--reborn` 才会发。
  - 其他：排队时（没进战场前）不要发 14815，实测会触发服务端 Connection reset；进场后服务端会推 14816 全场状态（含矿点/玩家）。

### 6. 自动闯关

- 游戏内：主线战役关卡（`assets/xml/campaign/campaign_chapter.xb`、`gui_main_campaign_3.ccbi`）。
- 最相关协议：`PM_CampaignManager`（xbattle 段 163xx）：
  - 16301 `cs_xbattle_info` 总览、16316 `cs_xbattle_chapter_info(short)` 章节、
  - 16303 `cs_xbattle_challenge(short)` 打关卡（码 1=体力不足）、16324 `cs_xbattle_challenge_boss`（码 2 boss 没激活 / 3 已挑战 / 6 体力不足）、
  - 16305 `raid(short,short)`、16307 `offline_reward`（挂机奖励）、16310 `use_elixir(long,i8)`、16312 `buy_quick`（一键扫荡）、
    16314 `get_pass_reward`、16318 `set_reward_chapter(short)`、16321 `start_reward`、16326 `rank`。
- 另有 `PM_ChapterInterface` 10217 `cs_battle_star_reward(short,short)`（%d 星关卡宝箱）、10219 `cs_battle_reset_dungeon(i8,short)`。
- 还有 `PM_EndlessTowerManager` 236xx（无尽塔：23611 info / 23616 fight / 23618 buyFightCount …）——
  如果「自动闯关」指的是爬塔，走 236xx；指主线关卡走 163xx。实测 16301/23611 回包即可定性。
- 实测结论：**163xx 整模块 timeout（服务端没开这套）**；236xx 多数有回包（23601 时间 / 23609 排行奖励 / 23620 商店 /
  23616 挑战 5415B / 23618 买次数 / 23622 商店兑换），23611 info 超时。
- ✅ `scripts/无尽塔/无尽塔.py`（time / rank-reward / shop / tower-player / rank / fight / buy-fight / shop-buy）；闯关自动化待做。

### 7. 迷你伙伴

- 游戏内：**迷你伙伴**（`gui_mini_list.ccbi`「当前背包中没有迷你伙伴」、`obj_ger_mini_refine.ccbi`「迷你伙伴 / 进阶 / 突破」、`21000201 角色等级到达%d级开启迷你伙伴`、`21200243 同名迷你伙伴不可重复上阵`）。
- 协议：`PM_MiniEquipManeger`：
  - 23315 `cs_item2_mini_info(ulong, i8)`（信息，响应：u64、u8、u64、u16、u16、u16）
  - 23317 `cs_item2_mini_up_level(ulong, i8, ulong, i8)`（升级）
  - 23319 `cs_item2_mini_break(ulong)`（突破）
  - 23321 `cs_item2_mini_unlock(i8)`（解锁）
- 已实测 23315（23 字节数据协议：u64 回显 + u8 回显 + u64 + u16×3）；23316/23318/23320/23322 的读取序列已从反汇编取出。
- ✅ `scripts/迷你伙伴/迷你伙伴.py`；自动化待做。

### 8. 秘闻强化

- 游戏内：**秘闻 / 秘闻图腾**（`gui_main_secret.ccbi`「普通秘闻权限的」「图腾可获取次数」；`obj_secret_attr_unit1.ccbi`「当前未携带秘闻图腾」；`gui_secret_privilege.ccbi`「未开启秘闻权限」）。
- 协议：`PM_BlessManager`（gerBless）：
  - 24000 `cs_gerBless_info` → 30 字节数据协议（5×u16 开头，已实测有回包）
  - 24002 `cs_gerBless_up_ger(u8)` → 升星（码 1 已达最高星级 / 2 碎片不足）
  - 24004 `cs_gerBless_up_totem(u8)` → 图腾升级（码 0 升级成功 / 1 共鸣等级不足 / 2 材料不足）
  - 24006 / 24008 `life_evolution_info(ulong)` / `life_evolution(ulong)`
- 远古秘闻（`21100877 远古秘闻`）的另一组：25112 `cs_ancientMyth_normal_totem_up_level(ulong, vector<ulong>)`、25114 `alpha_totem_up_level`。
- ✅ `scripts/秘闻/秘闻.py`（info 实测 4 项 + 8 项 + 1 值；24002/24004 空号返回 03 升级失败）。

### 9. 自动扭蛋

- 游戏内：**召唤 / 扭蛋**（`gui_main_summon.ccbi`「扭蛋」、`gui_summon_one.ccbi`「恭喜主人获得」、`gui_summon_stamps.ccbi`「传奇扭蛋」）。
- 协议：`PM_CallShopInterface`（box shop，抽卡商店）：
  - 12020 `cs_box_shopboxdtl`（36 字节数据：含两个时间戳）
  - 12022 `cs_box_shop_view(int, i8)`（实测返回 03 →「您没有抽卡」）
  - 12024 `cs_box_shop_refresh(int, i8)`、12026 `cs_box_shop_get(int, i8)`（抽）、12028 `cs_box_free_get(int, int, int)`（免费抽）
- 另有 `PM_GoldenEggInterface` 的 `cs_goldenegg_open / smash`（砸金蛋，`21100717 砸金蛋`）与 `PM_VendingMachineManager` 226xx（自动贩卖机，`22603` 文案「当日抽卡/探宝/开箱/祈祷/投币 次数已达上限」）。
- ✅ `scripts/召唤商店/召唤商店.py`（12021 = 3 商店 × 3 个 u32 刷新时间，36 字节；12022 实测回 03「您没有抽卡」）。

### 10. 海洋占点

- 游戏内：**征服之岛**（`21000065 征服之岛报名成功`、`21000085 您加入了征服之岛的队列！`、`21100728 征服之岛`；
  `obj_conquest_count_myself.ccbi` / `obj_conquest_count_myteam.ccbi` 里就是「占点」两个字）。
- 协议：`PM_ConquestManager`（215xx）——和卡洛斯(148xx) 几乎一样的一套：
  - 21501 `sign`（报名）→ 21502（实测 `00 00000006` → 成功 + 剩余次数 6）；21507 `unrequest` → 00
  - 21505 `info` → 21506（**31 字节，与 14807/15501 同构**：已实测 次数 6 / 已用 1 / 可买 2 / 飞机等级 0 / 列表 3 个 [50,100,200] / 胜利气体 0 / 惩罚 0）
  - 21510 `war_base_info`（1 字节码）、21512 `role_dtl(int,int)`、21514 `move(i8)`、21516 `stop`、
    21520 `attack(int,int,i8)`、21522 `centre_occupy(i8)`、21524 `reborn`、21526 `replay(long)`、
    21534 `self`、21536 `get_rank`、21539 `talk(str)` / 21540 `get_talk`、21544 `use_plane_skill(u8,u32,u32)`、
    21550 `use_plane_laser(CCArray*)`、21503 `buy`、21507 `unrequest`、21518 `centre_dtl(i8)`
- ✅ `scripts/征服之岛/征服之岛.py`（info/sign/unrequest/buy/reborn/war-base/self/rank/move/stop/occupy/centre-dtl/attack/dtl/replay/talk/skill）；自动化待做（结构同卡洛斯）。

### 11. 自动抓精灵（用户补充）

- 游戏内：**精灵公园**（`obj_activity_newgerpark.ccbi`、`obj_map_newgerpark.ccbi`；`80820026 今日捕捉%s只精灵可领取奖励`）。
- 协议：`PM_NewParkManager`（旧名 PM_ParkManager）：
  - 23101 `cs_gerPark_info(u8)` → 23102（字段序列 u8 + 6×(u16,u32)：6 个格子，每格 精灵 id + 剩余时间之类）
  - 23105 `cs_gerPark_capture(u8, u8, ulong)` → 23106（3 个 u8：位置、结果码）
  - 23107 `cs_gerPark_refresh(u8)` / `cs_gerPark_refresh(SerBuffer*)` → 23108
  - 23109 `cs_gerPark_time(u8)` → 23110（u8 + u32 + u32 + u16）
- 实测：23101 u8=0 第一次请求超时（可能要在特定场景/带正确参数），需要再探。
- 待做。

## 优先级建议

1. **征服之岛 215xx**（海洋占点）：信息协议已解（和 14807 同构），最省力，收益直接。
2. **秘闻强化 24000/24004**：24000 只有 30 字节，解完就能写「一键升级图腾」。
3. **迷你伙伴 23315/23317/23319**：4 个协议，结构简单。
4. **精灵公园 231xx**（自动抓精灵）：要先搞清 23101 的参数/前置条件。
5. **自动扭蛋 120xx**：抽卡有消耗，写脚本加 `--yes` 保护。
6. **自动闯关 163xx / 236xx**：先实测 16301、23611 定哪一个才是「闯关」。
7. 粉宠 13801（CCArray 序列化）、神宠（号段未知）、精灵殿堂（232xx，候选未定）。


---

## 附：粉宠 / 神宠 能做什么（2026-12-23 17:1x 调研，暂不实现）

### 粉宠（pinkger）— 只有 2 个协议，都是「升星」

| 协议 | 作用 | 参数结构（反汇编 Write 序列） |
|---|---|---|
| 13801 `cs_pinkger_up_rank` | 粉宠升星 | u64 精灵 uid + u16 数量 + n×(u64 材料 uid, u64 数量) |
| 13821 `cs_pinkger_branch_up_rank` | 粉宠分支升星 | u64 精灵 uid + u16 分支 + u16 数量 + n×(u64, u64) |

- 实测（没有可升的粉宠）：13801 回 `02`；13821 回 `03` + 16 字节全 0（共 17B）。
- 文案表：13801 `other=参数错误`、13821 `other=未知错误`；成功码未知（要等有粉宠的号验证）。
- 周边：`21321001「【超级精灵】、【闪光精灵】、【粉宠精灵】才可以使用协调训练」`（协调训练是另一套协议）；
  `10678 cs_item_up_rank_pink`（PM_NodePinkEquipmentTrainEnhance，粉宠装备升星，另一模块）；`obj_pinkger_change.ccbi`。

### 神宠（alphager）

`obj_alphager_break_unit1.ccbi` 里直接印着「神宠」「神宠品阶」，所以 `alphager` = 神宠。
四块协议（都实测有回包，只是这个号没有神宠，数据全 0）：

- **本体 PM_AlphaGerManager 186xx**：18601 背包列表（timeout）、18605 属性(uid,i8)、18609/18611 上阵/下阵(uid,i8,i8)、
  18613 升级(uid)、18631 极巨化经验(uid,u16,u16)（`gui_alphager_dynamax.ccbi`「精灵可拥有极巨化变身能力」）、
  18615 突破信息(uid) / 18617 突破(uid,CCArray) / 18619~18628 突破排行与奖励。
- **神宠装备 187xx**：18701 背包、18707 镶嵌宝石、18709 穿戴、18711 强化消耗、18715 宝石强化（0=成功/1 未找到宝石/2 材料不足/3 满级）、
  18718 神装评级、18720 升星、18722 卸下、18725 灵化。
- **神赐锻造 10680 `cs_item_god_forge`**（`gui_main_*_god.ccbi`「神赐锻造」）：2 不是神装 / 3 精炼等级不足 / 4 传奇锻造等级不足 / 5 材料不足。
- **宝石/钻石圣杯 216xx**：21604/21606/21608 宝石穿戴/卸下；21611/21613/21615 钻石圣杯（信息/奉献/升级）。

> 结论：粉宠是「升星」小功能；神宠是一整套（升级/上阵/极巨化/突破/神装/锻造/宝石）。
> 暂时不做（离殇 2026-12-23 17:1x 说先放着），先继续别的协议。

---

## 附二：UU 助手脚本功能 20 项 现状比对（2026-12-23 17:4x）

离殇给的完整清单：精灵殿堂、自动飞机、一键闯关、一键扫荡、粉宠装备精炼/升星/充能、迷你伙伴进阶、
百变怪转换、批量扭蛋、一键天赋、一键晶体、神宠极巨化、海洋占点、神装洗灵、秘闻升级、暗金特训、
刷觉醒、纯晶洗练、协调训练、资质升级、无限进化。**全部要做，优先级提到最前。**

图例：✅ 已做（可用）/ ◐ 协议已做、自动化待做 / ✗ 未做（协议已定位）/ ❓ 未定位协议

| # | UU 功能 | 状态 | 对应协议（模块） | 我们的脚本 | 可自动化 |
|---|---|---|---|---|---|
| 1 | 自动飞机 | ✅ | 卡洛斯 148xx（PM_KarosManager） | `scripts/卡洛斯/卡洛斯自动.py`（实测跑通） | ✅ 已自动化 |
| 2 | 秘闻升级 | ◐ | 24001 info / 24002 up_ger / 24004 up_totem（PM_BlessManager） | `scripts/秘闻/秘闻.py` | ✅ 可（循环升级） |
| 3 | 迷你伙伴进阶 | ◐ | 23315 info / 23317 up_level / 23319 break / 23321 unlock | `scripts/迷你伙伴/迷你伙伴.py` | ✅ 可（循环） |
| 4 | 海洋占点 | ◐ | 征服之岛 215xx（PM_ConquestManager） | `scripts/征服之岛/征服之岛.py` | ✅ 可（同卡洛斯：读推送 + 换岛/攻击/占点） |
| 5 | 一键闯关 | ◐ | 无尽塔 236xx（PM_EndlessTowerManager：23601/23609/23616/23620…；163xx 战役整模块 timeout） | `scripts/无尽塔/无尽塔.py` | ✅ 可（循环挑战） |
| 6 | 精灵殿堂 | ◐ | 精灵图鉴 232xx 只开了 23210/23213/23222/23228（23201 等 timeout） | `scripts/精灵图鉴/精灵图鉴.py` | ✗ 查询类 |
| 7 | 批量扭蛋 | ◐ | 召唤商店 120xx（PM_CallShopInterface：12020/12022/12024/12026/12028） | `scripts/召唤商店/召唤商店.py` | ✅ 可（循环抽，耗道具） |
| 8 | 神宠极巨化 | ✗ | 18631 `cs_alphaGer_up_enormous_exp(u64,u16,u16)`（+18605 attr / 18613 level_up / 18609 up_fight） | — | ✅ 可 |
| 9 | 一键晶体 | ✗ | 21301 `cs_crystal_uplevel` / 21303 `cs_crystal_uprank` / 21306 `cs_crystal_info`（TK_GerManager） | — | ✅ 可 |
| 10 | 资质升级 | ✗ | 10496 `cs_ger_up_intelligence(u64,u64,u32)` / 10498 `cs_ger_intelligence_up_preview(u64)` | — | ✅ 可 |
| 11 | 无限进化 | ✗ | 13811 `cs_ger_infinite_info(u64)` / 13813 `rankup` / 13816 `preview`（PM_InfiniteEvolutionManager） | — | ✅ 可 |
| 12 | 刷觉醒 | ✗ | 20601 `cs_awake_ger` / 20603 `recast` / 20605 `exchange_skill` / 20608 `cancel_skill`（TK_GerManager） | — | ✅ 可 |
| 13 | 神装洗灵 | ✗ | 18725 `cs_alphaEquip_spirit`（PM_AlphaGerManager，神宠装备-灵化） | — | ✅ 可 |
| 14 | 纯晶洗练 | ✗ | 10690 `cs_zequip_refine_attr` / 10692 `refine` / 10693 `confirm_attr` / 10688 `advance`（PM_ZEquipManager，Z 装备/钥石/纯晶能量；返回码文案带「洗练」） | — | ✅ 可 |
| 15 | 一键天赋 | ✗ | 14601 `cs_talent_get_info`（880B）/ 14606 `talent_undo` / 14608 `talent_cooldown`（TK_RoleTalentManager；ccbi `gui_main_nature`「天赋」） | — | ✅ 可 |
| 16 | 暗金特训 | ✗ | 23501 `cs_special_training_info(u64)`（708B）/ 23503 refresh / 23505 fight / 23507 study（「特训成功」）/ 23509 retrieve（PM_SpecialTrainingManager） | — | ✅ 可 |
| 17 | 协调训练 | ✗ | 16601 `cs_trainerprof_info` / 16604 `cs_trainerprof_uplevel`（PM_TrainerProfManager；ccbi `gui_main_profession_coordination`）+ 16651 | — | ✅ 可 |
| 18 | 粉宠装备精炼/升星/充能 | ✗ | 10678 `cs_item_up_rank_pink`（升星，实测回 1B）；**精炼/充能协议未定位**（可能同一模块 PM_NodePinkEquipmentTrainEnhance） | — | ✅ 可（循环） |
| 19 | 一键扫荡 | ✗ | 候选 16312 `cs_xbattle_buy_quick`（文案：上次购买的有效期还未到 / 钻石不足 / 次数不足）；**163xx 整模块 timeout** | — | 视服务端是否开 |
| 20 | 百变怪转换 | ✅ | **18407 cs_ger2_exchange(u64 精灵uid, u32 目标精灵id)** —— 反汇编 PM_LayerGerExchangeMain::onSendProto 尾调用 TK_GerManager::cs_ger2_exchange；18408 码 1 才成功 | `scripts/百变怪转换/百变怪转换.py` | 一次性 |

### 自动化归类

- **已自动化**：自动飞机（卡洛斯）。
- **可自动化（循环读协议 + 调动作）**：海洋占点、一键闯关（无尽塔）、批量扭蛋、神宠极巨化、一键晶体、资质升级、
  无限进化、刷觉醒、神装洗灵、纯晶洗练、一键天赋、暗金特训、协调训练、粉宠装备、迷你伙伴进阶、秘闻升级。
- **只查数据**：精灵殿堂（232xx）。
- **一次性**：百变怪转换。
- **受服务端限制**：一键扫荡（163xx timeout）。

### 优先级（全要做，按这个顺序开）

- **P0（先做，包小 / 结构已确认）**：
  1. 一键晶体 21301/21303/21306 → 2. 资质升级 10496/10498 → 3. 无限进化 13811/13813/13816 →
  4. 刷觉醒 20601~20608 → 5. 一键天赋 14601/14606/14608 → 6. 纯晶洗练 10690/10692/10693/10688 →
  7. 神装洗灵 18725 → 8. 神宠极巨化 18631 → 9. 协调训练 16601/16604 → 10. 暗金特训 235xx → 11. 粉宠装备 10678 → 12. 批量扭蛋 120xx 批量逻辑
- **P1（协议就绪的自动化）**：海洋占点自动化（同卡洛斯写法）→ 无尽塔闯关自动化 → 秘闻/迷你伙伴循环升级
- **P2**：百变怪转换（先找协议）、一键扫荡（等服务端开）

### 性能顺手修

- `core/autodec.find_sc` 每次调用都对全量符号表做正则 + difflib → `tools/gen_todo_doc.py` 要 **244s**；
  加了 `_sc_index` / `_class_pool` 缓存后 **3.4s**（72×）。
- 新增 `tools/finish.py`：一条命令跑完 pyflakes + 单测 + 3 个文档重生成 + commit + push（约 8s；`--check-only` 1.7s）。
