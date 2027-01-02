# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""经验常量、每日上限、签到与录入加分"""
from PyQt6.QtCore import (QTimer)
from datetime import datetime
import time


#经验系统配置
# 每日各来源上限
DAILY_LIMIT_TOTAL = 120          # 每日全局上限
DAILY_LIMIT_ONLINE = 20          # 在线计时每日上限
DAILY_LIMIT_RECORD = 60          # 录入记录每日上限

# 在线计时：每2分钟 +1 经验
ONLINE_INTERVAL_SECONDS = 120    # 2分钟
ONLINE_EXP_PER_INTERVAL = 1

# 签到经验阶梯
SIGN_IN_REWARDS = {
    1: 2, 2: 6, 3: 10, 4: 10, 5: 15, 6: 15,
}
# 第7天及以后固定 +20
SIGN_IN_DAILY_BONUS = 20

# 录入记录：每条 +2
RECORD_EXP_PER_ENTRY = 2

# 设备运行：每天 +50
DEVICE_RUNTIME_DAILY_EXP = 50
def get_today_date():
    """获取今天的日期字符串"""
    return datetime.now().strftime("%Y-%m-%d")
def reset_daily_experience_if_needed():
    from app.config import load_config, save_config
    cfg = load_config()
    today = get_today_date()
    last_date = cfg.get("last_experience_date", "")
    if last_date != today:
        cfg["today_experience"] = 0
        cfg["online_seconds_today"] = 0
        cfg["today_record_exp"] = 0        
        cfg["today_online_exp"] = 0        
        cfg["last_online_update"] = time.time()  # 重置为当前时间，避免跨天时用旧时间戳
        cfg["last_experience_date"] = today
        save_config(cfg)
        return True
    return False
def get_remaining_today_exp():
    """获取今日剩余可获取经验（全局上限）"""
    from app.config import load_config
    cfg = load_config()
    reset_daily_experience_if_needed()
    today_exp = cfg.get("today_experience", 0)
    remaining = DAILY_LIMIT_TOTAL - today_exp
    return max(0, remaining)
def can_add_experience(amount):
    """检查今日是否还能添加经验"""
    return amount <= get_remaining_today_exp()
def add_experience(amount, source="未知", check_limit=True, update_daily=True):
    """加经验，check_limit=False 不查每日上限，update_daily=False 不算进今日的"""
    from ui.notifications import show_level_up_notification
    from app.config import load_config, save_config
    from core.achievements import check_and_unlock_achievements
    from core.level import calculate_level_by_exp
    from app.constants import POST_BOOT_READY
    if amount <= 0:
        return False, 0, False
    
    cfg = load_config()
    reset_daily_experience_if_needed()
    
    # 检查每日上限（若需要）
    if check_limit:
        remaining = get_remaining_today_exp()
        if remaining <= 0:
            return False, 0, False
        actual_amount = min(amount, remaining)
    else:
        actual_amount = amount
    
    # 更新今日经验（只有当 update_daily=True 时）
    if update_daily:
        cfg["today_experience"] = cfg.get("today_experience", 0) + actual_amount
    
    # 更新总经验（始终更新）
    old_total = cfg.get("total_experience", 0)
    new_total = old_total + actual_amount
    cfg["total_experience"] = new_total
    
    # 计算等级变化
    old_level = calculate_level_by_exp(old_total)
    new_level = calculate_level_by_exp(new_total)
    is_level_up = new_level > old_level
    
    save_config(cfg)
    
    
    if is_level_up and POST_BOOT_READY.get("value", False):
        QTimer.singleShot(100, lambda: show_level_up_notification(new_level))
        QTimer.singleShot(200, check_and_unlock_achievements)

    
    
    return True, actual_amount, is_level_up
