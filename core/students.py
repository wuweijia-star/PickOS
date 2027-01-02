# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""学生名单读取"""
import pandas as pd


#数据层函数
def load_student_list(file_path):
    try:
        df_stu = pd.read_excel(file_path, engine="openpyxl")
        if "学号" not in df_stu.columns or "姓名" not in df_stu.columns:
            return None, None, f" 文件 {file_path} 必须包含“学号”和“姓名”两列"
        df_stu = df_stu[["学号", "姓名"]].drop_duplicates(subset=["学号"])
        df_stu["学号"] = df_stu["学号"].astype(str)
        id_to_name = dict(zip(df_stu["学号"], df_stu["姓名"]))
        return df_stu, id_to_name, f"成功载入 {len(df_stu)} 名学生（来自 {file_path}）"
    except FileNotFoundError:
        return None, None, f" 找不到文件：{file_path}"
    except Exception as e:
        return None, None, f" 读取失败：{e}"
