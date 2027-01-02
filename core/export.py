# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""模板导出、无模板兜底导出与成绩总览导出"""
from openpyxl.styles import Alignment, Border, Side
from datetime import datetime
from openpyxl import load_workbook
import os
import pandas as pd


def export_excel_fallback(stu_df, month=None, output_name=None):
    from core.scores import calc_total_score
    from app.constants import EXPORT_DIR
    ranking_df, err = calc_total_score(stu_df, month)
    if ranking_df is None or ranking_df.empty:
        return False, err if err else "无排行数据"

    df_export = ranking_df.copy()
    df_export["总计"] = df_export["日常"] + df_export["听写"] + df_export["背诵"]
    df_export["总分"] = df_export["累计总积分"]
    df_export.insert(0, "班级", 695)

    cols_order = ["班级", "学号", "姓名", "听写", "背诵", "日常", "总计", "班干加分", "赋分总分", "考试加分", "总分"]
    df_export = df_export[cols_order]
    df_export = df_export.sort_values("总分", ascending=False)

    if output_name:
        output_file = output_name
    elif month:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(EXPORT_DIR, f"班级积分月度汇总_{month}_{ts}.xlsx")
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(EXPORT_DIR, f"班级积分月度汇总_{ts}.xlsx")

    try:
        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            df_export.to_excel(writer, sheet_name="积分汇总", index=False)

            wb = writer.book
            ws = writer.sheets["积分汇总"]

            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            center_alignment = Alignment(horizontal='center', vertical='center')

            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column):
                for cell in row:
                    if cell.value is not None:
                        cell.border = thin_border
                        cell.alignment = center_alignment

            for col in ws.columns:
                max_length = 0
                column_letter = col[0].column_letter
                for cell in col:
                    try:
                        val = str(cell.value)
                        length = len(val) + 2
                        if length > max_length:
                            max_length = length
                    except:
                        pass
                ws.column_dimensions[column_letter].width = max_length

        return True, f" 已导出（汇总表，列宽自适应，带边框居中）：{output_file}"
    except Exception as e:
        return False, f" 导出失败：{e}"
def export_score_overview(output_name=None):
    """导出成绩总览对比表"""
    from app.constants import CURRENT_SCORES_FILE, EXPORT_DIR, PREVIOUS_SCORES_FILE
    if not os.path.exists(CURRENT_SCORES_FILE) or not os.path.exists(PREVIOUS_SCORES_FILE):
        return False, "缺少本次或上次考试数据，无法导出总览"

    try:
        current = pd.read_csv(CURRENT_SCORES_FILE, encoding="utf-8-sig")
        previous = pd.read_csv(PREVIOUS_SCORES_FILE, encoding="utf-8-sig")
    except Exception as e:
        return False, f"读取成绩数据失败：{e}"

    if current.empty or previous.empty:
        return False, "缺少本次或上次考试数据，无法导出总览"

    current["学号"] = current["学号"].astype(str)
    previous["学号"] = previous["学号"].astype(str)

    # 合并数据
    merged = pd.merge(current, previous, on="学号", how="outer", suffixes=("_本次", "_上次"))
    merged["姓名"] = merged["姓名_本次"].fillna(merged["姓名_上次"])

    # 确保列存在
    for col in ["赋分总分_本次", "赋分校名_本次", "赋分班名_本次"]:
        if col not in merged.columns:
            merged[col] = ""
    for col in ["赋分总分_上次", "赋分校名_上次", "赋分班名_上次"]:
        if col not in merged.columns:
            merged[col] = ""

    # 计算差值
    merged["_diff_total"] = (
        pd.to_numeric(merged["赋分总分_本次"], errors='coerce') -
        pd.to_numeric(merged["赋分总分_上次"], errors='coerce')
    )
    merged["_diff_school"] = -(
        pd.to_numeric(merged["赋分校名_本次"], errors='coerce') -
        pd.to_numeric(merged["赋分校名_上次"], errors='coerce')
    )
    merged["_diff_class"] = -(
        pd.to_numeric(merged["赋分班名_本次"], errors='coerce') -
        pd.to_numeric(merged["赋分班名_上次"], errors='coerce')
    )

    def format_diff(val):
        if pd.isna(val):
            return ""
        if val > 0:
            return f"+{val:.1f}" if isinstance(val, float) and val % 1 != 0 else f"+{int(val)}"
        else:
            return f"{val:.1f}" if isinstance(val, float) and val % 1 != 0 else f"{int(val)}"

    merged["较上次赋分总分"] = merged["_diff_total"].apply(format_diff)
    merged["较上次赋分校名"] = merged["_diff_school"].apply(lambda x: format_diff(x) if pd.notna(x) else "")
    merged["较上次赋分班名"] = merged["_diff_class"].apply(lambda x: format_diff(x) if pd.notna(x) else "")

    # 按学号排序
    merged = merged.dropna(subset=["学号"])
    try:
        merged["学号_int"] = merged["学号"].astype(int)
        merged = merged.sort_values("学号_int").reset_index(drop=True)
    except (ValueError, TypeError):
        merged = merged.sort_values("学号").reset_index(drop=True)

    display_cols = [
        "学号", "姓名",
        "赋分总分_上次", "赋分校名_上次", "赋分班名_上次",
        "赋分总分_本次", "赋分校名_本次", "赋分班名_本次",
        "较上次赋分总分", "较上次赋分校名", "较上次赋分班名"
    ]
    header_names = [
        "学号", "姓名",
        "上次赋分总分", "上次赋分校名", "上次赋分班名",
        "本次赋分总分", "本次赋分校名", "本次赋分班名",
        "较上次赋分总分", "较上次校名", "较上次班名"
    ]
    df_display = merged[display_cols].copy()
    df_display.columns = header_names

    if output_name is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = os.path.join(EXPORT_DIR, f"成绩总览对比_{ts}.xlsx")

    try:
        with pd.ExcelWriter(output_name, engine="openpyxl") as writer:
            df_display.to_excel(writer, sheet_name="成绩总览", index=False)

            wb = writer.book
            ws = writer.sheets["成绩总览"]

            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            center_alignment = Alignment(horizontal='center', vertical='center')

            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column):
                for cell in row:
                    if cell.value is not None:
                        cell.border = thin_border
                        cell.alignment = center_alignment

            # 自适应列宽
            for col in ws.columns:
                max_length = 0
                column_letter = col[0].column_letter
                for cell in col:
                    try:
                        val = str(cell.value) if cell.value is not None else ""
                        length = len(val) + 2
                        if length > max_length:
                            max_length = length
                    except:
                        pass
                ws.column_dimensions[column_letter].width = max(max_length, 12)

        return True, f" 成绩总览已导出：{output_name}"
    except Exception as e:
        return False, f" 导出失败：{e}"
