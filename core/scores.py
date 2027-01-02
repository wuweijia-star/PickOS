# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""成绩文件初始化、记录保存与总分计算"""
from PyQt6.QtWidgets import (
    QApplication,
)
import os
import pandas as pd

def init_score_file():
    from app.constants import DATA_CSV
    if not os.path.exists(DATA_CSV):
        cols = ["学号", "姓名", "日期", "变动类型", "类别", "分数", "赋分总分", "备注"]
        pd.DataFrame(columns=cols).to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
def save_score_record(stu_id, name, date_str, op, category, score, note, assign_score=None):
    from app.config import load_config, save_config
    from core.achievements import check_and_unlock_achievements
    from app.constants import DATA_CSV
    from core.experience import DAILY_LIMIT_RECORD, RECORD_EXP_PER_ENTRY, add_experience, get_today_date
    new_line = {
        "学号": stu_id,
        "姓名": name,
        "日期": date_str,
        "变动类型": op,
        "类别": category,
        "分数": score,
        "赋分总分": assign_score if assign_score is not None else "",
        "备注": note
    }
    try:
        df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        df = pd.concat([df, pd.DataFrame([new_line])], ignore_index=True)
        df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
        

        # 累计计数
        cfg = load_config()
        cfg["total_records_count"] = cfg.get("total_records_count", 0) + 1
        save_config(cfg)

        # 录入记录经验 +2
     
        today = get_today_date()
        today_record_exp = cfg.get("today_record_exp", 0)
        if today_record_exp < DAILY_LIMIT_RECORD:
            # 计算本次可获得经验
            exp_gain = min(RECORD_EXP_PER_ENTRY, DAILY_LIMIT_RECORD - today_record_exp)
            if exp_gain > 0:
                # 尝试添加经验
                success, actual, is_level_up = add_experience(exp_gain, "录入记录")
                if success:
                    # 更新今日记录经验计数
                    cfg = load_config()
                    cfg["today_record_exp"] = cfg.get("today_record_exp", 0) + actual
                    save_config(cfg)
                    # 刷新主窗口等级
                    main_win = getattr(QApplication.instance(), 'main_window', None)
                    if main_win and hasattr(main_win, 'update_title_with_level'):
                        main_win.update_title_with_level()
        # 刷新主窗口标题
        main_win = getattr(QApplication.instance(), 'main_window', None)
        if main_win and hasattr(main_win, 'update_title_with_level'):
            main_win.update_title_with_level()
            check_and_unlock_achievements()
        return True, " 记录保存成功"
    except Exception as e:
        return False, f" 保存失败：{e}"
def calc_total_score(stu_df, month=None):
    from app.constants import DATA_CSV
    try:
        df_log = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
    except FileNotFoundError:
        return None, "暂无积分记录"
    if df_log.empty:
        return None, "暂无积分记录"
    if month:
        df_log["日期"] = pd.to_datetime(df_log["日期"])
        df_log = df_log[df_log["日期"].dt.strftime("%Y-%m") == month]
        if df_log.empty:
            return None, f"{month} 无任何积分记录"

    if '类别' not in df_log.columns:
        df_log['类别'] = '日常'

    # 透视表（排除“赋分”类别）
    pivot = df_log[df_log['类别'] != '赋分'].pivot_table(
        index=["学号", "姓名"], columns="类别", values="分数", aggfunc='sum', fill_value=0
    ).reset_index()
    category_mapping = ['日常', '听写', '背诵', '班干加分', '考试加分']
    for cat in category_mapping:
        if cat not in pivot.columns:
            pivot[cat] = 0

    # 计算赋分总分
    assign_df = df_log.groupby(["学号", "姓名"])["赋分总分"].apply(
        lambda x: pd.to_numeric(x, errors='coerce').sum()
    ).reset_index()
    assign_df.columns = ["学号", "姓名", "赋分总分"]
    assign_df["学号"] = assign_df["学号"].astype(str)
    assign_df["赋分总分"] = assign_df["赋分总分"].fillna(0)

    # 合并所有学生
    pivot["学号"] = pivot["学号"].astype(str)
    all_stu = pd.merge(stu_df[["学号", "姓名"]], pivot, how="left", on=["学号", "姓名"])
    for cat in category_mapping:
        if cat not in all_stu.columns:
            all_stu[cat] = 0
        else:
            all_stu[cat] = all_stu[cat].fillna(0)

    all_stu = pd.merge(all_stu, assign_df, how="left", on=["学号", "姓名"])
    if '赋分总分_y' in all_stu.columns:
        all_stu['赋分总分'] = all_stu['赋分总分_y'].fillna(0)
        all_stu.drop(columns=['赋分总分_y'], inplace=True)
    elif '赋分总分' not in all_stu.columns:
        all_stu['赋分总分'] = 0
    else:
        all_stu['赋分总分'] = all_stu['赋分总分'].fillna(0)

    # 计算总积分，并将所有数值列转为 float（避免精度问题）
    all_stu['累计总积分'] = all_stu[category_mapping].sum(axis=1) + all_stu['赋分总分']
    # 强制转换为数值类型
    all_stu['累计总积分'] = pd.to_numeric(all_stu['累计总积分'], errors='coerce').fillna(0)

    # 先按总积分降序、学号升序排序，再计算排名
    all_stu = all_stu.sort_values(["累计总积分", "学号"], ascending=[False, True])
    # 重置索引，使排名与行号对应
    all_stu = all_stu.reset_index(drop=True)

    # 计算排名（密集排名，即相同积分排名相同，下一名次跳过）
    all_stu["排名"] = all_stu["累计总积分"].rank(method="min", ascending=False).astype(int)

    # 将整数列转换为 int（优化显示）
    for col in category_mapping + ['赋分总分', '累计总积分']:
        if col in all_stu.columns and all_stu[col].apply(lambda x: x.is_integer()).all():
            all_stu[col] = all_stu[col].astype(int)

    return all_stu, None
