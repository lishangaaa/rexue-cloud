# 热血精灵王 · 云端脚本（协议机器人）

私服 `net.crimoon.pm.quickgame` v9.9.90（Cocos2d-x 2.1.2 + libgame.so）的协议机器人。
已实测跑通：**HTTP 取票 → socket 登录 → 心跳 → 查询类协议**。

## 已实测通过（2026-12-23）

| 步骤 | 接口 | 说明 |
|---|---|---|
| 1 | `GET http://110.42.5.38:12380/loginquick?uid=&access_code=&...` | 返回 `accid / login_ticket / valid_time / server_list / age / login_history` |
| 2 | `GET /select?accid=&serverID=` | `{"result":0}` |
| 3 | TCP `110.42.5.38:9001` `cs_version(12301)` | 版本串 `9.9.8` |
| 4 | `cs_account_login(10001)` | 参数：accid(u32) + valid_time(u32) + uid + ticket + mac + login_history(u16) + devid + 0(u16) + qdevid + age(u32) |
| 5 | 登录响应 | 首字段 `u16`：1=成功，2=key错误，3=key超时 |
| 6 | `cs_role_info(10101)` | 已可拿到角色数据（209 字节） |

## 协议格式（实测）

```
发送（明文）:  u16 总长 | u8 0 | u16 proto | SerBuffer 参数
接收（压缩）:  u32 总长 | u8 1 | u32 解压后长度 | zlib 数据
               解压后 = u16 proto(响应) + SerBuffer 参数
响应号 = 请求号 + 1；SerBuffer 全大端；Write(ptr,len) = u16 len + bytes
```

## 区服选择

- 区服来自 `loginquick` 返回的 `server_list`（每行 `状态,名称,id,host,port`；私服是 测试服1..10 都指 110.42.5.38:9001）。
- 切换：改 `config/account.json` 的 `server_id`，或任意脚本加 `--server N`，或环境变量 `REXUE_SERVER=N`（`load_cred` 统一处理）。
- 注意：这 10 个区服实测数据完全相同（1 区和 10 区都是 role_id 100001 / 示例角色），区服号只是 `/select` 的参数。
- `scripts/账号/区服列表.py` 列出全部区服并标出当前。

## 配置

复制 `config/account.example.json` 为 `config/account.json` 填上账号数据（**不进 git**）。
`uid` / `access_code` 出自手机 `shared_prefs/rexue_shell.xml` 的 `account` / `token`；
`devid` = 登录包 uuid，`qdevid` = 32位设备 hash，`mac` 默认 `02:00:00:00:00:00`。

填了 `account` + `password` 后，每次 login 会先走 `POST /shell/auth/login` 刷新 access_code
（实测返回 `{result:0, uid, access_code, login_path}`），令牌过期也不用手动改。

## 目录

