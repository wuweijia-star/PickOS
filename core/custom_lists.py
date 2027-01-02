# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""自定义名单读写"""
import json
import os

def load_custom_lists():
    """加载自定义名单数据，返回列表，每个元素 {"name": 名单名, "items": [{"category":类别, "members":[学号], "bonus":加分}]}"""
    from app.constants import CUSTOM_LISTS_FILE
    if os.path.exists(CUSTOM_LISTS_FILE):
        try:
            with open(CUSTOM_LISTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    # 检查是否为新格式（第一个元素有 "items" 键）
                    if data and "items" in data[0]:
                        return data
                    else:
                        # 旧格式转换：将旧名单转为只有一个类别的条目
                        new_data = []
                        for item in data:
                            if "name" in item and "members" in item:
                                new_item = {
                                    "name": item["name"],
                                    "items": [{"category": item["name"], "members": item["members"], "bonus": 0}]
                                }
                                new_data.append(new_item)
                        # 保存新格式
                        save_custom_lists(new_data)
                        return new_data
        except:
            pass
    return []
def save_custom_lists(lists):
    """保存自定义名单数据"""
    from app.constants import CUSTOM_LISTS_FILE
    with open(CUSTOM_LISTS_FILE, "w", encoding="utf-8") as f:
        json.dump(lists, f, ensure_ascii=False, indent=2)
