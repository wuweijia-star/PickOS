# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""成就清单、解锁判定与批量检查"""
import time


#成就列表
ACHIEVEMENT_LIST = [
   
    {"aid":"lv_2","name":"锋芒初露","desc":"等级提升至 Lv.2","exp":20},
    {"aid":"lv_3","name":"拾光启程","desc":"等级提升至 Lv.3","exp":30},
    {"aid":"lv_4","name":"星芒见习","desc":"等级提升至 Lv.4","exp":40},
    {"aid":"lv_5","name":"逐光而行","desc":"等级提升至 Lv.5","exp":60},
    {"aid":"lv_6","name":"耀光实干","desc":"等级提升至 Lv.6","exp":80},
    {"aid":"lv_7","name":"聚光执行","desc":"等级提升至 Lv.7","exp":100},
    {"aid":"lv_8","name":"凝光统筹","desc":"等级提升至 Lv.8","exp":130},
    {"aid":"lv_9","name":"流光协领","desc":"等级提升至 Lv.9","exp":160},
    {"aid":"lv_10","name":"明光骨干","desc":"等级提升至 Lv.10","exp":200},
    {"aid":"lv_11","name":"星途进阶","desc":"等级提升至 Lv.11","exp":250},
    {"aid":"lv_12","name":"灿星专务","desc":"等级提升至 Lv.12","exp":300},
    {"aid":"lv_13","name":"熠星荣誉","desc":"等级提升至 Lv.13","exp":360},
    {"aid":"lv_14","name":"繁星资深","desc":"等级提升至 Lv.14","exp":420},
    {"aid":"lv_15","name":"慧星筹策","desc":"等级提升至 Lv.15","exp":500},
    {"aid":"lv_16","name":"星河开拓","desc":"等级提升至 Lv.16","exp":600},
    {"aid":"lv_17","name":"星宇共建","desc":"等级提升至 Lv.17","exp":660},
    {"aid":"lv_18","name":"瀚星构筑","desc":"等级提升至 Lv.18","exp":720},
    {"aid":"lv_19","name":"极星领航","desc":"等级提升至 Lv.19","exp":800},
    {"aid":"lv_20","name":"万象星穹","desc":"抵达满级 Lv.20","exp":1000},

    #使用历程
    {"aid":"first_launch","name":"初次启幕","desc":"第一次启动PickOS系统","exp":30},
    {"aid":"walk_10day","name":"十日相伴","desc":"累计使用系统满10天","exp":80},
    {"aid":"walk_30day","name":"月度同行","desc":"累计使用系统满30天","exp":180},
    {"aid":"walk_100day","name":"百秩征途","desc":"累计使用系统满100天","exp":400},

    # 导入成绩
    {"aid":"import_1","name":"初导名册","desc":"第一次导入成绩/学生名单","exp":40},
    {"aid":"import_3","name":"三番汇册","desc":"累计导入成绩/学生名单3次","exp":100},
    {"aid":"import_5","name":"五度整编","desc":"累计导入成绩/学生名单5次","exp":200},
    {"aid":"import_10","name":"十载汇录","desc":"累计导入成绩/学生名单10次","exp":350},

    #录入记录
    {"aid":"record_first","name":"落笔初记","desc":"录入第一条班级加减分记录","exp":40},
    {"aid":"record_100","name":"百册留痕","desc":"累计录入100条积分记录","exp":150},
    {"aid":"record_500","name":"台账盈积","desc":"累计录入500条积分记录","exp":350},
    {"aid":"record_2000","name":"宏卷成书","desc":"累计录入2000条积分记录","exp":800},
    {"aid":"record_5000","name":"千章叠卷","desc":"累计录入5000条积分记录","exp":1100},
    {"aid":"record_10000","name":"万序归档","desc":"累计录入10000条积分记录","exp":1600},
    {"aid":"record_50000","name":"瀚卷浩册","desc":"累计录入50000条积分记录","exp":2400},
    {"aid":"record_100000","name":"鸿篇巨录","desc":"累计录入100000条积分记录","exp":3200},

    #签到
    {"aid":"sign_7","name":"七日不渝","desc":"达成连续签到7天","exp":120},
    {"aid":"sign_30","name":"月余坚守","desc":"达成连续签到30天","exp":300},
    {"aid":"sign_50","name":"半岁恒心","desc":"达成连续签到50天","exp":450},

    #导出备份探索
    {"aid":"export_first","name":"数表初成","desc":"第一次导出Excel汇总表格","exp":60},
    {"aid":"backup_first","name":"存鉴留档","desc":"完成第一次数据备份","exp":60}
]

#成就系统核心
def get_achievement_by_id(aid):
    for ach in ACHIEVEMENT_LIST:
        if ach["aid"] == aid:
            return ach
    return None
def is_achievement_unlocked(aid):
    from app.config import load_config
    cfg = load_config()
    return cfg.get("achievements", {}).get(aid, False)
def unlock_achievement(aid, show_notification=True):
    """将经验狠狠拿下"""
    from ui.notifications import show_achievement_notification
    from app.config import load_config, save_config
    from core.experience import add_experience
    from app.constants import POST_BOOT_READY
    if is_achievement_unlocked(aid):
        return False
    ach = get_achievement_by_id(aid)
    if not ach:
        return False
    exp = ach.get("exp", 0)
    if exp > 0:
        # 不检查每日上限，不计入今日经验
        add_experience(exp, source=f"成就-{ach['name']}", check_limit=False, update_daily=False)
    # 标记已解锁
    cfg = load_config()
    cfg["achievements"][aid] = True
    save_config(cfg)
    if show_notification and POST_BOOT_READY.get("value", False):
        show_achievement_notification(ach, exp)
    return True
def check_and_unlock_achievements():
    """遍历所有成就，检测并解锁满足条件的成就"""
    from app.config import load_config
    from core.level import calculate_level
    cfg = load_config()
    unlocked = cfg.get("achievements", {})
    # 获取当前数据
    total_records = cfg.get("total_records_count", 0)
    sign_in_streak = cfg.get("sign_in_streak", 0)
    level = calculate_level()
    install_time = cfg.get("install_time", time.time())
    days_since_install = int((time.time() - install_time) // 86400)
    import_count = cfg.get("import_count", 0)
    export_count = cfg.get("export_count", 0)
    backup_count = cfg.get("backup_count", 0)

    for ach in ACHIEVEMENT_LIST:
        aid = ach["aid"]
        if unlocked.get(aid, False):
            continue
        # 条件判断
        if aid.startswith("lv_"):
            lv = int(aid.split("_")[1])
            if level >= lv:
                unlock_achievement(aid)
        elif aid == "first_launch":
            unlock_achievement(aid)
        elif aid.startswith("walk_"):
            days = int(aid.split("_")[1].replace("day", ""))
            if days_since_install >= days:
                unlock_achievement(aid)
        elif aid.startswith("import_"):
            count = int(aid.split("_")[1])
            if import_count >= count:
                unlock_achievement(aid)
        elif aid.startswith("record_"):
            if aid == "record_first":
                if total_records >= 1:
                    unlock_achievement(aid)
            else:
                count = int(aid.split("_")[1])
                if total_records >= count:
                    unlock_achievement(aid)
        elif aid.startswith("sign_"):
            count = int(aid.split("_")[1])
            if sign_in_streak >= count:
                unlock_achievement(aid)
        elif aid == "export_first":
            if export_count >= 1:
                unlock_achievement(aid)
        elif aid == "backup_first":
            if backup_count >= 1:
                unlock_achievement(aid)
