# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""成绩批量导入与赋分"""
from PyQt6.QtWidgets import (
    QApplication,
)
from datetime import datetime
import pandas as pd

def import_assign_scores(stu_df, excel_path, discount=100):
    from app.config import load_config, save_config
    from core.achievements import check_and_unlock_achievements
    from app.constants import DATA_CSV
    from core.experience import DAILY_LIMIT_RECORD, RECORD_EXP_PER_ENTRY, add_experience, get_today_date
    try:
        df_import = pd.read_excel(excel_path, engine="openpyxl")
        if "学号" not in df_import.columns:
            return 0, ["Excel中没有'学号'列"]
        score_col = None
        for col in df_import.columns:
            if str(col).strip() == "赋分总分":
                score_col = col
                break
        if score_col is None:
            return 0, ["Excel中没有找到'赋分总分'列"]
        df_import["学号"] = df_import["学号"].astype(str)
        df_import["分数"] = pd.to_numeric(df_import[score_col], errors='coerce').fillna(0)
        df_import["分数"] = df_import["分数"] * (discount / 100.0)
        df_import["分数"] = df_import["分数"].round(2)

        try:
            df_log = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        except:
            df_log = pd.DataFrame(columns=["学号", "姓名", "日期", "变动类型", "类别", "分数", "赋分总分", "备注"])
        if not df_log.empty:
            df_log["学号"] = df_log["学号"].astype(str)
            df_log["类别"] = df_log["类别"].astype(str).str.strip()

        import_ids = set(df_import["学号"].values)

        if not df_log.empty:
            df_log["类别_清理"] = df_log["类别"].str.strip()
            mask = ~((df_log["学号"].isin(import_ids)) & (df_log["类别_清理"] == "赋分"))
            df_log = df_log[mask].copy()
            df_log.drop(columns=["类别_清理"], inplace=True)

        new_records = []
        success_list = []
        fail_list = []
        for _, row in df_import.iterrows():
            stu_id = row["学号"]
            if stu_id not in stu_df["学号"].values:
                fail_list.append(stu_id)
                continue
            name = stu_df[stu_df["学号"]==stu_id]["姓名"].values[0]
            new_records.append({
                "学号": stu_id,
                "姓名": name,
                "日期": datetime.now().strftime("%Y-%m-%d"),
                "变动类型": "+",
                "类别": "赋分",
                "分数": 0,
                "赋分总分": row["分数"],
                "备注": f"批量导入赋分，折扣{discount}%"
            })
            success_list.append(stu_id)

        if new_records:
            df_new = pd.DataFrame(new_records)
            df_log = pd.concat([df_log, df_new], ignore_index=True)
            df_log.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
            cfg = load_config()
            cfg["import_count"] = cfg.get("import_count", 0) + 1
            save_config(cfg)
            check_and_unlock_achievements()

            # 累计计数增加
            cfg = load_config()
            cfg["total_records_count"] = cfg.get("total_records_count", 0) + len(new_records)
            save_config(cfg)

            # 批量导入经验
            today = get_today_date()
            cfg = load_config()
            today_record_exp = cfg.get("today_record_exp", 0)
            # 计算可添加的条数
            max_records = (DAILY_LIMIT_RECORD - today_record_exp) // RECORD_EXP_PER_ENTRY
            if max_records > 0:
                exp_count = min(len(new_records), max_records)
                exp_gain = exp_count * RECORD_EXP_PER_ENTRY
                if exp_gain > 0:
                    success, actual, is_level_up = add_experience(exp_gain, "批量导入")
                    if success:
                        cfg = load_config()
                        cfg["today_record_exp"] = cfg.get("today_record_exp", 0) + actual
                        save_config(cfg)
                        main_win = getattr(QApplication.instance(), 'main_window', None)
                        if main_win and hasattr(main_win, 'update_title_with_level'):
                            main_win.update_title_with_level()
            # 刷新主窗口标题
            main_win = getattr(QApplication.instance(), 'main_window', None)
            if main_win and hasattr(main_win, 'update_title_with_level'):
                main_win.update_title_with_level()

        return len(success_list), fail_list
    except Exception as e:
        return 0, [str(e)]
