# 协议总表（libgame.so v9.9.90 静态导出）

共 1358 个 cs_ 函数，其中 1339 个解析出 proto 号；响应号 = 请求号 + 1。

| proto | 响应 | 模块 | 函数 | C++ 参数 | SerBuffer 写入序列 |
|---|---|---|---|---|---|
| 9801 | 9802 | PM_FaqNewManager | cs_questionnaire_info |  | WriteUINT32 |
| 9803 | 9804 | PM_FaqNewManager | cs_get_questionnaire |  |  |
| 9805 | 9806 | PM_FaqNewManager | cs_do_submit |  | WriteUINT16,WriteUINT32,WriteUINT16,Write,WriteUINT32 |
| 9810 | 9811 | PM_PlayerTitleManager | cs_role_newtitle_activate | unsigned short | WriteUINT16,WriteUINT16 |
| 9812 | 9813 | PM_PlayerTitleManager | cs_role_newtitle_inactivate | unsigned short | WriteUINT16,WriteUINT16 |
| 9815 | 9816 | TK_ShopManager | cs_role_newLimit_all |  |  |
| 9819 | 9820 | PM_SeeMoonManager | cs_seemoon_time |  |  |
| 9821 | 9822 | PM_SeeMoonManager | cs_seemoon_info |  |  |
| 9823 | 9824 | PM_SeeMoonManager | cs_seemoon_talk_shop | short | WriteUINT16 |
| 9826 | 9827 | PM_SeeMoonManager | cs_seemoon_talk_exchange | short, short | WriteUINT16,WriteUINT16 |
| 9828 | 9829 | PM_SeeMoonManager | cs_seemoon_hermetist_info |  |  |
| 9834 | 9835 | PM_CitySelectManager | cs_timeMechine_info |  |  |
| 9836 | 9837 | PM_CitySelectManager | cs_timeMechine_change | unsigned char | WriteUINT8 |
| 9901 | 9902 | PM_TempleReplicaManager | cs_templeReplica_info |  |  |
| 9904 | 9905 | PM_TempleReplicaManager | cs_templeReplica_use_ball | int, int | WriteUINT16,WriteUINT8 |
| 9906 | 9907 | PM_TempleReplicaManager | cs_templeReplica_set_lock | int, int, bool | WriteUINT8,WriteUINT8,WriteUINT8 |
| 9908 | 9909 | PM_TempleReplicaManager | cs_templeReplica_refresh | int | WriteUINT8 |
| 9910 | 9911 | PM_TempleReplicaManager | cs_templeReplica_combine | int, int | WriteUINT16,WriteUINT16 |
| 9912 | 9913 | PM_TempleReplicaManager | cs_templeReplica_get | int, int | WriteUINT8,WriteUINT8 |
| 9914 | 9915 | PM_TempleReplicaManager | cs_templeReplica_pay |  |  |
| 9919 | 9920 | PM_TempleReplicaManager | cs_templereplica_choose_up_tag | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 10001 | 10002 | TK_LayerFirstLogin | cs_account_login |  | WriteUINT32,WriteUINT32,Write,Write,Write,WriteUINT16,Write,WriteUINT16,Write,WriteUINT32 |
| 10001 | 10002 | TK_SceneLoading | cs_account_login |  | WriteUINT32,WriteUINT32,Write,Write,Write,WriteUINT16,Write,WriteUINT16,Write,WriteUINT32 |
| 10003 | 10004 | TK_SceneRoleCreate | cs_account_create |  | Write,WriteUINT8 |
| 10013 | 10014 | cocos2d::extension::SocketHeartBit | cs_account_heart |  |  |
| 10013 | 10014 | cocos2d::extension::SocketHeartBit | cs_autoconnect |  |  |
| 10016 | 10017 | TK_SceneRoleCreate | cs_rolename_check | char const* | Write |
| 10018 | 10019 | PM_GuideFightManager | cs_account_demo | unsigned char, unsigned char, unsigned short | WriteUINT8,WriteUINT8,WriteUINT16 |
| 10020 | 10021 | PM_ClassicServerManager | cs_account_classic_server |  |  |
| 10023 | 10024 | PM_ClassicServerManager | cs_account_classic_server_rewardinfo |  |  |
| 10025 | 10026 | PM_ClassicServerManager | cs_account_classic_server_switch |  |  |
| 10029 | 10030 | PM_PlayerTitleManager | cs_account_title_progress |  |  |
| 10101 | 10102 | TK_RoleData | cs_role_info |  |  |
| 10105 | 10106 | TK_LayerRoleDetail | cs_role_buy_energy | unsigned char | WriteUINT8 |
| 10105 | 10106 | TK_RoleData | cs_role_buy_energy | unsigned char | WriteUINT8 |
| 10124 | 10125 | TK_RoleData | cs_role_setting |  |  |
| 10126 | 10127 | TK_MoneyEevntManager | cs_role_get_energy | unsigned char | WriteUINT8 |
| 10128 | 10129 | TK_RoleData | cs_role_buy_coin_value |  |  |
| 10132 | 10133 | PM_FeedBackInterface | cs_role_suggest_open |  |  |
| 10134 | 10135 | PM_FeedBackInterface | cs_role_suggest | char const*, char const* | Write,Write |
| 10136 | 10137 | TK_TutorialManager | cs_role_log_guide_state | unsigned short | WriteUINT16 |
| 10138 | 10139 | TK_RoleData | cs_role_multi_buy_energy | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 10141 | 10142 | TK_RoleData | cs_is_under_examin |  |  |
| 10144 | 10145 | PM_ExcluEquipManager | cs_exclue_equip_flag |  |  |
| 10147 | 10148 | PM_ZoomMapManager | cs_role_big_map_key | unsigned int, bool | WriteUINT32 |
| 10150 | 10151 | TK_RoleData | cs_role_challengegod_info |  |  |
| 10150 | 10151 | TK_RoleData | cs_role_push_setting | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 10153 | 10154 | TK_TutorialManager | cs_role_get_guide_state |  |  |
| 10155 | 10156 | TK_TutorialManager | cs_role_set_guide_state | unsigned short | WriteUINT16 |
| 10157 | 10158 | PM_ChangeHead | cs_role_change_head | unsigned int | WriteUINT32 |
| 10159 | 10160 | TK_RoleData | cs_role_change_location |  | Write |
| 10161 | 10162 | TK_RoleData | cs_generalteam_role_logout |  |  |
| 10161 | 10162 | TK_RoleData | cs_role_teampktimes_info |  |  |
| 10165 | 10166 | TK_RoleData | cs_role_do_transmigration |  |  |
| 10167 | 10168 | TK_RoleData | cs_role_can_transmigration |  |  |
| 10170 | 10171 | PM_PlayerTitleManager | cs_role_newtitle |  |  |
| 10174 | 10175 | PM_PlayerTitleManager | cs_role_newtitle_equip | unsigned short | WriteUINT16 |
| 10180 | 10181 | TK_RoleData | cs_role_token | char const* | Write |
| 10182 | 10183 | PM_LayerSelectMonster | cs_role_select_ger | unsigned short | WriteUINT16 |
| 10182 | 10183 | TK_SceneRoleCreate | cs_role_select_ger |  | WriteUINT16 |
| 10184 | 10185 | TK_SceneStory | cs_role_demo_fight |  | WriteUINT8 |
| 10190 | 10191 | TK_RoleData | cs_role_pay_ios | char const*, char const* | Write,WriteUINT32,Write,Write,WriteUINT8 |
| 10192 | 10193 | TK_RoleData | cs_role_pay_91 | char const*, int, char const* | Write,WriteUINT32,Write,Write |
| 10201 | 10202 | PM_AbsolvedInterface | cs_battle_progress |  |  |
| 10203 | 10204 | PM_AbsolvedInterface | cs_battle_info | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 10206 | 10207 | PM_AbsolvedInterface | cs_battle_challenge | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 10206 | 10207 | PM_LayerAbsolvedIland | cs_battle_challenge | unsigned char, unsigned short |  |
| 10206 | 10207 | PM_LayerDungeonUnit | cs_battle_challenge | unsigned char, unsigned short |  |
| 10208 | 10209 | PM_LayerDungeonUnit | cs_battle_perfect_reward |  | WriteUINT16 |
| 10217 | 10218 | PM_ChapterInterface | cs_battle_star_reward | short, short | WriteUINT16,WriteUINT16 |
| 10219 | 10220 | PM_ChapterInterface | cs_battle_reset_dungeon | signed char, short | WriteUINT8,WriteUINT16 |
| 10223 | 10224 | TK_RoleData | cs_battle_world |  |  |
| 10225 | 10226 | PM_AbsolvedInterface | cs_battle_obtain_boss_reward | unsigned char, unsigned short, unsigned short | WriteUINT8,WriteUINT16,WriteUINT16 |
| 10227 | 10228 | PM_AbsolvedInterface | cs_battle_get_boss_reward_info | unsigned char, unsigned short, unsigned short | WriteUINT8,WriteUINT16,WriteUINT16 |
| 10229 | 10230 | PM_DojangManager | cs_battle_dojang_info |  |  |
| 10231 | 10232 | PM_DojangManager | cs_battle_dojang_fight | int | WriteUINT8 |
| 10233 | 10234 | PM_DojangManager | cs_battle_dojang_harvest | int | WriteUINT8 |
| 10235 | 10236 | PM_DojangManager | cs_battle_dojang_buy | int | WriteUINT32 |
| 10238 | 10239 | PM_AbsolvedInterface | cs_battle_elite |  |  |
| 10241 | 10242 | PM_AbsolvedInterface | cs_battle_elite_get | unsigned short | WriteUINT16 |
| 10243 | 10244 | PM_AbsolvedInterface | cs_battle_elite_refresh | unsigned short | WriteUINT16 |
| 10302 | 10303 | TK_PublicNoticeData | cs_message_notice |  | WriteUINT32 |
| 10332 | 10333 | TK_PublicNoticeData | cs_message_notice2 |  |  |
| 10334 | 10335 | TK_PublicNoticeData | cs_message_notice2_info |  |  |
| 10401 | 10402 | TK_GerManager | cs_ger_info |  |  |
| 10407 | 10408 | PM_LayerGeneralItemList | cs_ger_standup | unsigned long |  |
| 10407 | 10408 | TK_TeamData | cs_ger_standup | unsigned char, unsigned long | WriteUINT8,WriteUINT64 |
| 10409 | 10410 | TK_TeamData | cs_ger_move_pos | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 10411 | 10412 | TK_TeamData | cs_ger_pos_list |  |  |
| 10414 | 10415 | TK_GerManager | cs_ger_sell |  | WriteUINT16 |
| 10416 | 10417 | PM_LayerGerDetail | cs_ger_detail | long |  |
| 10416 | 10417 | TK_GerManager | cs_ger_detail | long, bool | WriteUINT64 |
| 10419 | 10420 | TK_TeamData | cs_ger_view_other | unsigned int, unsigned short | WriteUINT32,WriteUINT16,WriteUINT8 |
| 10422 | 10423 | TK_GerManager | cs_ger_eat | unsigned long, unsigned int, unsigned int | WriteUINT64,WriteUINT32,WriteUINT32 |
| 10424 | 10425 | TK_GerManager | cs_ger_up_rank | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10428 | 10429 | PM_GerSkinManager | cs_ger_skin_list | unsigned long | WriteUINT64 |
| 10432 | 10433 | PM_NewTeamManager | cs_ger_set_icon | signed char, signed char | WriteUINT16,WriteUINT8,WriteUINT8 |
| 10434 | 10435 | PM_NewTeamManager | cs_ger_buy_tag | signed char | WriteUINT8 |
| 10436 | 10437 | PM_NewTeamManager | cs_ger_set_tag | signed char | WriteUINT8,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT16,WriteUINT8,WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT8 |
| 10438 | 10439 | PM_NewTeamManager | cs_ger_change_tag | signed char | WriteUINT8 |
| 10442 | 10443 | PM_SpriteKingInterface | cs_ger_view_other_dtl | unsigned int, unsigned short | WriteUINT32,WriteUINT16,WriteUINT8 |
| 10442 | 10443 | TK_TeamData | cs_ger_view_other_dtl | unsigned int, unsigned short | WriteUINT32,WriteUINT16,WriteUINT8 |
| 10447 | 10448 | PM_NewTeamManager | cs_ger_saved_tag | signed char | WriteUINT8 |
| 10450 | 10451 | TK_TeamData | cs_ger_lieu_pos_list |  |  |
| 10459 | 10460 | TK_TeamData | cs_ger_lieu_info_list |  |  |
| 10475 | 10476 | PM_LayerGerRestore | cs_ger_down_rank | unsigned long | WriteUINT64 |
| 10477 | 10478 | PM_LayerGeneralItemList | cs_ger_unload | unsigned long |  |
| 10477 | 10478 | TK_TeamData | cs_ger_unload | unsigned char | WriteUINT8 |
| 10479 | 10480 | PM_ComposeMgr | cs_ger_mirror_info |  |  |
| 10481 | 10482 | PM_ComposeMgr | cs_ger_mirror_convert | long | WriteUINT64 |
| 10483 | 10484 | PM_ComposeMgr | cs_ger_mirror_commit | signed char | WriteUINT8 |
| 10486 | 10487 | PM_GerSkinManager | cs_ger_skin_select | unsigned long, int | WriteUINT64,WriteUINT32 |
| 10486 | 10487 | TK_GerManager | cs_ger_set_body | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 10488 | 10489 | TK_GerManager | cs_ger_second_up_rank | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT64,WriteUINT64 |
| 10490 | 10491 | TK_GerManager | cs_ger_batch_uprank | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT64,WriteUINT64 |
| 10492 | 10493 | TK_GerManager | cs_ger_second_transmigration | unsigned long | WriteUINT64 |
| 10494 | 10495 | PM_LayerLightGerEat | cs_ger_transform_blink | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10496 | 10497 | PM_GerSkinManager | cs_ger_skin_unlock | unsigned long, int | WriteUINT64,WriteUINT32 |
| 10496 | 10497 | TK_GerManager | cs_ger_up_intelligence | unsigned long, unsigned long, unsigned int | WriteUINT64,WriteUINT64,WriteUINT32 |
| 10498 | 10499 | TK_GerManager | cs_ger_intelligence_up_preview | unsigned long | WriteUINT64 |
| 10530 | 10531 | TK_RoleData | cs_explore_free |  |  |
| 10601 | 10602 | ItemManager | cs_item_bag |  |  |
| 10604 | 10605 | ItemManager | cs_item_equip |  |  |
| 10607 | 10608 | ItemManager | cs_item_sell |  | WriteUINT16 |
| 10609 | 10610 | ItemManager | cs_item_down_equip | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 10611 | 10612 | ItemManager | cs_item_up_equip | unsigned long, unsigned char, unsigned long, unsigned long | WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT64 |
| 10617 | 10618 | ItemManager | cs_item_use | unsigned long, unsigned int | WriteUINT64,WriteUINT32 |
| 10620 | 10621 | ItemManager | cs_item_reinforce | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10622 | 10623 | ItemManager | cs_item_max_reinforce | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10622 | 10623 | PM_LayerAllItemEnhance | cs_item_max_reinforce |  |  |
| 10625 | 10626 | ItemManager | cs_item_up_rank | unsigned long, unsigned long, unsigned long, unsigned long | WriteUINT64,WriteUINT64,WriteUINT64,WriteUINT64 |
| 10629 | 10630 | PM_ExcluEquipManager | cs_exclue_equip_levelup | unsigned long, unsigned int, unsigned short | WriteUINT64,WriteUINT32,WriteUINT16 |
| 10631 | 10632 | ItemManager | cs_item_compound | unsigned short | WriteUINT16 |
| 10633 | 10634 | ItemManager | cs_item_eat | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT64,WriteUINT16,WriteUINT64 |
| 10633 | 10634 | TK_LayerTreasureEnhance | cs_item_eat_rank | cocos2d::CCObject* |  |
| 10637 | 10638 | ItemManager | cs_item_use_info |  |  |
| 10640 | 10641 | ItemManager | cs_item_auto_up_equip | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 10642 | 10643 | ItemManager | cs_stone_eat | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT64,WriteUINT16,WriteUINT64 |
| 10644 | 10645 | ItemManager | cs_item_decompose | cocos2d::CCArray* | WriteUINT16,WriteUINT8,WriteUINT64 |
| 10647 | 10648 | ItemManager | cs_item_decompose_by_money |  |  |
| 10649 | 10650 | ItemManager | cs_item_decompose_again |  | WriteUINT64 |
| 10651 | 10652 | ItemManager | cs_item_decompose_by_money_cost |  |  |
| 10653 | 10654 | ItemManager | cs_item_decompose_again_cost |  |  |
| 10655 | 10656 | ItemManager | cs_item_enchant | unsigned char, unsigned long, unsigned long | WriteUINT8,WriteUINT64,WriteUINT64 |
| 10658 | 10659 | ItemManager | cs_item_x_get | bool, unsigned short, cocos2d::CCArray*, unsigned long | WriteUINT16,WriteUINT16,WriteUINT64 |
| 10660 | 10661 | PM_LayerItemRestore | cs_item_down_rank | unsigned long | WriteUINT64,WriteUINT64 |
| 10660 | 10661 | PM_NodeEquipmentTrainRestore | cs_item_down_rank | unsigned long | WriteUINT64,WriteUINT64 |
| 10662 | 10663 | ItemManager | cs_item_pft_uprank | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT64,WriteUINT16,WriteUINT64 |
| 10664 | 10665 | ItemManager | cs_item_stone_uprank | unsigned long, unsigned long, unsigned long | WriteUINT64,WriteUINT64,WriteUINT64 |
| 10667 | 10668 | ItemManager | cs_item_auto_max_reinforce_for_ger | unsigned long, bool | WriteUINT64,WriteUINT8 |
| 10667 | 10668 | PM_LayerAllItemEnhance | cs_item_auto_max_reinforce_for_ger |  |  |
| 10670 | 10671 | ItemManager | cs_item_make_legend | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10672 | 10673 | ItemManager | cs_legend_uprank | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10674 | 10675 | ItemManager | cs_item_stone_legend | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10676 | 10677 | PM_ItemComposeManager | cs_item_composite | int | WriteUINT16 |
| 10678 | 10679 | PM_NodePinkEquipmentTrainEnhance | cs_item_up_rank_pink | unsigned long, unsigned long, unsigned short, int | WriteUINT64,WriteUINT64,WriteUINT16,WriteUINT32 |
| 10680 | 10681 | ItemManager | cs_item_god_forge | unsigned long, unsigned long | WriteUINT64,WriteUINT64 |
| 10685 | 10686 | PM_SpecialSkillManager | cs_item_exchange | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 10688 | 10689 | PM_ZEquipManager | cs_zequip_advance | unsigned long, unsigned long*, unsigned short, unsigned long | WriteUINT64,WriteUINT16,WriteUINT64,WriteUINT64 |
| 10690 | 10691 | PM_ZEquipManager | cs_zequip_refine_attr | unsigned long | WriteUINT64 |
| 10692 | 10693 | PM_ZEquipManager | cs_zequip_refine | unsigned long, unsigned char, unsigned char | WriteUINT64,WriteUINT8,WriteUINT8 |
| 10693 | 10694 | PM_ZEquipManager | cs_zequip_confirm_attr | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 10695 | 10696 | PM_PotionManager | cs_role_drug_list |  |  |
| 10701 | 10702 | TK_ShopManager | cs_shop_buy_num |  |  |
| 10704 | 10705 | TK_ShopManager | cs_shop_buy | unsigned short, unsigned short, unsigned short | WriteUINT16,WriteUINT16,WriteUINT16 |
| 10710 | 10711 | TK_ShopManager | cs_shop_encounter |  |  |
| 10720 | 10721 | TK_ShopManager | cs_shop_refresh | unsigned short | WriteUINT16 |
| 10722 | 10723 | TK_ShopManager | cs_shop_family_limit_info |  |  |
| 10724 | 10725 | TK_ShopManager | cs_shop_family_lilmit_buy | signed char | WriteUINT8 |
| 10727 | 10728 | TK_ShopManager | cs_shop_seed |  |  |
| 10732 | 10733 | TK_ShopManager | cs_shop_set_pay_type | unsigned int, unsigned int, std::vector<unsigned int, std::allocator<unsigned int> >& | WriteUINT32,WriteUINT32,WriteUINT16,WriteUINT32 |
| 10801 | 10802 | TK_DataPVPManager | cs_pvp_get_list |  |  |
| 10804 | 10805 | TK_DataPVPManager | cs_pvp_fight | unsigned int, unsigned short | WriteUINT32,WriteUINT16 |
| 10806 | 10807 | PM_Championship | cs_pvp_get_first_eight_replays |  |  |
| 10806 | 10807 | TK_PvpTable | cs_pvp_get_first_eight_replays |  |  |
| 10809 | 10810 | PM_Championship | cs_pvp_eight_replay | unsigned long | WriteUINT64 |
| 10809 | 10810 | TK_PvpTable | cs_pvp_eight_replay | unsigned long | WriteUINT64 |
| 10811 | 10812 | TK_DataPVPManager | cs_pvp_free_fight | int, int, std::basic_string<char, std::char_traits<char>, std::allocator<char> > | WriteUINT32,WriteUINT32 |
| 10813 | 10814 | TK_DataPVPManager | cs_pvp_get_free_fight_level |  |  |
| 10901 | 10902 | PM_StoneWarData | cs_stone_info |  |  |
| 10901 | 10902 | PM_StoneWarInterface | cs_stone_info |  |  |
| 10934 | 10935 | PM_StoneWarData | cs_plunder_compose | int | WriteUINT32 |
| 10936 | 10937 | PM_LayerStoneWarFight | cs_plunder_get_target |  |  |
| 10936 | 10937 | PM_LayerStoneWarMain | cs_plunder_get_target | int |  |
| 10936 | 10937 | PM_StoneWarData | cs_plunder_get_target | int, int | WriteUINT32,WriteUINT32 |
| 10939 | 10940 | PM_LayerStoneWarFight | cs_plunder_fight |  | WriteUINT32,WriteUINT16,WriteUINT8 |
| 10941 | 10942 | PM_LayerStoneWarMain | cs_use_protect |  |  |
| 10941 | 10942 | PM_StoneWarData | cs_use_protect |  |  |
| 10943 | 10944 | PM_LayerStoneWarFight | cs_buy_attacktime |  |  |
| 10943 | 10944 | PM_LayerStoneWarMain | cs_buy_attacktime |  |  |
| 10943 | 10944 | PM_StoneWarData | cs_buy_attacktime |  |  |
| 10946 | 10947 | PM_LayerStoneWarFight | cs_plunder_fight_ten |  | WriteUINT32,WriteUINT16,WriteUINT8 |
| 10949 | 10950 | TK_RoleData | cs_plunder_protecttime |  |  |
| 10951 | 10952 | PM_StoneWarData | cs_plunder_multi_compose | int, signed char | WriteUINT32,WriteUINT8 |
| 11001 | 11002 | ItemManager | cs_daily_get_list |  |  |
| 11005 | 11006 | ItemManager | cs_daily_draw | unsigned char | WriteUINT8 |
| 11201 | 11202 | TK_EventManager | cs_hula_open |  |  |
| 11201 | 11202 | TK_NodeHuLao | cs_hula_open | cocos2d::CCObject* |  |
| 11201 | 11202 | TK_NodeHuLaoPreReport | cs_hula_open |  |  |
| 11204 | 11205 | TK_EventManager | cs_hula_close |  |  |
| 11205 | 11206 | TK_EventManager | cs_hula_buff | int | WriteUINT8 |
| 11211 | 11212 | TK_EventManager | cs_hula_last_info |  | WriteUINT32 |
| 11211 | 11212 | TK_NodeHuLao | cs_hula_last_info |  | WriteUINT32 |
| 11216 | 11217 | TK_EventManager | cs_hula_cur_info |  |  |
| 11216 | 11217 | TK_NodeHuLao | cs_hula_cur_info |  |  |
| 11231 | 11232 | TK_EventManager | cs_hula_fight |  |  |
| 11231 | 11232 | TK_NodeHuLao | cs_hula_fight |  |  |
| 11241 | 11242 | TK_EventManager | cs_hula_reborn |  |  |
| 11250 | 11251 | TK_EventManager | cs_hula_open_time |  |  |
| 11301 | 11302 | TK_EventManager | cs_hron_info |  |  |
| 11301 | 11302 | TK_LayerHuaRong | cs_huarong_info |  |  |
| 11304 | 11305 | TK_EventManager | cs_hron_info_on |  |  |
| 11304 | 11305 | TK_LayerHuaRong | cs_hron_info_on |  |  |
| 11311 | 11312 | TK_EventManager | cs_hron_last_rank_list | unsigned char | WriteUINT8 |
| 11313 | 11314 | TK_EventManager | cs_hron_cur_rank_list | unsigned char | WriteUINT8 |
| 11321 | 11322 | PM_NodeHuaRongBuff | cs_hron_buy | unsigned char, unsigned short |  |
| 11321 | 11322 | TK_EventManager | cs_hron_buy | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 11331 | 11332 | TK_EventManager | cs_hron_fight | unsigned char | WriteUINT8 |
| 11331 | 11332 | TK_NodeHuaRong | cs_hron_fight | unsigned char | WriteUINT8 |
| 11351 | 11352 | TK_EventManager | cs_hron_rank |  |  |
| 11360 | 11361 | TK_EventManager | cs_hron_open_time |  |  |
| 11370 | 11371 | TK_EventManager | cs_hron_succ_reward |  |  |
| 11373 | 11374 | TK_EventManager | cs_hron_select | unsigned char | WriteUINT8 |
| 11373 | 11374 | TK_LayerHuaRong | cs_hron_select | unsigned char | WriteUINT8 |
| 11375 | 11376 | TK_EventManager | cs_hron_pass |  |  |
| 11377 | 11378 | TK_LayerHuarongReward | cs_hron_reward_view |  | WriteUINT8,WriteUINT16 |
| 11401 | 11402 | TK_MailData | cs_mail_info | kmMailsTable | WriteUINT8,WriteUINT64 |
| 11406 | 11407 | TK_MailData | cs_mail_draw_reward | long | WriteUINT64 |
| 11408 | 11409 | TK_MailData | cs_mail_delete | long | WriteUINT64,WriteUINT8 |
| 11410 | 11411 | TK_MailData | cs_mail_new | sNewMail& | WriteUINT32,WriteUINT16,WriteUINT16 |
| 11420 | 11421 | TK_MailData | cs_mail_unread_num |  |  |
| 11430 | 11431 | TK_MailData | cs_mail_more | kmMailsTable | WriteUINT8,WriteUINT64 |
| 11440 | 11441 | TK_MailData | cs_mail_agree_friend | long | WriteUINT64 |
| 11444 | 11445 | TK_MailData | cs_mail_invite_operate | long, signed char | WriteUINT64,WriteUINT8 |
| 11448 | 11449 | PM_FaqManager | cs_mail_canvass_info |  |  |
| 11450 | 11451 | PM_FaqManager | cs_mail_get_question | unsigned int | WriteUINT32 |
| 11452 | 11453 | PM_FaqManager | cs_mail_do_select | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 11501 | 11502 | TK_MailData | cs_hist_get_list | kmMailsTable | WriteUINT8,WriteUINT64 |
| 11510 | 11511 | TK_MailData | cs_hist_more | kmMailsTable | WriteUINT64,WriteUINT8 |
| 11520 | 11521 | TK_MailData | cs_hist_replay | kmMailsTable, unsigned long | WriteUINT64,WriteUINT8 |
| 11601 | 11602 | TK_DataShowPic | cs_gather_get_list | unsigned char | WriteUINT8 |
| 11604 | 11605 | PM_PokedexManager | cs_gather_manual_info_for_tag | unsigned char | WriteUINT8 |
| 11609 | 11610 | PM_PokedexManager | cs_gather_manual_info |  |  |
| 11611 | 11612 | PM_PokedexManager | cs_gather_manual_collect_draw | unsigned int | WriteUINT32 |
| 11701 | 11702 | TK_FriendManager | cs_friend_get_list | unsigned char | WriteUINT8 |
| 11706 | 11707 | TK_FriendManager | cs_friend_get_add_list |  |  |
| 11708 | 11709 | TK_FriendManager | cs_friend_add | unsigned int | WriteUINT32 |
| 11720 | 11721 | TK_FriendManager | cs_friend_explore | std::basic_string<char, std::char_traits<char>, std::allocator<char> > | Write |
| 11730 | 11731 | TK_FriendManager | cs_friend_delete | unsigned char, unsigned int | WriteUINT8,WriteUINT32 |
| 11730 | 11731 | TK_LayerFriend | cs_friend_delete |  |  |
| 11741 | 11742 | TK_FriendManager | cs_friend_send_energy | unsigned int | WriteUINT32 |
| 11744 | 11745 | TK_FriendManager | cs_friend_give_energy | int, unsigned int* | WriteUINT16,WriteUINT32 |
| 11747 | 11748 | TK_FriendManager | cs_friend_give_all_enargy |  |  |
| 11747 | 11748 | TK_LayerFriend | cs_friend_give_all_enargy |  |  |
| 11749 | 11750 | TK_FriendManager | cs_friend_send_all_enargy |  |  |
| 11801 | 11802 | TK_RoleData | cs_invite_info |  |  |
| 11810 | 11811 | WeiboManager | cs_invite_bind_weibo |  |  |
| 11820 | 11821 | TK_LayerInviteHelp | cs_invite_input_invite_code | char const* | Write |
| 11830 | 11831 | TK_LayerInviteHelp | cs_invite_list |  |  |
| 11901 | 11902 | TK_LayerAllEvent | cs_activity_get_list |  |  |
| 11901 | 11902 | TK_MoneyEevntManager | cs_activity_get_list |  |  |
| 11910 | 11911 | TK_LayerAllEvent | cs_activity_info | unsigned int | WriteUINT32 |
| 11910 | 11911 | TK_MoneyEevntManager | cs_activity_info | unsigned int | WriteUINT32 |
| 11920 | 11921 | PM_PanicBuy2Manager | cs_activity_draw | unsigned int, unsigned short | WriteUINT32,WriteUINT16,WriteUINT32,WriteUINT16,WriteUINT16 |
| 11920 | 11921 | TK_LayerEventUnit | cs_activity_draw | unsigned int, unsigned short |  |
| 11920 | 11921 | TK_LayerEventUnit | cs_activity_draw2 | unsigned int, unsigned short |  |
| 11920 | 11921 | TK_MoneyEevntManager | cs_activity_draw | unsigned int, unsigned short | WriteUINT32,WriteUINT16,WriteUINT32,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT8,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT32,WriteUINT16,WriteUINT16 |
| 11920 | 11921 | TK_NewLayerEventUnit | cs_activity_draw | unsigned int, unsigned short |  |
| 11920 | 11921 | TK_NewLayerEventUnit | cs_activity_draw2 | unsigned int, unsigned short |  |
| 11943 | 11944 | TK_MoneyEevntManager | cs_activity_energy |  |  |
| 11945 | 11946 | TK_MoneyEevntManager | cs_activity_sign_emperor_info |  |  |
| 11947 | 11948 | TK_MoneyEevntManager | cs_activity_sign_get_reward |  |  |
| 11949 | 11950 | TK_MoneyEevntManager | cs_activity_sign_up |  |  |
| 11951 | 11952 | TK_GiftMoneyManager | cs_activity_rebate_info |  |  |
| 11951 | 11952 | TK_GiftMoneyManager | cs_onLoading_Scene |  |  |
| 11955 | 11956 | TK_GiftMoneyManager | cs_activity_rebate_get_reward | unsigned char | WriteUINT8 |
| 11959 | 11960 | TK_LevelMatchManager | cs_activity_levelRank_open |  |  |
| 11962 | 11963 | TK_LevelMatchManager | cs_activity_levelRank_refresh |  |  |
| 11964 | 11965 | PM_ChargeInterface | cs_activity_get_payExt_info |  |  |
| 11965 | 11966 | PM_VIPShopInterface | cs_activity_vip_shop |  |  |
| 11968 | 11969 | PM_VIPShopInterface | cs_activity_vip_shop_buy | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 11971 | 11972 | TK_RoleData | cs_activity_first_pay |  |  |
| 11974 | 11975 | PM_ConsumeRebackInteface | cs_activity_consume_reback |  |  |
| 11977 | 11978 | PM_ConsumeRebackInteface | cs_activity_consume_state |  |  |
| 11979 | 11980 | PM_MoreEnergyInterface | cs_activity_energy_pac_info |  |  |
| 11981 | 11982 | PM_MoreEnergyInterface | cs_activity_energy_pac_use |  |  |
| 11983 | 11984 | TK_RoleData | cs_activity_first_pay_draw | unsigned char | WriteUINT8 |
| 11985 | 11986 | PM_PanicBuy2Manager | cs_activity_panicbuying_detail | unsigned int | WriteUINT32 |
| 12001 | 12002 | TK_ShopManager | cs_box_item | unsigned short | WriteUINT16 |
| 12003 | 12004 | TK_ShopManager | cs_box_shop | int, signed char | WriteUINT32,WriteUINT8 |
| 12007 | 12008 | TK_ShopManager | cs_box_shop_info |  |  |
| 12011 | 12012 | TK_ShopManager | cs_box_get_spirit_equip_count |  |  |
| 12013 | 12014 | TK_NodeItemUnit | cs_box_item_multi | int |  |
| 12013 | 12014 | TK_ShopManager | cs_box_item_multi | unsigned short, unsigned int | WriteUINT16,WriteUINT32 |
| 12015 | 12016 | TK_ShopManager | cs_box_free_info |  |  |
| 12017 | 12018 | TK_ShopManager | cs_box_free_open | int | WriteUINT8 |
| 12020 | 12021 | PM_CallShopInterface | cs_box_shopboxdtl |  |  |
| 12022 | 12023 | PM_CallShopInterface | cs_box_shop_view | int, signed char | WriteUINT32,WriteUINT8 |
| 12024 | 12025 | PM_CallShopInterface | cs_box_shop_refresh | int, signed char | WriteUINT32,WriteUINT8 |
| 12026 | 12027 | PM_CallShopInterface | cs_box_shop_get | int, signed char | WriteUINT32,WriteUINT8 |
| 12028 | 12029 | PM_CallShopInterface | cs_box_free_get | int, int, int | WriteUINT8 |
| 12030 | 12031 | PM_TicketInterface | cs_box_ticket_shop | int | WriteUINT8 |
| 12032 | 12033 | PM_TicketInterface | cs_box_ticket_info |  |  |
| 12201 | 12202 | PM_LayerMainRoleInfo | cs_gift_request | char const* | Write |
| 12201 | 12202 | TK_LayerSettingMain | cs_gift_request | char const* | Write |
| 12301 | 12302 | TK_LayerFirstLogin | cs_version |  | Write |
| 12301 | 12302 | TK_SceneLoading | cs_version |  | Write |
| 12401 | 12402 | TK_EventManager | cs_nanm_open |  |  |
| 12401 | 12402 | TK_NodeHuLaoPreReport | cs_nanm_open |  |  |
| 12401 | 12402 | TK_NodeNanMan | cs_nanm_open | cocos2d::CCObject* |  |
| 12404 | 12405 | TK_EventManager | cs_nanm_close |  |  |
| 12405 | 12406 | TK_EventManager | cs_nanm_buff | int | WriteUINT8 |
| 12411 | 12412 | TK_EventManager | cs_nanm_last_info |  | WriteUINT32 |
| 12411 | 12412 | TK_NodeNanMan | cs_nanm_last_info |  | WriteUINT32 |
| 12416 | 12417 | TK_EventManager | cs_nanm_cur_info |  |  |
| 12416 | 12417 | TK_NodeNanMan | cs_nanm_cur_info |  |  |
| 12431 | 12432 | TK_EventManager | cs_nanm_fight |  |  |
| 12431 | 12432 | TK_NodeNanMan | cs_nanm_fight |  |  |
| 12441 | 12442 | TK_EventManager | cs_nanm_reborn |  |  |
| 12450 | 12451 | TK_EventManager | cs_nanm_open_time |  |  |
| 12601 | 12602 | PM_TalkDataSource | cs_talk_world | unsigned char, std::basic_string<char, std::char_traits<char>, std::allocator<char> > const& | WriteUINT8,Write |
| 12601 | 12602 | TK_ChatDataManager | cs_talk_world | unsigned char, char const* | WriteUINT8,Write |
| 12604 | 12605 | TK_ChatDataManager | cs_gag_one | char const* | Write |
| 12605 | 12606 | TK_ChatDataManager | cs_ungag_one | char const* | Write |
| 12606 | 12607 | TK_ChatDataManager | cs_get_gag_list |  |  |
| 12608 | 12609 | PM_TalkDataSource | cs_talk_recent_list | unsigned char | WriteUINT8 |
| 12608 | 12609 | TK_ChatDataManager | cs_talk_recent_list | unsigned char | WriteUINT8 |
| 12610 | 12611 | TK_ChatDataManager | cs_talk_send_whisper | unsigned int, char const* | WriteUINT32,Write |
| 12612 | 12613 | TK_ChatDataManager | cs_talk_get_whisper |  |  |
| 13001 | 13002 | TK_KingTreasuresEventManager | cs_treaHouse_get_list |  |  |
| 13004 | 13005 | TK_KingTreasuresEventManager | cs_onLoading_Scene |  |  |
| 13004 | 13005 | TK_KingTreasuresEventManager | cs_treaHouse_is_open |  |  |
| 13006 | 13007 | TK_KingTreasuresEventManager | cs_treaHouse_explore_one |  |  |
| 13009 | 13010 | TK_KingTreasuresEventManager | cs_treaHouse_explore_ten |  |  |
| 13011 | 13012 | TK_KingTreasuresEventManager | cs_treaHouse_refresh |  |  |
| 13013 | 13014 | TK_KingTreasuresEventManager | cs_treaHouse_open_base_box | unsigned char | WriteUINT8 |
| 13016 | 13017 | TK_KingTreasuresEventManager | cs_treaHouse_get_rankInfo |  |  |
| 13018 | 13019 | TK_KingTreasuresEventManager | cs_treaHouse_get_rank_Reward |  |  |
| 13020 | 13021 | TK_KingTreasuresEventManager | cs_treaHouse_get_baseBoxRewardInfo |  |  |
| 13101 | 13102 | TK_FireCrackerManager | cs_firecracker_open |  |  |
| 13101 | 13102 | TK_FireCrackerManager | cs_onLoading_scene |  |  |
| 13105 | 13106 | TK_FireCrackerManager | cs_firecracker_close |  |  |
| 13106 | 13107 | TK_FireCrackerManager | cs_firecracker_setoff | unsigned char | WriteUINT8 |
| 13108 | 13109 | TK_FireCrackerManager | cs_firecracker_rank |  |  |
| 13111 | 13112 | TK_FireCrackerManager | cs_firecracker_get_reward |  |  |
| 13113 | 13114 | TK_FireCrackerManager | cs_firecracker_rewardlist |  |  |
| 13201 | 13202 | PM_ComposeMgr | cs_combine_do | unsigned char, unsigned short, unsigned char, unsigned long*, unsigned short | WriteUINT8,WriteUINT16,WriteUINT8,WriteUINT16,WriteUINT64 |
| 13201 | 13202 | PM_FormationEquipManager | cs_formationequip_levelup | unsigned long, unsigned long*, unsigned short, unsigned long |  |
| 13207 | 13208 | PM_ComposeInterface | cs_combine_info |  |  |
| 13209 | 13210 | PM_ComposeInterface | cs_combine_mega_info |  |  |
| 13212 | 13213 | PM_ComposeInterface | cs_combine_do_mega | unsigned short, unsigned long | WriteUINT16,WriteUINT64 |
| 13214 | 13215 | PM_ComposeInterface | cs_combine_do_mega2 | unsigned short, unsigned long | WriteUINT16,WriteUINT64 |
| 13214 | 13215 | PM_NirvanaRoleMainLayer | cs_combine_decompose_birds |  | WriteUINT16,WriteUINT16 |
| 13216 | 13217 | PM_NirvanaRoleMainLayer | cs_combine_evolution |  |  |
| 13305 | 13306 | TK_UnionManager | cs_family_get_list | short, short, signed char | WriteUINT8,WriteUINT16,WriteUINT16 |
| 13307 | 13308 | TK_UnionManager | cs_family_create | char const*, bool | Write,WriteUINT8 |
| 13309 | 13310 | TK_UnionManager | cs_family_request_join | int | WriteUINT32 |
| 13311 | 13312 | TK_UnionManager | cs_family_cancel_join | int | WriteUINT32 |
| 13313 | 13314 | TK_UnionManager | cs_family_agree_join | int | WriteUINT32 |
| 13315 | 13316 | TK_UnionManager | cs_family_refuse_join | int | WriteUINT32 |
| 13317 | 13318 | TK_UnionManager | cs_family_get_info |  |  |
| 13319 | 13320 | TK_UnionManager | cs_family_kick | int | WriteUINT32 |
| 13321 | 13322 | TK_UnionManager | cs_family_create_consume |  |  |
| 13323 | 13324 | TK_UnionManager | cs_family_leacve |  |  |
| 13325 | 13326 | TK_UnionManager | cs_family_change_notice | char const* | Write |
| 13327 | 13328 | TK_UnionManager | cs_family_request_list |  |  |
| 13330 | 13331 | TK_UnionManager | cs_family_get_log_list |  |  |
| 13332 | 13333 | TK_UnionManager | cs_family_get_contribute_info |  |  |
| 13336 | 13337 | TK_UnionManager | cs_family_do_contribute | short | WriteUINT16 |
| 13339 | 13340 | TK_UnionManager | cs_family_search_by_family_name | char const* | Write |
| 13341 | 13342 | TK_UnionManager | cs_family_change_member_power | int, short | WriteUINT32,WriteUINT16 |
| 13344 | 13345 | TK_UnionManager | cs_family_send_role_energy | int | WriteUINT32 |
| 13346 | 13347 | TK_UnionManager | cs_family_get_role_energy | char const* | Write |
| 13346 | 13347 | TK_UnionManager | cs_family_get_role_send_energy_list |  |  |
| 13350 | 13351 | TK_UnionManager | cs_family_get_member_power |  |  |
| 13352 | 13353 | TK_UnionManager | cs_family_get_send_role_energy_list |  |  |
| 13357 | 13358 | TK_UnionManager | cs_family_storage_info |  |  |
| 13359 | 13360 | TK_UnionManager | cs_family_storage_assign | long, int | WriteUINT64,WriteUINT32 |
| 13359 | 13360 | TK_UnionManager | cs_family_storage_req | long | WriteUINT64 |
| 13364 | 13365 | TK_UnionManager | cs_family_owner_impeach |  |  |
| 13366 | 13367 | TK_UnionManager | cs_family_wallet |  |  |
| 13368 | 13369 | TK_UnionManager | cs_family_change_slogan | char const* | Write |
| 13374 | 13375 | TK_UnionManager | cs_family_worship_info |  |  |
| 13379 | 13380 | TK_UnionManager | cs_family_worship_limit |  |  |
| 13381 | 13382 | TK_UnionManager | cs_family_get_member_list | int | WriteUINT32 |
| 13383 | 13384 | TK_UnionManager | cs_family_get_donate_contribute_list | int | WriteUINT32 |
| 13388 | 13389 | TK_UnionManager | cs_family_impeach_list |  |  |
| 13390 | 13391 | TK_UnionManager | cs_family_donate_contribution_summary |  |  |
| 13393 | 13394 | TK_UnionManager | cs_family_invite_request | int | WriteUINT32 |
| 13404 | 13405 | PM_PerfectRaceInterface | cs_race_history | unsigned char, unsigned char, unsigned short, unsigned short | WriteUINT8,WriteUINT8,WriteUINT16,WriteUINT16 |
| 13406 | 13407 | PM_PerfectRaceInterface | cs_race_replay | unsigned long | WriteUINT64 |
| 13408 | 13409 | PM_PerfectRaceInterface | cs_race_fight_list | unsigned char | WriteUINT8 |
| 13410 | 13411 | PM_PerfectRaceInterface | cs_race_sign |  |  |
| 13412 | 13413 | PM_PerfectRaceInterface | cs_race_info |  |  |
| 13414 | 13415 | PM_PerfectRaceInterface | cs_race_enter |  |  |
| 13415 | 13416 | PM_PerfectRaceInterface | cs_race_leave |  |  |
| 13417 | 13418 | PM_PerfectRaceInterface | cs_race_pos_history | unsigned char | WriteUINT8 |
| 13421 | 13422 | PM_PerfectRaceInterface | cs_race_is_open |  |  |
| 13427 | 13428 | PM_PerfectRaceInterface | cs_race_self_record |  |  |
| 13429 | 13430 | PM_PerfectRaceInterface | cs_race_guess_info |  |  |
| 13431 | 13432 | PM_PerfectRaceInterface | cs_race_guess | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 13441 | 13442 | PM_LayerKingRaceInterface | cs_race2_info |  |  |
| 13443 | 13444 | PM_LayerKingRaceInterface | cs_race2_sign | unsigned char | WriteUINT8 |
| 13445 | 13446 | PM_LayerKingRaceInterface | cs_race2_openclose | unsigned char | WriteUINT8 |
| 13447 | 13448 | PM_LayerKingRaceInterface | cs_race2_arena_fighter |  |  |
| 13449 | 13450 | PM_LayerKingRaceInterface | cs_race2_fight | unsigned int, unsigned char | WriteUINT32,WriteUINT8 |
| 13451 | 13452 | PM_LayerKingRaceInterface | cs_race2_knockout_fighter | unsigned int | WriteUINT32 |
| 13453 | 13454 | PM_LayerKingRaceInterface | cs_race2_get_gamble |  |  |
| 13455 | 13456 | PM_LayerKingRaceInterface | cs_race2_do_gamble | unsigned int, unsigned int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 13457 | 13458 | PM_LayerKingRaceInterface | cs_race2_final_info |  |  |
| 13462 | 13463 | PM_LayerKingRaceInterface | cs_race2_get_fight_rec | unsigned int | WriteUINT32 |
| 13464 | 13465 | PM_LayerKingRaceInterface | cs_race2_cancel_sign |  |  |
| 13501 | 13502 | PM_3v3MatchInterface | cs_team_pk_info |  |  |
| 13505 | 13506 | PM_3v3MatchInterface | cs_team_refresh | unsigned char | WriteUINT8 |
| 13507 | 13508 | PM_3v3MatchInterface | cs_team_fight |  |  |
| 13510 | 13511 | PM_3v3MatchInterface | cs_team_rank |  |  |
| 13513 | 13514 | PM_3v3MatchInterface | cs_team_record |  |  |
| 13516 | 13517 | PM_3v3MatchInterface | cs_team_self_record |  |  |
| 13519 | 13520 | PM_3v3MatchInterface | cs_team_move | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 13523 | 13524 | PM_3v3ReportUnit | cs_team_fight_replay | std::vector<unsigned long, std::allocator<unsigned long> >& | WriteUINT16,WriteUINT64 |
| 13525 | 13526 | PM_3v3ReportUnit | cs_team_self_fight_replay | std::vector<unsigned long, std::allocator<unsigned long> >& | WriteUINT16,WriteUINT64 |
| 13527 | 13528 | TK_TeamData | cs_team_view_other | unsigned int | WriteUINT32 |
| 13529 | 13530 | TK_TeamData | cs_team_view_other_dtl | unsigned int | WriteUINT32 |
| 13531 | 13532 | PM_3v3MatchInterface | cs_team_new_status |  |  |
| 13601 | 13602 | PM_WorldKingInterface | cs_alien_info | WorldKingDirection |  |
| 13604 | 13605 | PM_WorldKingInterface | cs_alien_first_five | short | WriteUINT16 |
| 13607 | 13608 | PM_WorldKingInterface | cs_alien_kill_num_rank | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13610 | 13611 | PM_WorldKingInterface | cs_alien_kill_continuous_rank | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13613 | 13614 | PM_WorldKingInterface | cs_alien_guess_info |  |  |
| 13615 | 13616 | PM_WorldKingInterface | cs_alien_guess | int, signed char | WriteUINT32,WriteUINT8 |
| 13617 | 13618 | PM_WorldKingInterface | cs_alien_reset |  |  |
| 13619 | 13620 | PM_WorldKingInterface | cs_alien_fight | int, short | WriteUINT32,WriteUINT16 |
| 13621 | 13622 | PM_WorldKingInterface | cs_alien_sign |  |  |
| 13623 | 13624 | PM_WorldKingInterface | cs_alien_self_record | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13625 | 13626 | PM_WorldKingInterface | cs_alien_record | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13630 | 13631 | PM_WorldKingInterface | cs_alien_self_fight_replay | long | WriteUINT64 |
| 13632 | 13633 | PM_WorldKingInterface | cs_alien_fight_replay | long | WriteUINT64 |
| 13635 | 13636 | PM_WorldKingInterface | cs_alien_leave |  |  |
| 13637 | 13638 | PM_LayerWorldKingRank | cs_alien_view_other | int |  |
| 13637 | 13638 | PM_WorldKingInterface | cs_alien_view_other | int | WriteUINT32 |
| 13639 | 13640 | PM_WorldKingInterface | cs_alien_view_other_dtl | int | WriteUINT32 |
| 13640 | 13641 | PM_WorldKingInterface | cs_alien_buy_times | signed char | WriteUINT8 |
| 13642 | 13643 | PM_WorldKingInterface | cs_alien_active |  |  |
| 13647 | 13648 | PM_LastAlienWarDataManager | cs_alien_finals_records | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13647 | 13648 | PM_WorldKingInterface | cs_alien_finals_records | signed char, signed char |  |
| 13650 | 13651 | PM_LastAlienWarDataManager | cs_alien_finals_list | signed char, signed char | WriteUINT8,WriteUINT8 |
| 13650 | 13651 | PM_WorldKingInterface | cs_alien_finals_list | signed char, signed char |  |
| 13652 | 13653 | PM_LastAlienWarDataManager | cs_alien_finals_guess | int, signed char | WriteUINT32,WriteUINT8 |
| 13652 | 13653 | PM_WorldKingInterface | cs_alien_finals_guess | int, signed char |  |
| 13654 | 13655 | PM_LastAlienWarDataManager | cs_alien_finals_fight_replay | long | WriteUINT64 |
| 13654 | 13655 | PM_WorldKingInterface | cs_alien_finals_fight_replay | long |  |
| 13656 | 13657 | PM_LastAlienWarDataManager | cs_alien_finals_info |  |  |
| 13656 | 13657 | PM_WorldKingInterface | cs_alien_finals_info |  |  |
| 13658 | 13659 | PM_LastAlienWarDataManager | cs_alien_finals_stake_list |  |  |
| 13658 | 13659 | PM_WorldKingInterface | cs_alien_finals_stake_list |  |  |
| 13660 | 13661 | PM_LastAlienWarDataManager | cs_alien_finals_self_info |  |  |
| 13660 | 13661 | PM_WorldKingInterface | cs_alien_finals_self_info |  |  |
| 13663 | 13664 | PM_WorldKingInterface | cs_alien_self_rank |  |  |
| 13701 | 13702 | TK_UnionWarDataManager | cs_family_fight_info |  |  |
| 13703 | 13704 | TK_UnionWarDataManager | cs_family_fight_sign |  | WriteUINT16,WriteUINT32 |
| 13708 | 13709 | TK_UnionWarDataManager | cs_family_fighter_info |  |  |
| 13710 | 13711 | TK_UnionWarDataManager | cs_family_fight_attack | unsigned int, unsigned int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 13712 | 13713 | TK_UnionWarDataManager | cs_family_fight_result |  |  |
| 13715 | 13716 | TK_UnionWarDataManager | cs_family_get_fight_record_list |  |  |
| 13719 | 13720 | TK_UnionWarDataManager | cs_family_fight_replay | unsigned long | WriteUINT64 |
| 13721 | 13722 | TK_UnionWarDataManager | cs_familyfighte_get_fighter_history | unsigned int | WriteUINT32 |
| 13728 | 13729 | TK_UnionChapterData | cs_familyfight_instance_open_state |  |  |
| 13731 | 13732 | TK_UnionChapterData | cs_familyfight_instance_boss_info |  |  |
| 13734 | 13735 | TK_UnionChapterData | cs_familyfight_attack_boss | unsigned int | WriteUINT32 |
| 13736 | 13737 | TK_UnionChapterData | cs_familyfight_select_instance | unsigned int | WriteUINT32 |
| 13738 | 13739 | TK_UnionChapterData | cs_familyfight_instance_reward_info |  |  |
| 13740 | 13741 | TK_UnionChapterData | cs_familyfight_instance_get_reward | unsigned int, unsigned int | WriteUINT32 |
| 13743 | 13744 | TK_UnionChapterData | cs_familyfight_bug_attack_time | signed char | WriteUINT8 |
| 13746 | 13747 | TK_UnionWarDataManager | cs_familyfight_get_fighter |  |  |
| 13748 | 13749 | TK_UnionWarDataManager | cs_familyfight_select_fighter |  | WriteUINT16,WriteUINT32 |
| 13801 | 13802 | TK_GerManager | cs_pinkger_up_rank | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT64,WriteUINT64 |
| 13811 | 13812 | PM_InfiniteEvolutionManager | cs_ger_infinite_info | unsigned long | WriteUINT64 |
| 13813 | 13814 | PM_InfiniteEvolutionManager | cs_ger_infinite_rankup | int | WriteUINT64,WriteUINT16 |
| 13816 | 13817 | PM_InfiniteEvolutionManager | cs_ger_infinite_rankup_preview | int | WriteUINT64,WriteUINT16 |
| 13821 | 13822 | TK_GerManager | cs_pinkger_branch_up_rank | unsigned long, unsigned short, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT16,WriteUINT64,WriteUINT64 |
| 14201 | 14202 | TK_UniontechnologyDataManager | cs_familyTek_info |  |  |
| 14214 | 14215 | TK_UniontechnologyDataManager | cs_familyTek_donate | int, int, int, int | WriteUINT8,WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT16 |
| 14400 | 14401 | TK_ChangeNameManager | cs_role_chg_name | int, char const* | WriteUINT8,Write |
| 14402 | 14403 | TK_ChangeNameManager | cs_role_chgname_freetimes | int | WriteUINT8 |
| 14501 | 14502 | TK_HornDataManager | cs_strumpt_message | unsigned char, unsigned short, char const*, bool | WriteUINT8,WriteUINT16,Write,WriteUINT8 |
| 14504 | 14505 | TK_HornDataManager | cs_trumpet_recent_list | unsigned char | WriteUINT8 |
| 14510 | 14511 | TK_HornDataManager | cs_trumpet_get_bonus | unsigned char, unsigned int | WriteUINT8,WriteUINT32 |
| 14527 | 14528 | PM_RedBonusManager | cs_trumpet_redpacket_openclose | unsigned int | WriteUINT32 |
| 14528 | 14529 | PM_RedBonusManager | cs_trumpet_redpacket_get_reward | unsigned int, unsigned char | WriteUINT32,WriteUINT8 |
| 14533 | 14534 | PM_RedBonusManager | cs_trumpet_get_world_publishers |  |  |
| 14601 | 14602 | TK_RoleTalentManager | cs_talent_get_info |  |  |
| 14604 | 14605 | TK_RoleTalentManager | cs_talnet_study | int | WriteUINT32 |
| 14606 | 14607 | TK_RoleTalentManager | cs_talent_undo | int | WriteUINT32 |
| 14608 | 14609 | TK_RoleTalentManager | cs_talent_cooldown | int | WriteUINT32 |
| 14701 | 14702 | PM_MonthCardData | cs_monthVip_info |  |  |
| 14704 | 14705 | PM_MonthCardData | cs_monthVip_get_reward | signed char | WriteUINT8 |
| 14706 | 14707 | PM_MonthCardData | cs_monthVip_buy | signed char | WriteUINT8 |
| 14708 | 14709 | PM_FoundationInterface | cs_monthVIP_get_growth_fund_info |  |  |
| 14710 | 14711 | PM_FoundationInterface | cs_monthVIP_buy_growth_fund |  |  |
| 14712 | 14713 | PM_FoundationInterface | cs_monthVIP_get_growth_reward | unsigned short | WriteUINT16 |
| 14801 | 14802 | PM_KarosManager | cs_carlos_sign |  |  |
| 14803 | 14804 | PM_KarosManager | cs_carlos_plane_uplevel |  |  |
| 14805 | 14806 | PM_KarosManager | cs_carlos_buy |  |  |
| 14807 | 14808 | PM_KarosManager | cs_carlos_info |  |  |
| 14815 | 14816 | PM_KarosManager | cs_carlos_war_base_info |  |  |
| 14818 | 14819 | PM_KarosManager | cs_carlos_mine_detail | signed char | WriteUINT8 |
| 14820 | 14821 | PM_KarosManager | cs_carlos_self |  |  |
| 14822 | 14823 | PM_KarosManager | cs_carlos_mov | signed char | WriteUINT8 |
| 14824 | 14825 | PM_KarosManager | cs_carlos_attack | int, int, signed char | WriteUINT32,WriteUINT32,WriteUINT8 |
| 14826 | 14827 | PM_KarosManager | cs_carlos_ownMine | signed char | WriteUINT8 |
| 14829 | 14830 | PM_KarosManager | cs_carlos_role_dtl | int, int | WriteUINT32,WriteUINT32 |
| 14831 | 14832 | PM_KarosManager | cs_carlos_replay | long | WriteUINT64 |
| 14833 | 14834 | PM_KarosManager | cs_carlos_mov_stop |  |  |
| 14838 | 14839 | PM_KarosManager | cs_carlos_talk | char const* | Write |
| 14839 | 14840 | PM_KarosManager | cs_carlos_get_talk |  |  |
| 14841 | 14842 | PM_KarosManager | cs_carlos_get_rank |  |  |
| 14845 | 14846 | PM_KarosManager | cs_carlos_reborn |  |  |
| 14847 | 14848 | PM_KarosManager | cs_carlos_unrequest |  |  |
| 14849 | 14850 | PM_KarosManager | cs_carlos_rank_list | signed char | WriteUINT8 |
| 14849 | 14850 | PM_KarosManager | cs_carlos_rank_list | SerBuffer* |  |
| 14852 | 14853 | PM_KarosManager | cs_carlos_season_info |  |  |
| 14854 | 14855 | PM_KarosManager | cs_carlos_plane_select | signed char | WriteUINT8 |
| 14856 | 14857 | PM_KarosManager | cs_carlos_use_plane_skill | unsigned char, unsigned int, unsigned int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 14861 | 14862 | PM_DragonManager | cs_carlos_relic_sign | signed char | WriteUINT8 |
| 14863 | 14864 | PM_DragonManager | cs_carlos_relic_info |  |  |
| 14865 | 14866 | PM_DragonManager | cs_carlos_relic_war_base_info |  |  |
| 14868 | 14869 | PM_DragonManager | cs_carlos_relic_mov | int | WriteUINT32 |
| 14870 | 14871 | PM_DragonManager | cs_carlos_relic_mov_stop |  |  |
| 14872 | 14873 | PM_DragonManager | cs_carlos_relic_attack | int | WriteUINT32 |
| 14874 | 14875 | PM_DragonManager | cs_carlos_relic_active | int | WriteUINT32 |
| 14876 | 14877 | PM_DragonManager | cs_carlos_relic_open_reward_box | signed char | WriteUINT8 |
| 14879 | 14880 | PM_DragonManager | cs_carlos_relic_buy |  |  |
| 14881 | 14882 | PM_DragonManager | cs_carlos_relic_unrequest |  |  |
| 14883 | 14884 | PM_DragonManager | cs_carlos_relic_self |  |  |
| 14885 | 14886 | PM_DragonManager | cs_carlos_relic_role_dtl | int, int | WriteUINT32,WriteUINT32 |
| 14889 | 14890 | PM_DragonManager | cs_carlos_relic_island_detail | int | WriteUINT32 |
| 14891 | 14892 | PM_DragonManager | cs_carlos_relic_talk | char const* | Write |
| 14892 | 14893 | PM_DragonManager | cs_carlos_relic_get_talk |  |  |
| 14897 | 14898 | PM_KarosManager | cs_carlos_plane_change_plane | long | WriteUINT64 |
| 15001 | 15002 | PM_MagicBookManager | cs_magicbook_swallow_ger | signed char, short, long, signed char | WriteUINT8,WriteUINT16,WriteUINT64,WriteUINT8 |
| 15004 | 15005 | PM_MagicBookManager | cs_magicbook_summary |  |  |
| 15006 | 15007 | PM_MagicBookManager | cs_magicbook_picture_reward | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15008 | 15009 | PM_MagicBookManager | cs_magicBook_book_reward | signed char | WriteUINT8 |
| 15011 | 15012 | PM_MagicBookManager | cs_magicBook_book_info | signed char | WriteUINT8 |
| 15101 | 15102 | PM_HowardduckManager | cs_tvcard_info |  |  |
| 15104 | 15105 | PM_HowardduckManager | cs_tvcard_select | signed char | WriteUINT8 |
| 15201 | 15202 | PM_TrainerData | cs_trSpecial_info |  |  |
| 15203 | 15204 | PM_TrainerData | cs_trSpecial_select | short | WriteUINT16 |
| 15205 | 15206 | PM_TrainerData | cs_trSpecial_clear |  |  |
| 15303 | 15304 | PM_BountyManager | cs_bounty_self_info | bool |  |
| 15306 | 15307 | PM_BountyManager | cs_bounty_changllenge | short | WriteUINT16,WriteUINT8 |
| 15308 | 15309 | PM_BountyManager | cs_bounty_buy_times | unsigned char | WriteUINT8,WriteUINT8 |
| 15310 | 15311 | PM_BountyManager | cs_bounty_buy_get_reward | short | WriteUINT16,WriteUINT8 |
| 15315 | 15316 | PM_BountyManager | cs_bounty_get_unlock |  |  |
| 15401 | 15402 | PM_TwinsManager | cs_twins_info |  |  |
| 15403 | 15404 | PM_TwinsManager | cs_twins_sign | signed char | WriteUINT8 |
| 15405 | 15406 | PM_TwinsManager | cs_twins_buy |  |  |
| 15416 | 15417 | PM_TwinsManager | cs_twins_active | int |  |
| 15416 | 15417 | PM_TwinsManager | cs_twins_unrequest |  |  |
| 15418 | 15419 | PM_TwinsManager | cs_twins_war_base_info |  |  |
| 15420 | 15421 | PM_TwinsManager | cs_twins_self |  |  |
| 15422 | 15423 | PM_TwinsManager | cs_twins_mov | signed char | WriteUINT8 |
| 15424 | 15425 | PM_TwinsManager | cs_twins_attack | signed char | WriteUINT8 |
| 15429 | 15430 | PM_TwinsManager | cs_twins_role_dtl | int, int | WriteUINT32,WriteUINT32 |
| 15433 | 15434 | PM_TwinsManager | cs_twins_mov_stop |  |  |
| 15438 | 15439 | PM_TwinsManager | cs_twins_talk | char const* | Write |
| 15439 | 15440 | PM_TwinsManager | cs_twins_get_talk |  |  |
| 15441 | 15442 | PM_TwinsManager | cs_twins_get_rank |  |  |
| 15446 | 15447 | PM_TwinsManager | cs_twins_open_reward_box | signed char | WriteUINT8 |
| 15501 | 15502 | PM_GalacticaManager | cs_galatica_info |  |  |
| 15503 | 15504 | PM_GalacticaManager | cs_galatica_sign |  |  |
| 15505 | 15506 | PM_GalacticaManager | cs_galatica_buy |  |  |
| 15518 | 15519 | PM_GalacticaManager | cs_galatica_war_base_info |  |  |
| 15520 | 15521 | PM_GalacticaManager | cs_galatica_self |  |  |
| 15522 | 15523 | PM_GalacticaManager | cs_galatica_mov | signed char | WriteUINT8 |
| 15524 | 15525 | PM_GalacticaManager | cs_galatica_attack | int, int, signed char | WriteUINT32,WriteUINT32,WriteUINT8 |
| 15529 | 15530 | PM_GalacticaManager | cs_galatica_dtl | int, int | WriteUINT32,WriteUINT32 |
| 15531 | 15532 | PM_GalacticaManager | cs_galatica_replay | long | WriteUINT64 |
| 15533 | 15534 | PM_GalacticaManager | cs_galatica_mov_stop |  |  |
| 15538 | 15539 | PM_GalacticaManager | cs_galatica_talk | char const* | Write |
| 15539 | 15540 | PM_GalacticaManager | cs_galatica_get_talk |  |  |
| 15541 | 15542 | PM_GalacticaManager | cs_galatica_get_rank |  |  |
| 15545 | 15546 | PM_GalacticaManager | cs_galatica_reborn |  |  |
| 15547 | 15548 | PM_GalacticaManager | cs_galatica_unrequest |  |  |
| 15549 | 15550 | PM_GalacticaManager | cs_galatica_mov_in | signed char | WriteUINT8 |
| 15551 | 15552 | PM_GalacticaManager | cs_galactica_use_plane_skill | unsigned char, unsigned int, unsigned int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 15557 | 15558 | PM_GalacticaManager | cs_galactica_use_plane_laser | cocos2d::CCArray* | WriteUINT16,WriteUINT32,WriteUINT32,WriteUINT32 |
| 15701 | 15702 | PM_HomeBossManager | cs_homeboss_info | int | WriteUINT32 |
| 15705 | 15706 | PM_HomeBossManager | cs_homeboss_attack | int, signed char | WriteUINT32,WriteUINT8 |
| 15707 | 15708 | PM_HomeBossManager | cs_homeboss_self |  |  |
| 15709 | 15710 | PM_HomeBossManager | cs_homeboss_buy_times | signed char | WriteUINT8 |
| 15711 | 15712 | PM_HomeBossManager | cs_homeboss_get_reward |  |  |
| 15806 | 15807 | PM_SevenGrowManager | cs_payGuide_seven_info |  |  |
| 15808 | 15809 | PM_SevenGrowManager | cs_payGuide_seven_period_info | unsigned char | WriteUINT8 |
| 15811 | 15812 | PM_SevenGrowManager | cs_payGuide_seven_draw | unsigned int | WriteUINT32 |
| 15816 | 15817 | PM_AccountDataManager | cs_account_pay_status |  |  |
| 15901 | 15902 | PM_AlubsManager | cs_familycross_info |  |  |
| 15903 | 15904 | PM_AlubsManager | cs_familycross_sign |  |  |
| 15907 | 15908 | PM_AlubsManager | cs_familycross_display |  | WriteUINT16,WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT8,WriteUINT8,WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT8,WriteUINT8 |
| 15909 | 15910 | PM_AlubsManager | cs_familycross_displayinfo |  |  |
| 15912 | 15913 | PM_AlubsManager | cs_familycross_player_fly |  |  |
| 15931 | 15932 | PM_AlubsManager | cs_familycross_war_info |  |  |
| 15933 | 15934 | PM_AlubsManager | cs_familycross_self_info |  |  |
| 15935 | 15936 | PM_AlubsManager | cs_familycross_drive_car | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15937 | 15938 | PM_AlubsManager | cs_familycross_move | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15939 | 15940 | PM_AlubsManager | cs_familycross_attack | signed char, signed char, int, int | WriteUINT8,WriteUINT8,WriteUINT32,WriteUINT32 |
| 15941 | 15942 | PM_AlubsManager | cs_familycross_city_dtl | signed char | WriteUINT8 |
| 15943 | 15944 | PM_AlubsManager | cs_familycross_site_dtl | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15945 | 15946 | PM_AlubsManager | cs_familycross_fly_dtl | int, int | WriteUINT32,WriteUINT32 |
| 15951 | 15952 | PM_AlubsManager | cs_familycross_be_driver | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15954 | 15955 | PM_AlubsManager | cs_familycross_drive_car_stop | signed char | WriteUINT8 |
| 15956 | 15957 | PM_AlubsManager | cs_familycross_mov_stop | signed char, signed char |  |
| 15958 | 15959 | PM_AlubsManager | cs_familycross_mov_back | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15960 | 15961 | PM_AlubsManager | cs_familycross_reborn |  |  |
| 15963 | 15964 | PM_AlubsManager | cs_familycross_replay | long | WriteUINT64 |
| 15966 | 15967 | PM_AlubsManager | cs_familycross_own_site | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15968 | 15969 | PM_AlubsManager | cs_familycross_season_rank | int, short | WriteUINT32,WriteUINT16 |
| 15971 | 15972 | PM_AlubsManager | cs_familycross_seasoninfo |  |  |
| 15973 | 15974 | PM_AlubsManager | cs_familycross_familyrank | int | WriteUINT32 |
| 15980 | 15981 | PM_AlubsManager | cs_familycross_battle_get_rank |  |  |
| 15983 | 15984 | PM_AlubsManager | cs_familycross_be_driver2 | signed char, signed char | WriteUINT8,WriteUINT8 |
| 15985 | 15986 | PM_AlubsManager | cs_familycross_self_car |  |  |
| 15987 | 15988 | PM_AlubsManager | cs_familycross_use_plane_skill | unsigned char, unsigned int, unsigned int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 15993 | 15994 | PM_AlubsManager | cs_familycross_use_plane_laser | cocos2d::CCArray* | WriteUINT16,WriteUINT32,WriteUINT32,WriteUINT32 |
| 16001 | 16002 | PM_DailyCheckManager | cs_activityFestival_info |  |  |
| 16007 | 16008 | PM_DailyCheckManager | cs_activityFestival_self |  |  |
| 16009 | 16010 | PM_DailyCheckManager | cs_activityFestival_sign |  |  |
| 16011 | 16012 | PM_DailyCheckManager | cs_activityFestival_box_get | unsigned char | WriteUINT8 |
| 16013 | 16014 | PM_DailyCheckManager | cs_activityFestival_sign2 | unsigned char | WriteUINT8 |
| 16101 | 16102 | PM_PaoHuanManager | cs_tasklink_get_info |  |  |
| 16103 | 16104 | PM_PaoHuanManager | cs_tasklink_get_progress |  |  |
| 16105 | 16106 | PM_PaoHuanManager | cs_tasklink_get_reward_log |  |  |
| 16107 | 16108 | PM_PaoHuanManager | cs_tasklink_sign | unsigned int | WriteUINT32 |
| 16109 | 16110 | PM_PaoHuanManager | cs_tasklink_buy_time |  |  |
| 16111 | 16112 | PM_PaoHuanManager | cs_tasklink_ready_notice |  |  |
| 16113 | 16114 | PM_PaoHuanManager | cs_tasklink_ready_opt | unsigned int | WriteUINT32 |
| 16115 | 16116 | PM_PaoHuanManager | cs_tasklink_get_reward | unsigned int | WriteUINT32 |
| 16141 | 16142 | PM_PaoHuanManager | cs_tasklink_invite_list | unsigned int | WriteUINT32 |
| 16143 | 16144 | PM_PaoHuanManager | cs_tasklink_invite | unsigned int | WriteUINT32 |
| 16146 | 16147 | PM_PaoHuanManager | cs_tasklink_accept_invite | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 16148 | 16149 | PM_PaoHuanManager | cs_tasklink_leave_team |  |  |
| 16201 | 16202 | PM_AdvBossMananger | cs_exboss_get_info |  |  |
| 16206 | 16207 | PM_AdvBossMananger | cs_exboss_hit |  |  |
| 16208 | 16209 | PM_AdvBossMananger | cs_exboss_buy_times |  |  |
| 16210 | 16211 | PM_AdvBossMananger | cs_exboss_get_reward |  |  |
| 16213 | 16214 | PM_AdvBossMananger | cs_exboss_refresh |  |  |
| 16215 | 16216 | PM_AdvBossMananger | cs_exboss_buy_cost |  |  |
| 16217 | 16218 | PM_AdvBossMananger | cs_exboss_onekey |  |  |
| 16301 | 16302 | PM_CampaignManager | cs_xbattle_info |  |  |
| 16303 | 16304 | PM_CampaignManager | cs_xbattle_challenge | short | WriteUINT16 |
| 16305 | 16306 | PM_CampaignManager | cs_xbattle_raid | short, short | WriteUINT16,WriteUINT16 |
| 16307 | 16308 | PM_CampaignManager | cs_xbattle_offline_reward |  |  |
| 16310 | 16311 | PM_CampaignManager | cs_xbattle_use_elixir | long, signed char | WriteUINT64,WriteUINT8 |
| 16312 | 16313 | PM_CampaignManager | cs_xbattle_buy_quick |  |  |
| 16314 | 16315 | PM_CampaignManager | cs_xbattle_get_pass_reward |  |  |
| 16316 | 16317 | PM_CampaignManager | cs_xbattle_chapter_info | short | WriteUINT16 |
| 16318 | 16319 | PM_CampaignManager | cs_xbattle_set_reward_chapter | short | WriteUINT16 |
| 16321 | 16322 | PM_CampaignManager | cs_xbattle_start_reward |  |  |
| 16324 | 16325 | PM_CampaignManager | cs_xbattle_challenge_boss |  |  |
| 16326 | 16327 | PM_CampaignManager | cs_xbattle_rank |  |  |
| 16398 | 16399 | PM_CampaignManager | cs_xbattle_package_full |  |  |
| 16399 | 16400 | PM_CampaignManager | cs_xbattle_package_ok |  |  |
| 16401 | 16402 | PM_SevenGrowManager | cs_maintask_info |  |  |
| 16403 | 16404 | PM_SevenGrowManager | cs_maintask_draw | unsigned int | WriteUINT32 |
| 16405 | 16406 | TK_TutorialManager | cs_maintask_bit_flag | unsigned long | WriteUINT64 |
| 16407 | 16408 | TK_TutorialManager | cs_maintask_set_bit_flag | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 16501 | 16502 | PM_JuBaoPenManager | cs_treasurebowl_info |  |  |
| 16506 | 16507 | PM_JuBaoPenManager | cs_treasurebowl_exchange | unsigned int | WriteUINT32 |
| 16508 | 16509 | PM_JuBaoPenManager | cs_treasurebowl_draw | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 16601 | 16602 | PM_TrainerProfManager | cs_trainerprof_info |  |  |
| 16604 | 16605 | PM_TrainerProfManager | cs_trainerprof_uplevel | unsigned char | WriteUINT8 |
| 16651 | 16652 | PM_TrainerSkillManager | cs_trainerProf_battle_info |  |  |
| 16654 | 16655 | PM_TrainerSkillManager | cs_trainerProf_battle_uplevel | signed char | WriteUINT8 |
| 16656 | 16657 | PM_TrainerSkillManager | cs_trainerProf_battle_unlock | signed char | WriteUINT8 |
| 16701 | 16702 | PM_PVP8RanksManager | cs_dojangrank_info |  |  |
| 16703 | 16704 | PM_PVP8RanksManager | cs_dojangrank_rank | int | WriteUINT32 |
| 16705 | 16706 | PM_PVP8RanksManager | cs_dojangrank_buy | int | WriteUINT32 |
| 16708 | 16709 | PM_PVP8RanksManager | cs_dojangrank_save_pos | int, int | WriteUINT32,WriteUINT32 |
| 16710 | 16711 | PM_PVP8RanksManager | cs_dojangrank_select_ger_type | int, int | WriteUINT32,WriteUINT32 |
| 16712 | 16713 | PM_PVP8RanksManager | cs_dojangrank_fight | int, int, int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 16714 | 16715 | PM_PVP8RanksManager | cs_dojangrank_replay_list |  |  |
| 16716 | 16717 | PM_PVP8RanksManager | cs_dojangrank_replay_detail | long | WriteUINT64 |
| 16719 | 16720 | PM_PVP8RanksManager | cs_dojangrank_view_other | int, int | WriteUINT32,WriteUINT32 |
| 16721 | 16722 | PM_PVP8RanksManager | cs_dojangrank_self_rank |  |  |
| 16741 | 16742 | PM_WorldPVP8RanksManager | cs_dojangrank_world_info |  |  |
| 16743 | 16744 | PM_WorldPVP8RanksManager | cs_dojangrank_world_rank | int, int, int, int, int | WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT32 |
| 16745 | 16746 | PM_WorldPVP8RanksManager | cs_dojangrank_world_buy | int | WriteUINT32,WriteUINT32 |
| 16748 | 16749 | PM_WorldPVP8RanksManager | cs_dojangrank_world_refresh_enemy | int, int | WriteUINT32,WriteUINT32 |
| 16750 | 16751 | PM_WorldPVP8RanksManager | cs_dojangrank_world_select_ger_type | int, int | WriteUINT32,WriteUINT32 |
| 16752 | 16753 | PM_WorldPVP8RanksManager | cs_dojangrank_world_fight | int, int, int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 16754 | 16755 | PM_WorldPVP8RanksManager | cs_dojangrank_world_replay_list | int | WriteUINT32 |
| 16756 | 16757 | PM_WorldPVP8RanksManager | cs_dojangrank_world_replay_detail | unsigned long | WriteUINT64,WriteUINT32 |
| 16759 | 16760 | PM_WorldPVP8RanksManager | cs_dojangrank_world_ger_view_other | int, int, int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 16761 | 16762 | PM_WorldPVP8RanksManager | cs_dojangrank_world_self_rank |  |  |
| 16763 | 16764 | PM_WorldPVP8RanksManager | cs_dojangrank_world_top_replay_list | int | WriteUINT32 |
| 16801 | 16802 | PM_BroodManager | cs_trainerRear_brief |  |  |
| 16803 | 16804 | PM_BroodManager | cs_trainerRear_info | int | WriteUINT8 |
| 16806 | 16807 | PM_BroodManager | cs_trainerRear_insert | unsigned char, unsigned char, unsigned long, unsigned long | WriteUINT8,WriteUINT8,WriteUINT16,WriteUINT64,WriteUINT64 |
| 16806 | 16807 | PM_BroodManager | cs_trainerRear_insert | unsigned char, unsigned char, unsigned int | WriteUINT8,WriteUINT8,WriteUINT16,WriteUINT64 |
| 16808 | 16809 | PM_BroodManager | cs_trainerRear_mature | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 16810 | 16811 | PM_BroodManager | cs_trainerRear_accelerate | unsigned char, unsigned char, int | WriteUINT8,WriteUINT8,WriteUINT16 |
| 16902 | 16903 | PM_NewDailyRewardDataManager | cs_dSign_info |  |  |
| 16904 | 16905 | PM_NewDailyRewardDataManager | cs_dSign_sign |  |  |
| 16906 | 16907 | PM_NewDailyRewardDataManager | cs_dSign_reSign | unsigned int, unsigned short | WriteUINT32,WriteUINT16 |
| 16908 | 16909 | PM_NewDailyRewardDataManager | cs_dSign_get_sevenReward |  |  |
| 16910 | 16911 | PM_NewDailyRewardDataManager | cs_dSign_get_monReward |  |  |
| 16912 | 16913 | PM_NewDailyRewardDataManager | cs_dSign_mark_mon |  |  |
| 16914 | 16915 | PM_NewDailyRewardDataManager | cs_dSign_draw |  |  |
| 16916 | 16917 | PM_NewDailyRewardDataManager | cs_dSign_laohuji | int | WriteUINT32 |
| 16918 | 16919 | PM_NewDailyRewardDataManager | cs_dSign_convert_chip | signed char, int | WriteUINT8,WriteUINT32 |
| 17001 | 17002 | TK_TeamData | cs_buddy_partner_insert | unsigned long, unsigned long, unsigned char | WriteUINT64,WriteUINT64,WriteUINT8 |
| 17003 | 17004 | TK_TeamData | cs_buddy_partner_insert_batch | unsigned char, cocos2d::CCArray* | WriteUINT8,WriteUINT16,WriteUINT64 |
| 17005 | 17006 | TK_TeamData | cs_buddy_partner_remove | unsigned char, unsigned long | WriteUINT8,WriteUINT64 |
| 17007 | 17008 | TK_TeamData | cs_buddy_partner_opt | unsigned char | WriteUINT8 |
| 17101 | 17102 | PM_RechargeConsumeRankManager | cs_consumerank_info |  |  |
| 17103 | 17104 | PM_RechargeConsumeRankManager | cs_consumerank_list | int | WriteUINT8 |
| 17201 | 17202 | PM_MMOCampaignManager | cs_mbattle_info |  |  |
| 17205 | 17206 | PM_MMOCampaignManager | cs_mbattle_move |  | WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT32,WriteUINT16,WriteUINT8 |
| 17207 | 17208 | PM_MMOCampaignManager | cs_mbattle_do | int | WriteUINT32 |
| 17209 | 17210 | PM_MMOCampaignManager | cs_mbattle_chapter | short | WriteUINT16 |
| 17216 | 17217 | PM_MMOCampaignManager | cs_mbattle_back2city | int |  |
| 17301 | 17302 | PM_SpringDayRechargeManager | cs_springfestival_recharge_info |  |  |
| 17303 | 17304 | PM_SpringDayRechargeManager | cs_springfestival_recharge_task |  |  |
| 17307 | 17308 | PM_SpringDayRechargeManager | cs_springfestival_recharge_task_draw | unsigned int | WriteUINT32 |
| 17401 | 17402 | PM_MineIslandManager | cs_mineisland_info |  |  |
| 17403 | 17404 | PM_MineIslandManager | cs_mineisland_allpage |  |  |
| 17403 | 17404 | PM_MineIslandManager | cs_mineisland_page | int | WriteUINT32 |
| 17407 | 17408 | PM_MineIslandManager | cs_mineisland_attack | int | WriteUINT32 |
| 17409 | 17410 | PM_MineIslandManager | cs_mineisland_leave |  |  |
| 17411 | 17412 | PM_MineIslandManager | cs_mineisland_search | int | WriteUINT32 |
| 17413 | 17414 | PM_MineIslandManager | cs_mineisland_rank_list | int | WriteUINT32 |
| 17415 | 17416 | PM_MineIslandManager | cs_mineisland_record |  |  |
| 17418 | 17419 | PM_MineIslandManager | cs_mineisland_record_detail | unsigned long | WriteUINT64 |
| 17502 | 17503 | PM_GerGrowManager | cs_gercultivate_info | unsigned long | WriteUINT64 |
| 17504 | 17505 | PM_GerGrowManager | cs_gercultivate_eat | unsigned long, unsigned int, unsigned short, unsigned char | WriteUINT64,WriteUINT32,WriteUINT16 |
| 17601 | 17602 | PM_WorldCupManager | cs_worldcup_stack_info |  |  |
| 17607 | 17608 | PM_WorldCupManager | cs_worldcup_stack_record |  |  |
| 17612 | 17613 | PM_WorldCupManager | cs_worldcup_bet | unsigned int | WriteUINT16,WriteUINT16,WriteUINT16,WriteUINT32 |
| 17614 | 17615 | PM_WorldCupManager | cs_worldcup_result |  |  |
| 17701 | 17702 | TK_RoleData | cs_play_Other_info |  |  |
| 17711 | 17712 | TK_RoleData | cs_play_Other_zb_cost | short, int, int | WriteUINT16,WriteUINT32,WriteUINT32 |
| 17802 | 17803 | PM_SpecialSkillManager | cs_gerfeature_info | unsigned long | WriteUINT64 |
| 17804 | 17805 | PM_SpecialSkillManager | cs_gerfeature_select | unsigned long, unsigned short, unsigned char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 17901 | 17902 | PM_NewJuBaoPenManager | cs_treasurebowl2_info |  |  |
| 17904 | 17905 | PM_NewJuBaoPenManager | cs_treasurebowl2_exchange | unsigned int | WriteUINT32 |
| 17906 | 17907 | PM_NewJuBaoPenManager | cs_treasurebowl2_draw | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18001 | 18002 | PM_WorldRankMatchManager | cs_largefight_ger_pos_list |  |  |
| 18003 | 18004 | PM_WorldRankMatchManager | cs_largefight_ger_stand_up | unsigned char, unsigned long | WriteUINT8,WriteUINT64 |
| 18005 | 18006 | PM_WorldRankMatchManager | cs_largefight_ger_unload | unsigned char | WriteUINT8 |
| 18007 | 18008 | PM_WorldRankMatchManager | cs_largefight_ger_move_pos | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 18010 | 18011 | ItemManager | cs_largefight_item_equip |  |  |
| 18010 | 18011 | PM_WorldRankMatchManager | cs_largefight_item_equip |  |  |
| 18012 | 18013 | PM_WorldRankMatchManager | cs_largefight_item_up_eqiup | unsigned long, unsigned char, unsigned long, unsigned long | WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT64 |
| 18014 | 18015 | PM_WorldRankMatchManager | cs_largefight_item_down_eqiup | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 18016 | 18017 | PM_WorldRankMatchManager | cs_largefight_diamond_eqiup | unsigned long, unsigned short, unsigned char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 18019 | 18020 | PM_WorldRankMatchManager | cs_largefight_diamond_down_eqiup | unsigned long, unsigned short, unsigned char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 18021 | 18022 | PM_WorldRankMatchManager | cs_largefight_rank_info |  |  |
| 18023 | 18024 | PM_WorldRankMatchManager | cs_largefight_buy_times | int | WriteUINT32 |
| 18025 | 18026 | PM_WorldRankMatchManager | cs_largefight_rank_list | int, int, int, bool | WriteUINT32,WriteUINT32,WriteUINT32 |
| 18027 | 18028 | PM_WorldRankMatchManager | cs_largefight_fight | unsigned int | WriteUINT32 |
| 18029 | 18030 | PM_WorldRankMatchManager | cs_largefight_refresh |  |  |
| 18031 | 18032 | PM_WorldRankMatchManager | cs_largefight_record_detail | unsigned int | WriteUINT32,WriteUINT32 |
| 18036 | 18037 | PM_WorldRankMatchManager | cs_largefight_record_list | int | WriteUINT32 |
| 18038 | 18039 | PM_WorldRankMatchManager | cs_largefight_role_detail | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18041 | 18042 | PM_WorldRankMatchManager | cs_largefight_ger_detail | unsigned long | WriteUINT64 |
| 18103 | 18104 | PM_FormationEquipManager | cs_formationequip_refine_attr | unsigned long | WriteUINT64 |
| 18105 | 18106 | PM_FormationEquipManager | cs_formationequip_refine | unsigned long, unsigned char, unsigned char | WriteUINT64,WriteUINT8,WriteUINT8 |
| 18106 | 18107 | PM_FormationEquipManager | cs_formationequip_confirm_attr | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 18108 | 18109 | PM_FormationEquipManager | cs_formationequip_effect | unsigned int | WriteUINT8 |
| 18201 | 18202 | PM_RecycleBoxDataMgr | cs_recyclebox_info |  |  |
| 18203 | 18204 | PM_RecycleBoxDataMgr | cs_recyclebox_recycle | int | WriteUINT32,WriteUINT16,WriteUINT64,WriteUINT32,WriteUINT16,WriteUINT64 |
| 18206 | 18207 | PM_RecycleBoxDataMgr | cs_recyclebox_reward |  |  |
| 18401 | 18402 | PM_TopLevelManager | cs_ger2_unlimitlevel_up | unsigned long, cocos2d::CCArray*, unsigned short, unsigned long | WriteUINT64,WriteUINT16,WriteUINT64,WriteUINT16,WriteUINT64 |
| 18403 | 18404 | PM_TopLevelManager | cs_ger2_gerexpmachine_info |  |  |
| 18405 | 18406 | PM_TopLevelManager | cs_ger2_gerexpmachine_operate | cocos2d::CCArray* | WriteUINT16,WriteUINT64,WriteUINT32 |
| 18407 | 18408 | TK_GerManager | cs_ger2_exchange | unsigned long, unsigned int | WriteUINT64,WriteUINT32 |
| 18409 | 18410 | PM_GerChangeManager | cs_ger2_exchange_shadow | long | WriteUINT64 |
| 18501 | 18502 | PM_ThemeBossManager | cs_titleboss_info |  |  |
| 18505 | 18506 | PM_ThemeBossManager | cs_titleboss_donate | int, int | WriteUINT32,WriteUINT32 |
| 18507 | 18508 | PM_ThemeBossManager | cs_titleboss_qte | int | WriteUINT32 |
| 18509 | 18510 | PM_ThemeBossManager | cs_titleboss_reward | int, int | WriteUINT32,WriteUINT32 |
| 18511 | 18512 | PM_ThemeBossManager | cs_titleboss_welcome |  |  |
| 18513 | 18514 | PM_ThemeBossManager | cs_titleboss_process_reward_info | int | WriteUINT32 |
| 18515 | 18516 | PM_ThemeBossManager | cs_titleboss_world_rank | int, int | WriteUINT32,WriteUINT32 |
| 18517 | 18518 | PM_ThemeBossManager | cs_titleboss_log |  |  |
| 18519 | 18520 | PM_ThemeBossManager | cs_titleboss_rank_reward_info |  |  |
| 18521 | 18522 | PM_ThemeBossManager | cs_titleboss_show_history | unsigned int | WriteUINT32 |
| 18581 | 18582 | PM_ThemeBossManager | cs_titleboss_discount_ticket_info | int | WriteUINT32 |
| 18583 | 18584 | PM_ThemeBossManager | cs_titleboss_discount_ticket_active | long, int | WriteUINT64,WriteUINT32 |
| 18585 | 18586 | PM_ThemeBossManager | cs_titleboss_discount_ticket_cancel | long | WriteUINT64 |
| 18587 | 18588 | PM_ThemeBossManager | cs_titleboss_discount_ticket_read | long | WriteUINT64 |
| 18601 | 18602 | PM_AlphaGerManager | cs_alphaGer_bagList |  |  |
| 18605 | 18606 | PM_AlphaGerManager | cs_alphaGer_attr | long, signed char | WriteUINT64,WriteUINT8 |
| 18609 | 18610 | PM_AlphaGerManager | cs_alphaGer_up_fight | long, signed char, signed char | WriteUINT64,WriteUINT8,WriteUINT8 |
| 18611 | 18612 | PM_AlphaGerManager | cs_alphaGer_down_fight | long, signed char | WriteUINT64,WriteUINT8 |
| 18613 | 18614 | PM_AlphaGerManager | cs_alphaGer_level_up | long | WriteUINT64 |
| 18615 | 18616 | PM_GodSpBreakUpManager | cs_alphaGer_breakInfo | unsigned long | WriteUINT64 |
| 18617 | 18618 | PM_GodSpBreakUpManager | cs_alphaGer_break | unsigned long, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT64 |
| 18619 | 18620 | PM_GodSpBreakUpManager | cs_alphaGer_breakRankTop | unsigned short | WriteUINT16 |
| 18621 | 18622 | PM_GodSpBreakUpManager | cs_alphaGer_breakRank | unsigned short | WriteUINT16 |
| 18623 | 18624 | PM_GodSpBreakUpManager | cs_alphaGer_breakRank_rewardPreview | unsigned short | WriteUINT16 |
| 18626 | 18627 | PM_GodSpBreakUpManager | cs_alphaGer_breakRank_reward | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 18628 | 18629 | PM_GodSpBreakUpManager | cs_alphaGer_breakRank_dailyRewardPreview | unsigned short | WriteUINT16 |
| 18631 | 18632 | PM_AlphaGerManager | cs_alphaGer_up_enormous_exp | unsigned long, unsigned short, unsigned short | WriteUINT64,WriteUINT16,WriteUINT16 |
| 18701 | 18702 | PM_AlphaGerManager | cs_alphaEquip_bagList |  |  |
| 18707 | 18708 | PM_AlphaGerManager | cs_alphaEquip_inlay_diamond | long, signed char, long | WriteUINT64,WriteUINT8,WriteUINT64 |
| 18709 | 18710 | PM_AlphaGerManager | cs_alphaEquip_up_equip | long, signed char, long, signed char | WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT8 |
| 18711 | 18712 | PM_AlphaGerManager | cs_alphaEquip_diamond_reinforce_cost |  |  |
| 18715 | 18716 | PM_AlphaGerManager | cs_alphaEquip_reinforce_diamond | long | WriteUINT64 |
| 18718 | 18719 | PM_AlphaGerManager | cs_alphaEquip_alphaRank | long | WriteUINT64 |
| 18720 | 18721 | PM_AlphaGerManager | cs_alphaEquip_alphaRankUp | long, cocos2d::CCArray* | WriteUINT64,WriteUINT16,WriteUINT32,WriteUINT16,WriteUINT32,WriteUINT16 |
| 18722 | 18723 | PM_AlphaGerManager | cs_alphaEquip_down_equip | long, long, signed char |  |
| 18722 | 18723 | PM_AlphaGerManager | cs_alphaEquip_down_equip_pos | long, unsigned char, signed char | WriteUINT64,WriteUINT8,WriteUINT8 |
| 18725 | 18726 | PM_AlphaGerManager | cs_alphaEquip_spirit | unsigned long, unsigned short | WriteUINT64,WriteUINT16 |
| 18801 | 18802 | PM_ChargeGiftManager | cs_idolking_info |  |  |
| 18803 | 18804 | PM_ChargeGiftManager | cs_idolking_sign |  |  |
| 18805 | 18806 | PM_ChargeGiftManager | cs_idolking_rank_list | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18807 | 18808 | PM_ChargeGiftManager | cs_idolking_help_list | unsigned int, unsigned int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 18809 | 18810 | PM_ChargeGiftManager | cs_idolking_show_luckybag |  |  |
| 18811 | 18812 | PM_ChargeGiftManager | cs_idolking_get_luckybag |  |  |
| 18813 | 18814 | PM_ChargeGiftManager | cs_idolking_send_luckybag | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18815 | 18816 | PM_ChargeGiftManager | cs_idolking_notice | unsigned int, std::basic_string<char, std::char_traits<char>, std::allocator<char> > | WriteUINT32,Write |
| 18817 | 18818 | PM_ChargeGiftManager | cs_idolking_notice_list |  |  |
| 18819 | 18820 | PM_ChargeGiftManager | cs_idolking_research | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18821 | 18822 | PM_ChargeGiftManager | cs_idolking_send_gift | unsigned int, unsigned int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 18823 | 18824 | PM_ChargeGiftManager | cs_idolking_gift_history |  |  |
| 18825 | 18826 | PM_ChargeGiftManager | cs_idolking_rankReward | unsigned char | WriteUINT8 |
| 18827 | 18828 | PM_ChargeGiftManager | cs_idolking_data |  |  |
| 18829 | 18830 | PM_ChargeGiftManager | cs_idolking_detail | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 18894 | 18895 | PM_ChargeGiftManager | cs_idolking_heat_rank_list |  |  |
| 18901 | 18902 | PM_PDDManager | cs_pdd_info |  |  |
| 18904 | 18905 | PM_PDDManager | cs_pdd_all_team | unsigned char | WriteUINT8 |
| 18908 | 18909 | PM_PDDManager | cs_pdd_search_team | unsigned char, unsigned int | WriteUINT8,WriteUINT32 |
| 18912 | 18913 | PM_PDDManager | cs_pdd_my_order | unsigned char | WriteUINT8 |
| 18915 | 18916 | PM_PDDManager | cs_pdd_gain_reward | unsigned int | WriteUINT32 |
| 19001 | 19002 | PM_FarmerBattleManager | cs_farmerBattle_time |  |  |
| 19003 | 19004 | PM_FarmerBattleManager | cs_farmerBattle_systemBuff_time |  |  |
| 19005 | 19006 | PM_FarmerBattleManager | cs_farmerBattle_read |  |  |
| 19007 | 19008 | PM_FarmerBattleManager | cs_farmerBattle_energy |  |  |
| 19009 | 19010 | PM_FarmerBattleManager | cs_farmerBattle_info |  |  |
| 19011 | 19012 | PM_FarmerBattleManager | cs_farmerBattle_choose_camp | unsigned char | WriteUINT8 |
| 19013 | 19014 | PM_FarmerBattleManager | cs_farmerBattle_area_info | unsigned char | WriteUINT8 |
| 19015 | 19016 | PM_FarmerBattleManager | cs_farmerBattle_area_do | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 19017 | 19018 | PM_FarmerBattleManager | cs_farmerBattle_report |  |  |
| 19020 | 19021 | PM_FarmerBattleManager | cs_farmerBattle_rank | unsigned char | WriteUINT8 |
| 19023 | 19024 | PM_FarmerBattleManager | cs_farmerBattle_steal |  |  |
| 19025 | 19026 | PM_FarmerBattleManager | cs_farmerBattle_buy_energy |  |  |
| 19029 | 19030 | PM_FarmerBattleManager | cs_farmerBattle_bag |  |  |
| 19031 | 19032 | PM_FarmerBattleManager | cs_farmerBattle_reward | unsigned char | WriteUINT8 |
| 19101 | 19102 | PM_MagicFurnaceManager | cs_magicFurnace_time |  |  |
| 19103 | 19104 | PM_MagicFurnaceManager | cs_magicFurnace_item |  |  |
| 19108 | 19109 | PM_MagicFurnaceManager | cs_magicFurnace_short_info |  |  |
| 19110 | 19111 | PM_MagicFurnaceManager | cs_magicFurnace_reward |  |  |
| 19114 | 19115 | PM_MagicFurnaceManager | cs_magicFurnace_info |  |  |
| 19117 | 19118 | PM_MagicFurnaceManager | cs_magicFurnace_do |  | WriteUINT16,WriteUINT64,WriteUINT32,WriteUINT8,WriteUINT16,WriteUINT64,WriteUINT32,WriteUINT8,WriteUINT16,WriteUINT64,WriteUINT32,WriteUINT8 |
| 19119 | 19120 | PM_MagicFurnaceManager | cs_magicFurnace_box |  |  |
| 19121 | 19122 | PM_MagicFurnaceManager | cs_magicFurnace_exp | unsigned char, std::vector<unsigned long, std::allocator<unsigned long> > | WriteUINT8,WriteUINT16,WriteUINT64 |
| 19201 | 19202 | PM_EatKingManager | cs_foodie_time |  |  |
| 19203 | 19204 | PM_EatKingManager | cs_foodie_info |  |  |
| 19205 | 19206 | PM_EatKingManager | cs_foodie_start |  |  |
| 19207 | 19208 | PM_EatKingManager | cs_foodie_eat |  |  |
| 19209 | 19210 | PM_EatKingManager | cs_foodie_end |  |  |
| 19211 | 19212 | PM_EatKingManager | cs_foodie_task |  |  |
| 19214 | 19215 | PM_EatKingManager | cs_foodie_commit_task | unsigned short | WriteUINT16 |
| 19216 | 19217 | PM_EatKingManager | cs_foodie_buy_count |  |  |
| 19218 | 19219 | PM_EatKingManager | cs_foodie_rank |  |  |
| 19221 | 19222 | PM_EatKingManager | cs_foodie_reward |  |  |
| 19301 | 19302 | PM_GoldenMinerManager | cs_goldenminer_time |  |  |
| 19303 | 19304 | PM_GoldenMinerManager | cs_goldenminer_info |  |  |
| 19305 | 19306 | PM_GoldenMinerManager | cs_goldenminer_exchange | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 19307 | 19308 | PM_GoldenMinerManager | cs_goldenminer_startmatch |  |  |
| 19311 | 19312 | PM_GoldenMinerManager | cs_goldenminer_cancelmatch |  |  |
| 19314 | 19315 | PM_GoldenMinerManager | cs_goldenminer_gameinfo |  |  |
| 19317 | 19318 | PM_GoldenMinerManager | cs_goldenminer_catch | unsigned char, int | WriteUINT8,WriteUINT32 |
| 19320 | 19321 | PM_GoldenMinerManager | cs_goldenminer_task |  |  |
| 19323 | 19324 | PM_GoldenMinerManager | cs_goldenminer_commit_task | short | WriteUINT16 |
| 19325 | 19326 | PM_GoldenMinerManager | cs_goldenminer_rank |  |  |
| 19328 | 19329 | PM_GoldenMinerManager | cs_goldenminer_reward |  |  |
| 19331 | 19332 | PM_GoldenMinerManager | cs_goldenminer_gaming |  |  |
| 19334 | 19335 | PM_GoldenMinerManager | cs_goldenMiner_pay_reward |  |  |
| 19336 | 19337 | PM_GoldenMinerManager | cs_goldenMiner_quit |  |  |
| 19401 | 19402 | PM_RoomChatManager | cs_chat_worldRoom |  |  |
| 19404 | 19405 | PM_RoomChatManager | cs_chat_bubbleEmoji |  |  |
| 19406 | 19407 | PM_RoomChatManager | cs_chat_enter | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 19408 | 19409 | PM_RoomChatManager | cs_chat_randomEnter |  |  |
| 19409 | 19410 | PM_RoomChatManager | cs_chat_create | unsigned int | WriteUINT32 |
| 19411 | 19412 | PM_RoomChatManager | cs_chat_chooseBubble | unsigned int | WriteUINT32 |
| 19413 | 19414 | PM_RoomChatManager | cs_chat_send | unsigned char, unsigned char, unsigned char, std::basic_string<char, std::char_traits<char>, std::allocator<char> > | WriteUINT8,WriteUINT8,WriteUINT8,Write |
| 19418 | 19419 | PM_RoomChatManager | cs_chat_history |  |  |
| 19420 | 19421 | PM_RoomChatManager | cs_chat_common | std::vector<int, std::allocator<int> >& | WriteUINT16,WriteUINT32 |
| 19421 | 19422 | PM_RoomChatManager | cs_chat_common_click | std::vector<int, std::allocator<int> >& | WriteUINT16,WriteUINT32 |
| 19424 | 19425 | TK_ChatDataManager | cs_chat_invite_code | unsigned int | WriteUINT32 |
| 19501 | 19502 | PM_LuckyPointsManager | cs_luckyPoints_time |  |  |
| 19503 | 19504 | PM_LuckyPointsManager | cs_luckyPoints_room |  |  |
| 19506 | 19507 | PM_LuckyPointsManager | cs_luckyPoints_info |  |  |
| 19508 | 19509 | PM_LuckyPointsManager | cs_luckyPoints_startMatch | unsigned char | WriteUINT8 |
| 19510 | 19511 | PM_LuckyPointsManager | cs_luckyPoints_cancelMatch |  |  |
| 19512 | 19513 | PM_LuckyPointsManager | cs_luckyPoints_gameInfo |  |  |
| 19516 | 19517 | PM_LuckyPointsManager | cs_luckyPoints_exchange | unsigned char | WriteUINT8 |
| 19519 | 19520 | PM_LuckyPointsManager | cs_luckyPoints_task |  |  |
| 19522 | 19523 | PM_LuckyPointsManager | cs_luckyPoints_commit_task | unsigned short | WriteUINT16 |
| 19524 | 19525 | PM_LuckyPointsManager | cs_luckyPoints_rank |  |  |
| 19527 | 19528 | PM_LuckyPointsManager | cs_luckyPoints_msgList |  |  |
| 19530 | 19531 | PM_LuckyPointsManager | cs_luckyPoints_friend_status |  |  |
| 19533 | 19534 | PM_LuckyPointsManager | cs_luckyPoints_invite | unsigned int | WriteUINT32 |
| 19535 | 19536 | PM_LuckyPointsManager | cs_luckyPoints_gaming_team |  |  |
| 19538 | 19539 | PM_LuckyPointsManager | cs_luckyPoints_join | unsigned int, unsigned char, unsigned char | WriteUINT32,WriteUINT8,WriteUINT8 |
| 19540 | 19541 | PM_LuckyPointsManager | cs_luckyPoints_answer | unsigned short, unsigned char | WriteUINT16,WriteUINT8 |
| 19542 | 19543 | PM_LuckyPointsManager | cs_luckyPoints_roll | unsigned char | WriteUINT8 |
| 19601 | 19602 | PM_RegressionActivityManager | cs_comeback_time |  |  |
| 19603 | 19604 | PM_RegressionActivityManager | cs_comeback_info |  |  |
| 19607 | 19608 | PM_RegressionActivityManager | cs_comeback_invite_friends |  |  |
| 19609 | 19610 | PM_RegressionActivityManager | cs_comeback_get_reward | unsigned short, unsigned char | WriteUINT16,WriteUINT8 |
| 19611 | 19612 | PM_RegressionActivityManager | cs_comeback_input_code | char const* | Write |
| 19613 | 19614 | PM_RegressionActivityManager | cs_comeback_checknode_info |  |  |
| 19701 | 19702 | PM_HongbaoManager | cs_candy_time |  |  |
| 19703 | 19704 | PM_HongbaoManager | cs_candy_rank | PM_Candy_PageType | WriteUINT8 |
| 19707 | 19708 | PM_HongbaoManager | cs_candy_gain | PM_Candy_PageType, unsigned int, unsigned char | WriteUINT8,WriteUINT32,WriteUINT8 |
| 19709 | 19710 | PM_HongbaoManager | cs_candy_richrank |  |  |
| 19712 | 19713 | PM_HongbaoManager | cs_candy_gainrich | unsigned int | WriteUINT32 |
| 19714 | 19715 | PM_HongbaoManager | cs_candy_shop |  |  |
| 19717 | 19718 | PM_HongbaoManager | cs_candy_exchange | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 19719 | 19720 | PM_HongbaoManager | cs_candy_reward | PM_Candy_PageType | WriteUINT8 |
| 19723 | 19724 | PM_HongbaoManager | cs_candy_sendrich | unsigned int | WriteUINT32 |
| 19801 | 19802 | PM_MedalManager | cs_medal_info |  |  |
| 19803 | 19804 | PM_MedalManager | cs_medal_handbook |  |  |
| 19805 | 19806 | PM_MedalManager | cs_medal_get_list |  |  |
| 19807 | 19808 | PM_MedalManager | cs_medal_get | int | WriteUINT32 |
| 19810 | 19811 | PM_MedalManager | cs_medal_psionics |  |  |
| 19812 | 19813 | PM_MedalManager | cs_medal_active | int | WriteUINT32 |
| 19816 | 19817 | PM_MedalManager | cs_medal_wear | long, long, signed char, signed char, bool | WriteUINT64,WriteUINT64,WriteUINT8,WriteUINT8,WriteUINT8 |
| 19818 | 19819 | PM_MedalManager | cs_medal_trans | long, signed char | WriteUINT64,WriteUINT8 |
| 19820 | 19821 | PM_MedalManager | cs_medal_up | long, signed char | WriteUINT64,WriteUINT8 |
| 19822 | 19823 | PM_MedalManager | cs_medal_break | long | WriteUINT64 |
| 19824 | 19825 | PM_MedalManager | cs_medal_destroy | long | WriteUINT64 |
| 19901 | 19902 | PM_TeamShadowManager | cs_mirage_gerlist |  |  |
| 19905 | 19906 | PM_TeamShadowManager | cs_mirage_standup | unsigned long, unsigned char | WriteUINT8,WriteUINT64 |
| 19907 | 19908 | PM_TeamShadowManager | cs_mirage_unload | unsigned char | WriteUINT8 |
| 19909 | 19910 | PM_TeamShadowManager | cs_mirage_move_pos | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 19915 | 19916 | PM_ShadowPvpManager | cs_mirageRank_info |  |  |
| 19917 | 19918 | PM_ShadowPvpManager | cs_mirageRank_topRank |  |  |
| 19920 | 19921 | PM_ShadowPvpManager | cs_mirageRank_buyTimes | unsigned char | WriteUINT8 |
| 19922 | 19923 | PM_ShadowPvpManager | cs_mirageRank_refresh |  |  |
| 19924 | 19925 | PM_ShadowPvpManager | cs_mirageRank_fight | unsigned int | WriteUINT32 |
| 19926 | 19927 | PM_ShadowPvpManager | cs_mirageRank_task |  |  |
| 19929 | 19930 | PM_ShadowPvpManager | cs_mirageRank_drawTask | unsigned short |  |
| 19931 | 19932 | PM_ShadowPvpManager | cs_mirageRank_reddot |  |  |
| 19933 | 19934 | PM_ShadowPvpManager | cs_mirageRank_shop |  |  |
| 19936 | 19937 | PM_ShadowPvpManager | cs_mirageRank_buy | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 19938 | 19939 | PM_ShadowPvpManager | cs_mirageRank_record |  |  |
| 19941 | 19942 | PM_ShadowPvpManager | cs_mirageRank_showRank |  |  |
| 20103 | 20104 | PM_TaskSystemInterface | cs_task_get_info |  |  |
| 20105 | 20106 | PM_TaskSystemInterface | cs_task_operate | unsigned char, unsigned int | WriteUINT8,WriteUINT32 |
| 20105 | 20106 | TK_LayerUnionOrz | cs_task_operate | unsigned int | WriteUINT8,WriteUINT32 |
| 20205 | 20206 | PM_HomeLandInterface | cs_homestead_get_info |  |  |
| 20207 | 20208 | PM_HomeLandInterface | cs_homestead_get_friend_info | unsigned int | WriteUINT32 |
| 20209 | 20210 | PM_HomeLandInterface | cs_homestead_unlock_machine | unsigned char | WriteUINT8 |
| 20211 | 20212 | PM_HomeLandInterface | cs_homestead_uproot_seed | unsigned char | WriteUINT8 |
| 20213 | 20214 | PM_HomeLandInterface | cs_homestead_harvest | unsigned char | WriteUINT8 |
| 20215 | 20216 | PM_HomeLandInterface | cs_homestead_seeding | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 20218 | 20219 | PM_HomeLandInterface | cs_homestead_change_ger | unsigned long | WriteUINT64 |
| 20220 | 20221 | PM_HomeLandInterface | cs_homestead_mating | unsigned int | WriteUINT32 |
| 20223 | 20224 | PM_HomeLandInterface | cs_homestead_addenergy | unsigned int, unsigned char | WriteUINT32,WriteUINT8 |
| 20226 | 20227 | PM_HomeLandInterface | cs_homestead_get_log |  |  |
| 20228 | 20229 | PM_HomeLandInterface | cs_homestead_get_friend_log | unsigned int | WriteUINT32 |
| 20233 | 20234 | PM_HomeLandInterface | cs_homestead_compose | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 20235 | 20236 | PM_HomeLandInterface | cs_homestead_compose_list |  |  |
| 20301 | 20302 | PM_DiscountManager | cs_discount_activity_list |  |  |
| 20304 | 20305 | PM_DiscountManager | cs_discount_exchange_info |  |  |
| 20310 | 20311 | PM_DiscountManager | cs_discount_exchange | unsigned int | WriteUINT32,WriteUINT32 |
| 20312 | 20313 | PM_DiscountManager | cs_discount_pay_activity_info |  |  |
| 20315 | 20316 | PM_DiscountManager | cs_discount_pay_activity | unsigned int | WriteUINT32,WriteUINT32 |
| 20401 | 20402 | PM_DiscountManager | cs_panicbuy_info |  |  |
| 20404 | 20405 | PM_LayerPanicBuy | cs_panicbuy_once | unsigned short | WriteUINT32 |
| 20501 | 20502 | TK_GroupData | cs_generalteam_create | unsigned int, unsigned char | WriteUINT32,WriteUINT8 |
| 20503 | 20504 | TK_GroupData | cs_generalteam_invite | unsigned int | WriteUINT32 |
| 20506 | 20507 | TK_GroupData | cs_generalteam_invite_response | unsigned char, unsigned long, unsigned int, unsigned char, unsigned char | WriteUINT8,WriteUINT64,WriteUINT32,WriteUINT8,WriteUINT8 |
| 20511 | 20512 | TK_GroupData | cs_generalteam_leaveteam |  |  |
| 20513 | 20514 | TK_GroupData | cs_generalteam_disbandteam |  |  |
| 20515 | 20516 | TK_GroupData | cs_generalteam_kick | unsigned int | WriteUINT32 |
| 20517 | 20518 | TK_GroupData | cs_generalteam_change_authority | unsigned char, unsigned int | WriteUINT8,WriteUINT32 |
| 20519 | 20520 | TK_GroupData | cs_generalteam_talk | std::basic_string<char, std::char_traits<char>, std::allocator<char> > | Write |
| 20522 | 20523 | TK_GroupData | cs_generalteam_info |  |  |
| 20524 | 20525 | TK_GroupData | cs_generalteam_change_teamtype | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 20601 | 20602 | TK_GerManager | cs_awake_ger | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 20603 | 20604 | TK_GerManager | cs_awake_recast_ger | unsigned long, unsigned char, unsigned char | WriteUINT64,WriteUINT8,WriteUINT8 |
| 20605 | 20606 | TK_GerManager | cs_awake_exchange_skill | unsigned long, unsigned char, unsigned int | WriteUINT64,WriteUINT8,WriteUINT32 |
| 20608 | 20609 | TK_GerManager | cs_awake_cancel_skill | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 20701 | 20702 | PM_DailyRewardDataManager | cs_sign_reward_info |  |  |
| 20704 | 20705 | PM_DailyRewardDataManager | cs_sign_reward | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 20801 | 20802 | PM_HomeLandManager | cs_home_info |  |  |
| 20803 | 20804 | PM_HomeLandManager | cs_home_build | int | WriteUINT32 |
| 20805 | 20806 | PM_HomeLandManager | cs_home_up_stage |  |  |
| 20809 | 20810 | PM_HomeLandManager | cs_home_get_friend | int, char const* | WriteUINT32 |
| 20811 | 20812 | PM_HomeLandManager | cs_home_task_info |  |  |
| 20813 | 20814 | PM_HomeLandManager | cs_home_task_operate | unsigned char, int, int, std::vector<unsigned long, std::allocator<unsigned long> > | WriteUINT8,WriteUINT32,WriteUINT16,WriteUINT64,WriteUINT32 |
| 20816 | 20817 | PM_HomeLandManager | cs_home_bounty_task_info |  |  |
| 20818 | 20819 | PM_HomeLandManager | cs_home_cirrus_info | unsigned int | WriteUINT32 |
| 20818 | 20819 | PM_HomeLandManager | cs_home_cirrus_info2 | int | WriteUINT32 |
| 20820 | 20821 | PM_HomeLandManager | cs_home_cirrus_fight | int | WriteUINT32 |
| 20822 | 20823 | PM_HomeLandManager | cs_home_cirrus_operate | int, int, unsigned long | WriteUINT32,WriteUINT32,WriteUINT64 |
| 20825 | 20826 | PM_HomeLandManager | cs_home_exchange | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 20901 | 20902 | PM_RoleSkinData | cs_skin_compose | int | WriteUINT32 |
| 20903 | 20904 | PM_RoleSkinData | cs_skin_activate | int, signed char | WriteUINT32,WriteUINT8 |
| 20905 | 20906 | PM_RoleSkinData | cs_skin_equip | int | WriteUINT32 |
| 20907 | 20908 | PM_RoleSkinData | cs_skin_equip_down |  |  |
| 20911 | 20912 | PM_RoleSkinData | cs_skin_info |  |  |
| 20915 | 20916 | PM_FightSkinManager | cs_skin_damage_skin_info |  |  |
| 20918 | 20919 | PM_FightSkinManager | cs_skin_damage_skin_choose | unsigned char | WriteUINT8 |
| 20920 | 20921 | PM_FightSkinManager | cs_skin_damage_skin_active | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 21009 | 21010 | PM_MatchManager | cs_match_room_ready | int | WriteUINT32 |
| 21011 | 21012 | PM_MatchManager | cs_match_room_exit | int | WriteUINT32 |
| 21203 | 21204 | TK_GroupData | cs_doublematch_lineup |  |  |
| 21208 | 21209 | TK_GroupData | cs_doublematch_update_lineup | cocos2d::CCArray* | WriteUINT16,WriteUINT64,WriteUINT32 |
| 21211 | 21212 | PM_DoubleBattleManager | cs_doublematch_sign |  |  |
| 21213 | 21214 | PM_DoubleBattleManager | cs_doublematch_cancel |  |  |
| 21215 | 21216 | PM_DoubleBattleManager | cs_doublematch_times_buy |  |  |
| 21217 | 21218 | PM_DoubleBattleManager | cs_doublematch_roleinfo |  |  |
| 21219 | 21220 | PM_DoubleBattleManager | cs_doublematch_rankinfo | signed char, int, int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 21223 | 21224 | PM_DoubleBattleManager | cs_doublematch_record_list | int, signed char, int | WriteUINT32,WriteUINT8,WriteUINT32 |
| 21225 | 21226 | PM_DoubleBattleManager | cs_doublematch_replay | cocos2d::CCObject* | WriteUINT64 |
| 21301 | 21302 | TK_GerManager | cs_crystal_uplevel | unsigned char, unsigned long, unsigned long | WriteUINT8,WriteUINT64,WriteUINT64 |
| 21303 | 21304 | TK_GerManager | cs_crystal_uprank | unsigned char, unsigned long, unsigned long | WriteUINT8,WriteUINT64,WriteUINT64 |
| 21306 | 21307 | TK_GerManager | cs_crystal_info | unsigned long | WriteUINT64 |
| 21501 | 21502 | PM_ConquestManager | cs_conquerisland_sign |  |  |
| 21503 | 21504 | PM_ConquestManager | cs_conquerisland_buy |  |  |
| 21505 | 21506 | PM_ConquestManager | cs_conquerisland_info |  |  |
| 21507 | 21508 | PM_ConquestManager | cs_conquerisland_unrequest |  |  |
| 21510 | 21511 | PM_ConquestManager | cs_conquerisland_war_base_info |  |  |
| 21512 | 21513 | PM_ConquestManager | cs_conquerisland_role_dtl | int, int | WriteUINT32,WriteUINT32 |
| 21514 | 21515 | PM_ConquestManager | cs_conquerisland_move | signed char | WriteUINT8 |
| 21516 | 21517 | PM_ConquestManager | cs_conquerisland_stop |  |  |
| 21518 | 21519 | PM_ConquestManager | cs_conquerisland_centre_dtl | signed char | WriteUINT8 |
| 21520 | 21521 | PM_ConquestManager | cs_conquerisland_attack | int, int, signed char | WriteUINT32,WriteUINT32,WriteUINT8 |
| 21522 | 21523 | PM_ConquestManager | cs_conquerisland_centre_occupy | signed char | WriteUINT8 |
| 21524 | 21525 | PM_ConquestManager | cs_conquerisland_reborn |  |  |
| 21526 | 21527 | PM_ConquestManager | cs_conquerisland_replay | long | WriteUINT64 |
| 21534 | 21535 | PM_ConquestManager | cs_conquerisland_self |  |  |
| 21536 | 21537 | PM_ConquestManager | cs_conquerisland_get_rank |  |  |
| 21539 | 21540 | PM_ConquestManager | cs_conquerisland_talk | char const* | Write |
| 21540 | 21541 | PM_ConquestManager | cs_conquerisland_get_talk |  |  |
| 21544 | 21545 | PM_ConquestManager | cs_conquerisland_use_plane_skill | unsigned char, unsigned int, unsigned int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 21550 | 21551 | PM_ConquestManager | cs_conquerisland_use_plane_laser | cocos2d::CCArray* | WriteUINT16,WriteUINT32,WriteUINT32,WriteUINT32 |
| 21602 | 21603 | ItemManager | cs_diamond_combine | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 21604 | 21605 | TK_TeamData | cs_diamond_equip | unsigned long, unsigned short, unsigned char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 21606 | 21607 | TK_TeamData | cs_diamond_demount | unsigned long, unsigned short, unsigned char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 21608 | 21609 | TK_TeamData | cs_diamond_demount_multi | unsigned short | WriteUINT16 |
| 21611 | 21612 | PM_GerGodEquipMentManager | cs_diamond_holygrail_info | long | WriteUINT64 |
| 21613 | 21614 | PM_GerGodEquipMentManager | cs_diamond_holygrail_sacrifice | long, long | WriteUINT64,WriteUINT64 |
| 21615 | 21616 | PM_GerGodEquipMentManager | cs_diamond_holygrail_uplevel | long | WriteUINT64 |
| 21617 | 21618 | ItemManager | cs_diamond_batch_combine | std::vector<unsigned long, std::allocator<unsigned long> >& | WriteUINT16,WriteUINT64 |
| 21720 | 21721 | PM_BalanceTrainerManager | cs_balancetrainer_info |  |  |
| 21722 | 21723 | PM_BalanceTrainerManager | cs_balancetrainer_levelup | unsigned int, unsigned int, cocos2d::CCArray* | WriteUINT32,WriteUINT32,WriteUINT16,WriteUINT64,WriteUINT64 |
| 21801 | 21802 | PM_FishManager | cs_fishing_info |  |  |
| 21803 | 21804 | PM_FishManager | cs_fishing_rod_open | signed char | WriteUINT8 |
| 21805 | 21806 | PM_FishManager | cs_fishing_rod_close | unsigned int | WriteUINT32 |
| 21809 | 21810 | PM_FishManager | cs_fishing_creel_info |  |  |
| 21811 | 21812 | PM_FishManager | cs_fishing_upgrade_tool | signed char | WriteUINT8 |
| 21813 | 21814 | PM_FishManager | cs_fishing_buy_count | int | WriteUINT8 |
| 21815 | 21816 | PM_FishManager | cs_fishing_change_pool | signed char | WriteUINT8 |
| 21817 | 21818 | PM_FishManager | cs_fishing_unlock_skin | signed char | WriteUINT8 |
| 21819 | 21820 | PM_FishManager | cs_fishing_change_skin | signed char | WriteUINT8 |
| 21901 | 21902 | PM_CookManager | cs_cooking_info |  |  |
| 21903 | 21904 | PM_CookManager | cs_cooking_make_food | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 21905 | 21906 | PM_CookManager | cs_cooking_feed | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 21907 | 21908 | PM_CookManager | cs_cooking_icon |  |  |
| 22001 | 22002 | PM_Anniversary4Manager | cs_anniversary4_info |  |  |
| 22005 | 22006 | PM_Anniversary4Manager | cs_anniversary4_pickup | unsigned int | WriteUINT32 |
| 22010 | 22011 | PM_Anniversary4Manager | cs_anniversary4_unlock_reward |  |  |
| 22012 | 22013 | PM_Anniversary4Manager | cs_anniversary4_open_reward | unsigned int | WriteUINT32 |
| 22014 | 22015 | PM_Anniversary4Manager | cs_anniversary4_shop | unsigned int | WriteUINT32 |
| 22017 | 22018 | PM_Anniversary4Manager | cs_anniversary4_shop_buy | unsigned int, unsigned int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 22101 | 22102 | PM_FishingMatchManager | cs_fishingCompetition_info |  |  |
| 22103 | 22104 | PM_FishingMatchManager | cs_fishingCompetition_rod_open |  |  |
| 22105 | 22106 | PM_FishingMatchManager | cs_fishingCompetition_rod_close | unsigned int | WriteUINT32 |
| 22107 | 22108 | PM_FishingMatchManager | cs_fishingCompetition_rank |  |  |
| 22111 | 22112 | PM_FishingMatchManager | cs_fishingCompetition_reward |  |  |
| 22201 | 22202 | PM_PracticelandManager | cs_practiceland_info |  |  |
| 22205 | 22206 | PM_PracticelandManager | cs_practiceland_buy | int | WriteUINT32 |
| 22207 | 22208 | PM_PracticelandManager | cs_practiceland_challenge_level | int | WriteUINT32 |
| 22210 | 22211 | PM_PracticelandManager | cs_practiceland_mapinfo |  |  |
| 22212 | 22213 | PM_PracticelandManager | cs_practiceland_step_buy | int | WriteUINT32 |
| 22214 | 22215 | PM_PracticelandManager | cs_practiceland_move | int, int | WriteUINT32,WriteUINT32 |
| 22216 | 22217 | PM_PracticelandManager | cs_practiceland_fight |  |  |
| 22218 | 22219 | PM_PracticelandManager | cs_practiceland_exit |  |  |
| 22301 | 22302 | PM_RaiseManager | cs_petRaise_info |  |  |
| 22307 | 22308 | PM_RaiseManager | cs_petRaise_get_pet | unsigned char, unsigned long | WriteUINT8,WriteUINT64 |
| 22309 | 22310 | PM_RaiseManager | cs_petRaise_free | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22311 | 22312 | PM_RaiseManager | cs_petRaise_feed | unsigned long, unsigned int, unsigned char, unsigned short | WriteUINT64,WriteUINT32,WriteUINT8,WriteUINT16 |
| 22313 | 22314 | PM_RaiseManager | cs_petRaise_upgrade_info | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22315 | 22316 | PM_RaiseManager | cs_petRaise_upgrade | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22317 | 22318 | PM_RaiseManager | cs_petRaise_all_pet |  |  |
| 22319 | 22320 | PM_RaiseManager | cs_petRaise_pet_master | unsigned short | WriteUINT16 |
| 22323 | 22324 | PM_RaiseManager | cs_petRaise_my_pet |  |  |
| 22327 | 22328 | PM_RaiseManager | cs_petRaise_rank | unsigned char | WriteUINT8 |
| 22330 | 22331 | PM_RaiseManager | cs_petRaise_adventure | unsigned short, unsigned char, unsigned short | WriteUINT16,WriteUINT8,WriteUINT16 |
| 22332 | 22333 | PM_RaiseManager | cs_petRaise_adventure_award | unsigned char | WriteUINT8 |
| 22339 | 22340 | PM_RaiseManager | cs_petRaise_end_reward | unsigned char | WriteUINT8 |
| 22341 | 22342 | PM_RaiseManager | cs_petRaise_unlock_scene | unsigned char | WriteUINT8 |
| 22343 | 22344 | PM_RaiseManager | cs_petRaise_replace | unsigned short | WriteUINT16 |
| 22401 | 22402 | PM_Festival2019Manager | cs_festival2019_info |  |  |
| 22403 | 22404 | PM_Festival2019Manager | cs_festival2019_draw | int | WriteUINT8 |
| 22405 | 22406 | PM_Festival2019Manager | cs_festival2019_exchange | int, int | WriteUINT16,WriteUINT16 |
| 22501 | 22502 | PM_ExtremeFightManager | cs_extremeFight_info |  |  |
| 22505 | 22506 | PM_ExtremeFightManager | cs_extremeFight_mirrorList |  |  |
| 22507 | 22508 | PM_ExtremeFightManager | cs_extremeFight_chooseMirror | unsigned int | WriteUINT32 |
| 22509 | 22510 | PM_ExtremeFightManager | cs_extremeFight_buyCount |  |  |
| 22511 | 22512 | PM_ExtremeFightManager | cs_extremeFight_fight |  |  |
| 22513 | 22514 | PM_ExtremeFightManager | cs_extremeFight_rank | unsigned char | WriteUINT8 |
| 22517 | 22518 | PM_ExtremeFightManager | cs_extremeFight_refreshMirror |  |  |
| 22601 | 22602 | PM_VendingMachineManager | cs_vendingMachine_info |  |  |
| 22603 | 22604 | PM_VendingMachineManager | cs_vendingMachine_buy | unsigned int | WriteUINT32 |
| 22605 | 22606 | PM_VendingMachineManager | cs_vendingMachine_fixed_bonus | unsigned short | WriteUINT16 |
| 22607 | 22608 | PM_VendingMachineManager | cs_vendingMachine_reward_preview |  |  |
| 22609 | 22610 | PM_VendingMachineManager | cs_vendingMachine_cash_counts |  |  |
| 22701 | 22702 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_info |  |  |
| 22705 | 22706 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_create |  |  |
| 22709 | 22710 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_all_team | unsigned char | WriteUINT8 |
| 22712 | 22713 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_search | unsigned int | WriteUINT32 |
| 22714 | 22715 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_join | unsigned int | WriteUINT32 |
| 22716 | 22717 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_invite | unsigned int | WriteUINT32 |
| 22718 | 22719 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_answer | unsigned short, unsigned char | WriteUINT16,WriteUINT8 |
| 22721 | 22722 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_commit_task | unsigned short | WriteUINT16 |
| 22724 | 22725 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_reward | unsigned char | WriteUINT8 |
| 22727 | 22728 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_bountyTask_info |  |  |
| 22730 | 22731 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_bountyTask_commit | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22732 | 22733 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_red |  |  |
| 22734 | 22735 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_info |  |  |
| 22737 | 22738 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_open |  |  |
| 22739 | 22740 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_active |  |  |
| 22741 | 22742 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_fight |  |  |
| 22743 | 22744 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_box |  |  |
| 22745 | 22746 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_give | unsigned int | WriteUINT32 |
| 22747 | 22748 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_boss_view_other | unsigned int | WriteUINT32 |
| 22749 | 22750 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_kick_info | unsigned int | WriteUINT32 |
| 22751 | 22752 | PM_FriendshipCompetitionManager | cs_friendshipCompetition_kick | unsigned int | WriteUINT32 |
| 22753 | 22754 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_enter | unsigned int | WriteUINT32 |
| 22759 | 22760 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_unlock | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 22761 | 22762 | PM_FriendshipCampManager | cs_friendshipCompetition_plant_buy | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22763 | 22764 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_plant_manure | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 22765 | 22766 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_plant_worm | unsigned char | WriteUINT8 |
| 22767 | 22768 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_plant_gain | unsigned char | WriteUINT8 |
| 22769 | 22770 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_animal_buy | unsigned char, unsigned char, unsigned short | WriteUINT8,WriteUINT8,WriteUINT16 |
| 22771 | 22772 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_animal_map |  |  |
| 22774 | 22775 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_animal_go | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 22776 | 22777 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_animal_gain | unsigned char | WriteUINT8 |
| 22778 | 22779 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_update |  |  |
| 22780 | 22781 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_tent_list |  |  |
| 22782 | 22783 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_change_skin | unsigned short | WriteUINT16 |
| 22784 | 22785 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_player_list | unsigned char | WriteUINT8 |
| 22787 | 22788 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_steal | unsigned int | WriteUINT32 |
| 22789 | 22790 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_player_random |  |  |
| 22794 | 22795 | PM_FriendshipCampManager | cs_friendshipCompetition_camp_plant_list |  |  |
| 22801 | 22802 | PM_SumChargeManager | cs_totalDaysPay_status |  |  |
| 22803 | 22804 | PM_SumChargeManager | cs_totalDaysPay_info |  |  |
| 22805 | 22806 | PM_SumChargeManager | cs_totalDaysPay_get | unsigned short, unsigned char, unsigned char | WriteUINT16,WriteUINT8,WriteUINT8 |
| 22808 | 22809 | PM_SumChargeManager | cs_totalDaysPay_get_all |  |  |
| 22901 | 22902 | PM_PinGoManager | cs_pingou_info |  |  |
| 22904 | 22905 | PM_PinGoManager | cs_pingou_bingoList |  |  |
| 22907 | 22908 | PM_PinGoManager | cs_pingou_rank |  |  |
| 22911 | 22912 | PM_PinGoManager | cs_pingou_time |  |  |
| 23001 | 23002 | PM_PuzzleManager | cs_puzzle_info |  |  |
| 23007 | 23008 | PM_PuzzleManager | cs_puzzle_fight_dungeon | unsigned short | WriteUINT16 |
| 23009 | 23010 | PM_PuzzleManager | cs_puzzle_enter_dungeon | unsigned short | WriteUINT16 |
| 23011 | 23012 | PM_PuzzleManager | cs_puzzle_buy_count |  |  |
| 23013 | 23014 | PM_PuzzleManager | cs_puzzle_buy_step |  |  |
| 23015 | 23016 | PM_PuzzleManager | cs_puzzle_cube_move | signed char, signed char, signed char, signed char | WriteUINT8,WriteUINT8,WriteUINT8,WriteUINT8 |
| 23017 | 23018 | PM_PuzzleManager | cs_puzzle_cube_fight | signed char, signed char | WriteUINT8,WriteUINT8 |
| 23019 | 23020 | PM_PuzzleManager | cs_puzzle_check |  |  |
| 23021 | 23022 | PM_PuzzleManager | cs_puzzle_rank | unsigned short | WriteUINT16 |
| 23024 | 23025 | PM_PuzzleManager | cs_puzzle_stop_game |  |  |
| 23028 | 23029 | PM_PuzzleManager | cs_puzzle_cube_reward |  |  |
| 23101 | 23102 | PM_NewParkManager | cs_gerPark_info | unsigned char | WriteUINT8 |
| 23101 | 23102 | PM_ParkManager | cs_gerPark_info | unsigned char | WriteUINT8 |
| 23105 | 23106 | PM_NewParkManager | cs_gerPark_capture | unsigned char, unsigned char, unsigned long | WriteUINT8,WriteUINT8,WriteUINT64 |
| 23105 | 23106 | PM_ParkManager | cs_gerPark_capture | unsigned char, unsigned char, unsigned long | WriteUINT8,WriteUINT8,WriteUINT64 |
| 23107 | 23108 | PM_NewParkManager | cs_gerPark_refresh | unsigned char | WriteUINT8 |
| 23107 | 23108 | PM_NewParkManager | cs_gerPark_refresh | SerBuffer* | ReadUINT8,ReadUINT8 |
| 23107 | 23108 | PM_ParkManager | cs_gerPark_refresh | unsigned char | WriteUINT8 |
| 23107 | 23108 | PM_ParkManager | cs_gerPark_refresh | SerBuffer* | ReadUINT8,ReadUINT8 |
| 23109 | 23110 | PM_NewParkManager | cs_gerPark_time | unsigned char | WriteUINT8 |
| 23201 | 23202 | PM_GerHandBookManager | cs_gerBook_info | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 23204 | 23205 | PM_GerHandBookManager | cs_gerBook_rank | unsigned char | WriteUINT8 |
| 23207 | 23208 | PM_GerHandBookManager | cs_gerBook_task |  |  |
| 23210 | 23211 | PM_GerHandBookManager | cs_gerBook_commitTask | unsigned short | WriteUINT16 |
| 23213 | 23214 | PM_GerHandBookManager | cs_gerBook_ger | int, int | WriteUINT32,WriteUINT16 |
| 23215 | 23216 | PM_GerHandBookManager | cs_gerBook_rankReward |  |  |
| 23218 | 23219 | PM_GerHandBookManager | cs_gerBook_ability |  |  |
| 23222 | 23223 | PM_GerHandBookManager | cs_gerBook_timeLimitInfo |  |  |
| 23224 | 23225 | PM_GerHandBookManager | cs_gerBook_timeLimitRank | int | WriteUINT8 |
| 23228 | 23229 | PM_GerHandBookManager | cs_gerBook_limitRankReward |  |  |
| 23301 | 23302 | PM_PlaneEquipManager | cs_plane_equip | unsigned int, unsigned int, unsigned long | WriteUINT16,WriteUINT16,WriteUINT64,WriteUINT16 |
| 23303 | 23304 | PM_PlaneEquipManager | cs_plane_down_equip | unsigned int, unsigned int | WriteUINT16,WriteUINT16 |
| 23305 | 23306 | ItemManager | cs_plane_item_equip |  |  |
| 23307 | 23308 | PM_PlaneEquipManager | cs_plane_equip_info |  |  |
| 23309 | 23310 | PM_PlaneEquipManager | cs_plane_equip_compose_batch | unsigned char, unsigned long | WriteUINT8,WriteUINT64 |
| 23311 | 23312 | ItemManager | cs_item_up_star | unsigned long | WriteUINT64 |
| 23315 | 23316 | PM_MiniEquipManeger | cs_item2_mini_info | unsigned long, signed char | WriteUINT64,WriteUINT8 |
| 23317 | 23318 | PM_MiniEquipManeger | cs_item2_mini_up_level | unsigned long, signed char, unsigned long, signed char | WriteUINT64,WriteUINT8,WriteUINT64,WriteUINT8 |
| 23319 | 23320 | PM_MiniEquipManeger | cs_item2_mini_break | unsigned long | WriteUINT64 |
| 23321 | 23322 | PM_MiniEquipManeger | cs_item2_mini_unlock | signed char | WriteUINT8 |
| 23401 | 23402 | PM_RateManager | cs_rate_info |  |  |
| 23404 | 23405 | PM_RateManager | cs_rate_class | unsigned char | WriteUINT8 |
| 23408 | 23409 | PM_RateManager | cs_rate_search | std::vector<unsigned int, std::allocator<unsigned int> >&, std::basic_string<char, std::char_traits<char>, std::allocator<char> >& | WriteUINT16,WriteUINT32,Write |
| 23501 | 23502 | PM_SpecialTrainingManager | cs_special_training_info | unsigned long | WriteUINT64 |
| 23503 | 23504 | PM_SpecialTrainingManager | cs_special_training_refresh | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 23505 | 23506 | PM_SpecialTrainingManager | cs_special_training_fight | unsigned long, unsigned char, unsigned int, unsigned int, unsigned char | WriteUINT64,WriteUINT8,WriteUINT32,WriteUINT32,WriteUINT8 |
| 23507 | 23508 | PM_SpecialTrainingManager | cs_special_training_study | unsigned long, unsigned char, unsigned int, unsigned int, unsigned char | WriteUINT64,WriteUINT8,WriteUINT32,WriteUINT32,WriteUINT8 |
| 23509 | 23510 | PM_SpecialTrainingManager | cs_special_training_retrieve | unsigned long, unsigned char, unsigned int, unsigned int | WriteUINT64,WriteUINT8,WriteUINT32,WriteUINT32 |
| 23601 | 23602 | PM_EndlessTowerManager | cs_rushTower_time |  |  |
| 23603 | 23604 | PM_EndlessTowerManager | cs_rushTower_worldProgress |  |  |
| 23606 | 23607 | PM_EndlessTowerManager | cs_rushTower_rank | unsigned char | WriteUINT8 |
| 23609 | 23610 | PM_EndlessTowerManager | cs_rushTower_rankReward |  |  |
| 23611 | 23612 | PM_EndlessTowerManager | cs_rushTower_info |  |  |
| 23614 | 23615 | PM_EndlessTowerManager | cs_rushTower_towerPlayer | unsigned int | WriteUINT32 |
| 23616 | 23617 | PM_EndlessTowerManager | cs_rushTower_fight |  |  |
| 23618 | 23619 | PM_EndlessTowerManager | cs_rushTower_buyFightCount |  |  |
| 23620 | 23621 | PM_EndlessTowerManager | cs_rushTower_shop |  |  |
| 23622 | 23623 | PM_EndlessTowerManager | cs_rushTower_shopBuy | unsigned int, unsigned int | WriteUINT32,WriteUINT32 |
| 23700 | 23701 | PM_KarosManager | cs_carlos_use_plane_laser | cocos2d::CCArray* | WriteUINT16,WriteUINT32,WriteUINT32,WriteUINT32 |
| 23801 | 23802 | PM_PunchManager | cs_punch_info |  |  |
| 23803 | 23804 | PM_PunchManager | cs_punch_rank | unsigned char | WriteUINT8 |
| 23806 | 23807 | PM_PunchManager | cs_punch_rankReward |  |  |
| 23809 | 23810 | PM_PunchManager | cs_punch_buyCount |  |  |
| 23811 | 23812 | PM_PunchManager | cs_punch_punch | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 23901 | 23902 | PM_DimensionSpaceManager | cs_DimensionSpace_info |  |  |
| 23903 | 23904 | PM_DimensionSpaceManager | cs_DimensionSpace_select | unsigned char | WriteUINT8 |
| 23905 | 23906 | PM_DimensionSpaceManager | cs_DimensionSpace_maininfo |  |  |
| 23907 | 23908 | PM_DimensionSpaceManager | cs_DimensionSpace_fight | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 23909 | 23910 | PM_DimensionSpaceManager | cs_DimensionSpace_attr_cfg |  |  |
| 23912 | 23913 | PM_DimensionSpaceManager | cs_DimensionSpace_add_attr | unsigned char, unsigned char, unsigned int | WriteUINT8,WriteUINT8,WriteUINT32 |
| 23914 | 23915 | PM_DimensionSpaceManager | cs_DimensionSpace_reward |  |  |
| 23917 | 23918 | PM_DimensionSpaceManager | cs_DimensionSpace_refresh_reward |  |  |
| 23919 | 23920 | PM_DimensionSpaceManager | cs_DimensionSpace_roll |  |  |
| 23921 | 23922 | PM_DimensionSpaceManager | cs_DimensionSpace_rank | unsigned char | WriteUINT8 |
| 24000 | 24001 | PM_BlessManager | cs_gerBless_info |  |  |
| 24002 | 24003 | PM_BlessManager | cs_gerBless_up_ger | unsigned char | WriteUINT8 |
| 24004 | 24005 | PM_BlessManager | cs_gerBless_up_totem | unsigned char | WriteUINT8 |
| 24006 | 24007 | PM_BlessManager | cs_gerBless_life_evolution_info | long | WriteUINT64,WriteUINT8 |
| 24008 | 24009 | PM_BlessManager | cs_gerBless_life_evolution | long | WriteUINT64,WriteUINT8 |
| 24101 | 24102 | PM_ZoomMapManager | cs_evilIrrupt_time |  |  |
| 24103 | 24104 | PM_ZoomMapManager | cs_evilIrrupt_info |  |  |
| 24106 | 24107 | PM_ZoomMapManager | cs_evilIrrupt_boss_info | unsigned int | WriteUINT32 |
| 24109 | 24110 | PM_ZoomMapManager | cs_evilIrrupt_refresh_info |  |  |
| 24112 | 24113 | PM_ZoomMapManager | cs_evilIrrupt_fight | unsigned int | WriteUINT32 |
| 24114 | 24115 | PM_ZoomMapManager | cs_evilIrrupt_evilEye |  |  |
| 24116 | 24117 | PM_ZoomMapManager | cs_evilIrrupt_rank | unsigned char | WriteUINT8 |
| 24119 | 24120 | PM_ZoomMapManager | cs_evilIrrupt_rankReward |  |  |
| 24201 | 24202 | PM_LeagueContestManager | cs_leagueContest_info |  |  |
| 24203 | 24204 | PM_LeagueContestManager | cs_leagueContest_hall |  |  |
| 24206 | 24207 | PM_LeagueContestManager | cs_leagueContest_score |  |  |
| 24208 | 24209 | PM_LeagueContestManager | cs_leagueContest_score_fight | unsigned int | WriteUINT32 |
| 24210 | 24211 | PM_LeagueContestManager | cs_leagueContest_score_refresh |  |  |
| 24212 | 24213 | PM_LeagueContestManager | cs_leagueContest_score_clear |  |  |
| 24214 | 24215 | PM_LeagueContestManager | cs_leagueContest_score_rank |  |  |
| 24216 | 24217 | PM_LeagueContestManager | cs_leagueContest_score_reward |  |  |
| 24218 | 24219 | PM_LeagueContestManager | cs_leagueContest_final |  |  |
| 24221 | 24222 | PM_LeagueContestManager | cs_leagueContest_fight_record | unsigned char | WriteUINT8 |
| 24223 | 24224 | PM_LeagueContestManager | cs_leagueContest_season_rank |  |  |
| 24227 | 24228 | PM_LeagueContestManager | cs_leagueContest_exchange_info |  |  |
| 24229 | 24230 | PM_LeagueContestManager | cs_leagueContest_exchange | unsigned short, unsigned short | WriteUINT16,WriteUINT16 |
| 24300 | 24301 | PM_MapHallsManager | cs_halls_badge |  |  |
| 24302 | 24303 | PM_MapHallsManager | cs_halls_main_info | unsigned char | WriteUINT8 |
| 24304 | 24305 | PM_MapHallsManager | cs_halls_fight_data_view | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 24306 | 24307 | PM_MapHallsManager | cs_halls_challenge | unsigned char, unsigned char | WriteUINT8,WriteUINT8 |
| 24308 | 24309 | PM_MapHallsManager | cs_halls_apprentice | unsigned char | WriteUINT8 |
| 24310 | 24311 | PM_MapHallsManager | cs_halls_job |  |  |
| 24312 | 24313 | PM_MapHallsManager | cs_halls_fight_data_view_dtl |  | WriteUINT8,WriteUINT8 |
| 24313 | 24314 | PM_MapHallsManager | cs_halls_rank_list | unsigned char | WriteUINT8 |
| 24315 | 24316 | PM_MapHallsManager | cs_halls_reward_preview | unsigned char | WriteUINT8 |
| 24401 | 24402 | PM_UniqueGerManager | cs_uniqueGer_evolve |  | WriteUINT64,WriteUINT64 |
| 24501 | 24502 | PM_MapShopManager | cs_spriteShop_shop | unsigned char | WriteUINT8 |
| 24505 | 24506 | PM_MapShopManager | cs_spriteShop_shopBuy | unsigned char, unsigned int, unsigned int | WriteUINT8,WriteUINT32,WriteUINT32 |
| 24507 | 24508 | PM_MapShopManager | cs_spriteShop_discount | unsigned char | WriteUINT8 |
| 24509 | 24510 | PM_MapShopManager | cs_spriteShop_specialShop |  |  |
| 24512 | 24513 | PM_MapShopManager | cs_spriteShop_specialShopCount |  |  |
| 24514 | 24515 | PM_MapShopManager | cs_spriteShop_specialShopMaster |  |  |
| 24601 | 24602 | Proto_vipCustom | cs_vipCustom_info |  |  |
| 24605 | 24606 | Proto_vipCustom | cs_vipCustom_all_item | signed char | WriteUINT8 |
| 24608 | 24609 | Proto_vipCustom | cs_vipCustom_update | signed char, cocos2d::CCArray* | WriteUINT8,WriteUINT16,WriteUINT8,WriteUINT32 |
| 24610 | 24611 | Proto_vipCustom | cs_vipCustom_commit | signed char | WriteUINT8 |
| 24701 | 24702 | Proto_pkqBook | cs_pkqBook_shortInfo |  |  |
| 24703 | 24704 | Proto_pkqBook | cs_pkqBook_info |  |  |
| 24707 | 24708 | Proto_pkqBook | cs_pkqBook_taskInfo |  |  |
| 24710 | 24711 | Proto_pkqBook | cs_pkqBook_recharge |  |  |
| 24713 | 24714 | Proto_pkqBook | cs_pkqBook_commit | short, signed char | WriteUINT16,WriteUINT8 |
| 24716 | 24717 | Proto_pkqBook | cs_pkqBook_preBuy | signed char | WriteUINT8 |
| 24718 | 24719 | PM_CommonDataManager | cs_pkqBook_bit_flag | long | WriteUINT64 |
| 24720 | 24721 | PM_CommonDataManager | cs_pkqBook_set_bit_flag | long, signed char | WriteUINT64,WriteUINT8 |
| 24801 | 24802 | Proto_soulEquip | cs_soulEquip_fuse | long, long | WriteUINT64,WriteUINT64 |
| 24803 | 24804 | Proto_soulEquip | cs_soulEquip_fuse_commit | long | WriteUINT64 |
| 24805 | 24806 | Proto_soulEquip | cs_soulEquip_item | long | WriteUINT64 |
| 24807 | 24808 | Proto_soulEquip | cs_soulEquip_reforge | long, short, signed char | WriteUINT64,WriteUINT16,WriteUINT8 |
| 24809 | 24810 | Proto_soulEquip | cs_soulEquip_refine | long | WriteUINT64 |
| 24811 | 24812 | Proto_soulEquip | cs_soulEquip_extract | long, signed char | WriteUINT64,WriteUINT8 |
| 24813 | 24814 | TK_GerManager | cs_soulEquip_extra_z_attr | unsigned long, unsigned char | WriteUINT64,WriteUINT8 |
| 24815 | 24816 | Proto_soulEquip | cs_soulEquip_refine_commit | long | WriteUINT64 |
| 24901 | 24902 | Proto_mysteryReward | cs_mysteryReward_key_info |  |  |
| 24903 | 24904 | Proto_mysteryReward | cs_mysteryReward_use_key | short, signed char, int | WriteUINT16,WriteUINT8,WriteUINT32 |
| 25001 | 25002 | Proto_maze | cs_maze_info | unsigned int | WriteUINT32 |
| 25003 | 25004 | Proto_maze | cs_maze_floor | unsigned int | WriteUINT32 |
| 25005 | 25006 | Proto_maze | cs_maze_giveup | unsigned int | WriteUINT32 |
| 25009 | 25010 | Proto_maze | cs_maze_move | int, int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 25011 | 25012 | Proto_maze | cs_maze_activate | int, int, unsigned int, std::vector<int, std::allocator<int> > const& | WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT16,WriteUINT32 |
| 25017 | 25018 | Proto_maze | cs_maze_battle | int, int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32 |
| 25019 | 25020 | Proto_maze | cs_maze_buy | int, int, int, unsigned int | WriteUINT32,WriteUINT32,WriteUINT32,WriteUINT32 |
| 25021 | 25022 | Proto_maze | cs_maze_bag | unsigned int | WriteUINT32 |
| 25025 | 25026 | Proto_maze | cs_maze_rank | unsigned int | WriteUINT32 |
| 25028 | 25029 | Proto_maze | cs_maze_rank_reward | unsigned int | WriteUINT32 |
| 25100 | 25101 | Proto_ancientMyth | cs_ancientMyth_info |  |  |
| 25103 | 25104 | Proto_ancientMyth | cs_ancientMyth_slot_unlock | long | WriteUINT64 |
| 25105 | 25106 | Proto_ancientMyth | cs_ancientMyth_active_vip | signed char | WriteUINT8 |
| 25108 | 25109 | Proto_ancientMyth | cs_ancientMyth_refresh |  |  |
| 25110 | 25111 | Proto_ancientMyth | cs_ancientMyth_choose | short | WriteUINT16 |
| 25112 | 25113 | Proto_ancientMyth | cs_ancientMyth_normal_totem_up_level | long, std::vector<long, std::allocator<long> > const& | WriteUINT64,WriteUINT16,WriteUINT64 |
| 25114 | 25115 | Proto_ancientMyth | cs_ancientMyth_alpha_totem_up_level | long, std::vector<long, std::allocator<long> > const& | WriteUINT64,WriteUINT16,WriteUINT64 |
| 25201 | 25202 | Proto_campDefense | cs_campDefense_info |  |  |
| 25208 | 25209 | Proto_campDefense | cs_campDefense_up_fighter | long | WriteUINT64 |
| 25210 | 25211 | Proto_campDefense | cs_campDefense_down_fighter | long | WriteUINT64 |
| 25212 | 25213 | Proto_campDefense | cs_campDefense_set_pos | long, signed char | WriteUINT64,WriteUINT8 |
| 25216 | 25217 | Proto_campDefense | cs_campDefense_buff |  |  |
| 25218 | 25219 | Proto_campDefense | cs_campDefense_fight | short | WriteUINT16 |
| 25221 | 25222 | Proto_campDefense | cs_campDefense_report |  |  |
| 25223 | 25224 | Proto_campDefense | cs_campDefense_bossTrigger |  |  |
| 25226 | 25227 | Proto_campDefense | cs_campDefense_buyPL | short | WriteUINT16 |
| 25300 | 25301 | PM_CrossFogManager | cs_planeExplore_is_open |  |  |
| 25302 | 25303 | PM_CrossFogManager | cs_planeExplore_info |  |  |
| 25304 | 25305 | PM_CrossFogManager | cs_planeExplore_buy_ticket |  |  |
| 25306 | 25307 | PM_CrossFogManager | cs_planeExplore_achieve_list |  |  |
| 25309 | 25310 | PM_CrossFogManager | cs_planeExplore_achieve_reward | unsigned char | WriteUINT8 |
| 25312 | 25313 | PM_CrossFogManager | cs_planeExplore_rank_list |  |  |
| 25315 | 25316 | PM_CrossFogManager | cs_planeExplore_start | unsigned char | WriteUINT8 |
| 25318 | 25319 | PM_CrossFogManager | cs_planeExplore_upload | unsigned char, unsigned short | WriteUINT8,WriteUINT16 |
| 25320 | 25321 | PM_CrossFogManager | cs_planeExplore_finish | unsigned int | WriteUINT32 |
| 25322 | 25323 | PM_CrossFogManager | cs_planeExplore_next | unsigned int | WriteUINT32 |
| 25324 | 25325 | PM_CrossFogManager | cs_planeExplore_preview_reward |  |  |
| 25326 | 25327 | PM_CrossFogManager | cs_planeExplore_mini_game_show |  |  |
| 25330 | 25331 | PM_CrossFogManager | cs_planeExplore_rank_preview |  |  |
| 25333 | 25334 | PM_CrossFogManager | cs_planeExplore_use_item | unsigned short | WriteUINT16 |
