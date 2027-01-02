# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""等级称号、等级经验表与按经验算等级"""


#等级系统配置

LEVEL_TITLES = {
    1: "微光初现", 2: "渐露锋芒", 3: "拾光前行",
    4: "星芒见习", 5: "逐光实践", 6: "耀光实干",
    7: "聚光执行", 8: "凝光统筹", 9: "流光协领", 10: "明光骨干",
    11: "星途进阶", 12: "灿星专务", 13: "熠星荣誉", 14: "繁星资深", 15: "慧星筹策",
    16: "星河开拓", 17: "星宇共建", 18: "瀚星构筑", 19: "极星领航",
    20: "万象星穹"
}

# 等级区间名称
LEVEL_RANGES = {
    1: "启行", 2: "启行", 3: "启行",
    4: "历练", 5: "历练", 6: "历练",
    7: "笃行", 8: "笃行", 9: "笃行", 10: "笃行",
    11: "深耕", 12: "深耕", 13: "深耕", 14: "深耕", 15: "深耕",
    16: "拓越", 17: "拓越", 18: "拓越", 19: "拓越",
    20: "顶峰"
}
def calculate_level(total_count=None):
    """根据累计经验计算等级（兼容旧调用）"""
    from app.config import load_config
    if total_count is None:
        cfg = load_config()
        total_exp = cfg.get("total_experience", 0)
    else:
        # 传入旧参数，视为经验值
        total_exp = total_count
    return calculate_level_by_exp(total_exp)

# 升级所需经验值
LEVEL_EXP_REQUIREMENTS = {
    1: 0,      
    2: 50,
    3: 150,
    4: 300,
    5: 500,
    6: 800,
    7: 1200,
    8: 1600,
    9: 2000,
    10: 2500,
    11: 3000,
    12: 4000,
    13: 6000,
    14: 8000,
    15: 10000,
    16: 13000,
    17: 16000,
    18: 20000,
    19: 25000,
    20: 30000,
}
MAX_LEVEL = 20
def calculate_level_by_exp(total_exp):
    """按总经验算等级，1 到 20，慢慢练吧~反正我给自己叠满喽~"""
    level = 1
    for lv, exp_req in LEVEL_EXP_REQUIREMENTS.items():
        if total_exp >= exp_req:
            level = lv
        else:
            break
    return min(level, MAX_LEVEL)
def get_level_progress(total_exp=None):
    """获取当前等级进度"""
    from app.config import load_config
    if total_exp is None:
        cfg = load_config()
        total_exp = cfg.get("total_experience", 0)
    
    current_level = calculate_level_by_exp(total_exp)
    if current_level >= MAX_LEVEL:
        return total_exp, 0, 100  # 满级无进度
    
    next_level = current_level + 1
    current_req = LEVEL_EXP_REQUIREMENTS.get(current_level, 0)
    next_req = LEVEL_EXP_REQUIREMENTS.get(next_level, 0)
    progress = (total_exp - current_req) / (next_req - current_req) * 100
    return total_exp, next_req - total_exp, min(100, progress)