```
bot.py            常驻机器人：--once 跑一次每日；不加参数=心跳保活+跨天自动每日+断线重登
core/
  protocols.py     全量协议表（1339 个）+ 参数编码/调用/搜索（自动生成）
  parsers.py       响应解析（parse_role_info / parse_bag）
  serbuffer.py     SerBuffer 读写（u8/16/32/64/bytes/str）
  game_socket.py   游戏服 TCP 帧收发（含 zlib 解压）
  http_api.py      HTTP 登录 / 选服
  session.py       Session：登录 → 心跳 → 请求 → 重登
scripts/           按玩法分类的可运行脚本（文件名 = 它做的事）
  账号/角色信息.py        10101
  账号/服务器公告.py      10302
  账号/引导状态.py        10153
  账号/角色信息_可读.py   10101 + core/parsers.parse_role_info
  背包/背包列表.py        10601 → core/parsers.parse_bag（物品 id/数量/属性；-d 展开每条）
  道具/道具用途信息.py    10637
  宝石/宝石信息.py        10901
  邮件/邮件未读数.py      11420
  邮件/邮件列表.py        11401
  邮件/邮件领取.py        11406（已实测：10/10 成功，领完列表清零）
  日常/每日可领列表.py    11001
  日常/每日奖励领取.py    11005（已实测：11001 状态 00→01）
  日常/签到信息.py        16902
  日常/每日签到.py        16904（已实测：签到状态 0→1）
  日常/一键签到合集.py    16904/11949/11947/16217/21211/14801
  日常/每日一键.py        全部每日动作串一遍（含邮件领取）
  日常/签到扩展.py        16908 七天奖励 / 16912 月签到标记 / 16914 签到抽奖
  好友/一键送体力.py      11749（0=赠送失败 / 1=赠送成功）
  公会/公会信息.py        13317（字段自动编号）
  钓鱼/钓鱼信息.py        21801 / 21809（字段自动编号）
  钓鱼/钓鱼动作.py        open[1手/2自动] / close / pool / upgrade / buy / unlock / skin / info
  系统/协议单发.py        发任意协议：返回码文案 + 自动解码字段（--u8/--u16/--u32/--str/--raw）
  账号/区服列表.py        列出 loginquick 的 server_list 并标当前区服
  core/mailutil.py        邮件列表解析（parse_mails）
  core/fmt.py             返回码 → 客户端文案（code_line / ok_of）
  core/daily.py            每日一键公共逻辑（每日一键.py 与 bot.py 共用 DAILY_STEPS/run_daily）
  core/autodec.py         按 sc_ 的 Read* 顺序自动解码任意协议响应（协议单发用）
  抽卡/免费宝箱开启.py    12017（已实测：u8=1/2 返回 01 成功）
  好友/好友列表.py        11701
  活动/活动列表.py        11901
  邀请/邀请信息.py        11801
  竞技场/竞技场列表.py    10801
  竞技场/竞技场回放.py    10806
  竞技场/斗技场信息.py    10229
  神庙/神庙副本信息.py    9901
  神庙/神庙副本.py        info / refresh / get / use-ball / lock / tag / combine / pay（9902~9920 全字段解析）
  维度空间/维度空间.py    info / main / select / fight / add-attr / refresh-reward / roll / rank（23901~23923）
  友情竞赛/友情竞赛营地.py tents / plants / 种植 / 养动物 / 偷取 / 队伍 / Boss（227xx）
  拼图/拼图秘境.py        check / cube-reward / buy-count / enter / fight / move / cube-fight / stop（230xx）
  魂装/魂装.py            item / extra / refine / reforge / extract / fuse（248xx）
  古代神话/古代神话.py    refresh / slot-unlock / active-vip / choose / 图腾升级（251xx）
  魔法熔炉/魔法熔炉.py    info / short / time / box / do / exp（191xx）
  卡拉狄加/卡拉狄加.py    info / sign / buy / mov / attack / skill / replay …（155xx）
  双打/双打.py            sign / cancel / times-buy / roleinfo / rank / records / replay（212xx）
  卡洛斯/卡洛斯.py        info / season / sign / unrequest / buy / reborn / war-base / self / dtl / replay / skill（148xx）
  卡洛斯/卡洛斯自动.py    listen / auto：报名 → 监听 148xx 推送（玩家/矿点/导弹）→ 换岛(14822) → 同点位攻击(14824)→ 击杀
  觉醒/觉醒.py            awake / recast / exchange / cancel（206xx 刷觉醒）
  天赋/天赋.py            info / study / undo / cooldown（146xx 一键天赋）
  协调训练/协调训练.py    info / levelup（21720 / 21722 BalanceTrainer，真·协调训练）
  训练师/训练师.py        info / uplevel / battle-info（166xx trainerprof）
  神宠/神宠.py            attr / up-fight / level-up / enormous-exp / spirit（186xx/18725 神宠极巨化+神装洗灵）
  粉宠装备/粉宠装备.py    up-rank（10678 粉宠装备升星）
  纯晶洗练/纯晶洗练.py    refine-attr / refine / confirm / advance（10690/10692/10693/10688）
  召唤商店/召唤商店.py   …… + draw（12003 卡池 24001/24002/24100 draw_type=2）
  特训/特训.py            info / refresh / fight / study / retrieve（235xx 暗金特训）
  晶体/晶体.py            info / uplevel / uprank（213xx 晶体=一键晶体，uid 从 10447 或 10416 取）
  资质/资质升级.py        preview / up（10498 / 10496 资质）
  无限进化/无限进化.py    info / preview / rankup（13811 / 13816 / 13813）
  精灵图鉴/精灵图鉴.py    ger / timelimit / limit-reward / commit（232xx 精灵图鉴；其余协议 timeout）
  钓鱼/钓鱼比赛.py        info / open / close / rank / reward（221xx 钓鱼比赛）
  钓鱼/自动钓鱼.py        status / open / run：开自动钓鱼 → 咬钩窗口(ts_bite)自动收竿 → 循环
  商店/商店商品列表.py    10701 → 576 条（商店/商品/已购/限购/可买，按商店汇总）
  账号/服务器公告.py      10302 公告 / 10332 公告2 / 10334 版本号（中文摘要，-v 全文）
  系统/批量查询.py        一次登录批量发只读协议 + 自动解码（--module PM_MedalManager 整模块）
  系统/心跳测试.py        10013
  秘闻/秘闻.py            info / up-ger / up-totem / evo-info / evo（240xx 秘闻图腾）
  迷你伙伴/迷你伙伴.py    info / up-level / break / unlock（233xx）
  召唤商店/召唤商店.py     detail / view / refresh / get / free-get（120xx 扭蛋/抽卡）
  无尽塔/无尽塔.py        time / rank-reward / shop / tower-player / rank / fight / buy-fight / shop-buy（236xx）
  征服之岛/征服之岛.py     info / sign / unrequest / buy / reborn / war-base / self / move / attack / occupy / skill …（215xx 海洋占点）
docs/协议功能一览.md   全量 1339 协议按 214 个模块分组的功能表
docs/未解协议.md       19 个没解析出 proto 号的（HTTP 接口 / UI 转发）
docs/UU助手功能对应表.md  UU 助手 10 个功能 ↔ 游戏内系统/协议 对照（账号总览/精灵殿堂/自动飞机/闯关/迷你伙伴/秘闻强化/扭蛋/海洋占点/抓精灵）
tools/probe_all.py    全量协议测试（默认全部 1358 条 / --safe 只读 / --only 关键字 / --resume 续跑 / --variants 补测全1参数）
scripts/协议调用.py    统一 CLI：modules / list [关键词] / call <协议名> [参数...]
proto/
  proto_map.json   1358 个 cs_ 函数（1339 个已解析 proto 号 / 响应号 / 参数签名 / 写入序列）
  protocol_table.md 可读版协议总表
tools/
  dump_proto.py    从 libgame.so 静态导出 proto 表（capstone 反汇编）
  gen_protocol_table.py  由 proto_map.json 生成 protocol_table.md
  code_text.py     从 libgame.so 自动提取「返回码 → 客户端提示文案」→ proto/code_text.json
  gen_code_doc.py  由 code_text.json + 手工表重生成 docs/返回码文案表.md
  batch_call.py    一次登录批量发多条协议（调试/验证用）：batch_call.py 23901 23905:u8=1
  decode_resp.py   按 sc_xxx 的 Read* 序列自动解码某个协议的响应
  dis_proto.py     反汇编 sc_xxx，打印 Read/Write 调用序列
  make_report.py   把 probe_results/merged.json 生成 docs/全量探测结果.md
  finish.py        一键收尾：pyflakes + 单测 + 3 个文档重生成 + commit + push（~10s；--check-only 只校验）
  test_webscripts.js  webscripts 离线冒烟测试（node，用真实探测响应 mock）
tests/test_game_socket.py  半帧+超时不脱同步的回归测试
proto/
  code_text.json   382 个协议的 返回码 → 文案（tools/code_text.py 生成）
  lang/language_zh.ini  客户端语言表（数字文案键用）
docs/
  可用协议功能清单.md  能做什么（成功协议/未做脚本/超时）＋脚本覆盖对照表
  全量探测结果.md   2026-12-23 老号全量探测（1297 单元 / 974 收到响应）
  返回码文案表.md   全协议 返回码 → 中文提示 总表
```

