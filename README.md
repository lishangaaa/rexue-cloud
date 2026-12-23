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

## 目录（只保留 UU 助手 20 项，其余脚本已删）

```
core/
  protocols.py     全量协议表 + 参数编码/调用/搜索（自动生成）
  parsers.py       响应解析
  serbuffer.py     SerBuffer 读写（u8/16/32/64/bytes/str）
  game_socket.py   游戏服 TCP 帧收发（含 zlib 解压）
  http_api.py      HTTP 登录 / 选服
  session.py       Session：登录 → 心跳 → 请求 → 重登
  fmt.py           返回码 → 客户端文案（code_line / ok_of）
  autodec.py       按 sc_ 的 Read* 顺序自动解码响应
  karos_battle.py  卡洛斯战场推送解析（卡洛斯自动用）
scripts/           每项对应 UU 助手的一个功能
  卡洛斯/            自动飞机 148xx —— 卡洛斯.py / 卡洛斯自动.py（listen / auto）
  秘闻/              秘闻升级 240xx —— info / up-ger / up-totem / evo-info / evo
  迷你伙伴/          迷你伙伴进阶 233xx —— info / up-level / break / unlock
  征服之岛/          海洋占点 215xx —— info / sign / move / attack / occupy / skill …
  无尽塔/            一键闯关 236xx —— time / rank-reward / shop / fight / buy-fight / shop-buy
  精灵图鉴/          精灵殿堂 232xx —— ger / timelimit / limit-reward / commit
  召唤商店/          批量扭蛋 120xx + 12003 draw / gacha（卡池 24001 精灵 / 24002 装备 / 24100 神装）
  晶体/              一键晶体 213xx —— info / uplevel / uprank
  资质/              资质升级 104xx —— preview / up
  无限进化/          无限进化 138xx —— info / preview / rankup
  觉醒/              刷觉醒 206xx —— awake / recast / exchange / cancel
  神宠/              神宠极巨化 186xx + 神装洗灵 18725 —— attr / up-fight / level-up / enormous-exp / spirit
  纯晶洗练/          纯晶洗练 106xx —— refine-attr / refine / confirm / advance
  天赋/              一键天赋 146xx —— info / study / undo / cooldown
  特训/              暗金特训 235xx —— info / refresh / fight / study / retrieve
  协调训练/          协调训练 21720 / 21722 —— info / levelup
  粉宠装备/          粉宠装备 10678 —— up-rank（精炼/充能协议待定位）
  百变怪转换/        百变怪转换 18407 —— convert <uid> <目标精灵id>
  账号/              区服列表 / 角色信息 / 服务器公告（基础）
  系统/              协议单发 / 批量查询 / 心跳测试（调试）
docs/  协议功能一览 / 未解协议 / UU助手功能对应表 / UU助手网站逆向分析 / 返回码文案表 / 全量探测结果 / 可用协议功能清单
tools/ probe_all / batch_call / decode_resp / dis_proto / dump_proto / gen_* / finish.py / test_webscripts.js
proto/ proto_map.json / protocol_table.md / code_text.json / lang/language_zh.ini
tests/ test_game_socket.py / test_parsers.py
webscripts/  app 用的 JS 脚本源（这次不动，等 20 项做完再改）
app/         Android 脚本助手源码（这次不动，等 20 项做完再改）
```

## 运行

```bash
cd rexue-cloud
python3 "scripts/账号/角色信息.py"
python3 "scripts/卡洛斯/卡洛斯自动.py" auto          # 自动飞机
python3 "scripts/征服之岛/征服之岛.py" info           # 海洋占点
python3 "scripts/协调训练/协调训练.py" info           # 协调训练
python3 tools/finish.py --check-only                  # 校验 + 单测
python3 tools/finish.py "commit msg"                  # 校验 + 重生成文档 + commit + push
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

## 精灵王助手 APK（app/）

`app/` 是 Android 客户端源码（WebView 界面 + Java 协议桥），**20 项功能全部内嵌，不再从 GitHub 拉脚本**。
- `app/src/com/xq/rexue/ProtoClient.java`：登录链路（shell auth → loginquick → select → socket 10001）+ 协议调用
- `Bridge.java`：JS 接口 `bridge.getCfg/setCfg/login/logout/status/call/heartbeat`
- `MainActivity.java`：WebView 容器（深色状态栏 + 无缓存）
- `app/assets/`：`index.html`（连接卡 + 仪表盘 + 功能抽屉）、`style.css`（深色玻璃拟态）、`app.js`（20 项功能定义 + 渲染）
- 构建：`javac -source 8 -target 8 -bootclasspath /opt/android/android-36/android.jar -d app/build/classes app/src/com/xq/rexue/*.java`
  → `python3 tools/pack_app.py`（d8 出 classes.dex → 打进基线 APK 换 assets+dex → keytool 新 keystore `app/rexue3.jks` → apksigner 签名）
- 产物：`/storage/emulated/0/Download/minisapk/热血脚本助手_v5.apk`