## 运行

```bash
cd rexue-cloud
python3 "scripts/协议调用.py" modules          # 214 个模块
python3 "scripts/协议调用.py" call TK_RoleData::cs_role_info
python3 "scripts/账号/角色信息.py"
python3 "scripts/日常/每日一键.py"
python3 bot.py --once     # 只跑一次每日
python3 bot.py            # 常驻
```

## 全量探测（2026-12-23，老号）

`tools/probe_all.py --all --timeout 1.2` 对 1358 条 cs_ 去重后的 **1285 个请求单元**全发一遍：
- 收到响应 **974**（其中首字节 01 的成功类 ~178），超时无响应 ~319，无 proto 号 21 条
- 结果：`probe_results/merged.json`，可读版：`docs/全量探测结果.md`（按模块分组，带码文案）
- 返回码文案：`proto/code_text.json` + `core/parsers.py`，总表 `docs/返回码文案表.md`
- 成功码：默认 1；`code_text.json` 的 `ok` 字段自动推断（码 1 是失败文案而码 0 无文案 → 成功码 0，如 23907/23912/23919/14861…），
  手工特例 14801=0、21211=[1,2]；`is_ok()` / app.js `api.result()` 都按这个规则

## 已知限制 / 待做

- 61 个 cs_ 函数没静态解析出 proto 号（写法不同），后续可从抓包/反汇编补
- 已实测写操作：每日签到 16904（其余领取/抽卡/商店的写操作还没逐个验证，参数需按 proto 表补）
- access_code 过期后的刷新（壳账号重新登录）还没接，目前需从 rexue_shell.xml 重新取
- 单点登录：客户端在线时另一条连接会被顶（测试时先 `am force-stop` 客户端）

## 脚本助手 APK（app/）

`app/` 是 Android 客户端源码：WebView 界面 + Java 协议桥（`ProtoClient.java` 移植自 `core/`）。
- 输入账号密码 → 登录（shell auth → loginquick → select → socket 10001）
- 从 GitHub 拉脚本：走 `api.github.com` 的 contents 接口（raw.githubusercontent / jsdelivr 在设备网络被墙）
- 脚本源：仓库里 `webscripts/`（manifest.json + protos.json + *.js），脚本用 `api.call(proto, argsHex)` 调协议
- 构建：aapt2（termux arm64 版）在手机端做资源编译/link，PRoot 里 javac + d8 + apksigner
- 产物：`/storage/emulated/0/Download/minisapk/热血脚本助手_v1.apk`
