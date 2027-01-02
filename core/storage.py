# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""存储分析分组保留规则与体积格式化"""
import os



# 存储空间分析 
# 分组保留条数
_KEEP_GROUP_PATTERNS = {
    "exports": [
        ("班级积分月度汇总_", "班级积分月度汇总"),
        ("成绩总览对比_", "成绩总览对比"),
    ],
    "backups": [
        ("备份_积分记录_", "备份-积分记录"),
        ("名单备份_", "名单备份"),
        ("积分记录_", "积分记录"),
    ],
}
_KEEP_GROUP_FIELD = {
    "exports": "export_keep_counts",
    "backups": "backup_keep_counts",
}
def _match_keep_type(key, filename):
    for prefix, display in _KEEP_GROUP_PATTERNS.get(key, []):
        if filename.startswith(prefix):
            return display
    return "其它"
def _all_keep_type_names(key):
    names = [display for _, display in _KEEP_GROUP_PATTERNS.get(key, [])]
    names.append("其它")
    return names
def apply_keep_counts(key, dir_path):
    """按类型分组执行保留策略，返回删除的文件数"""
    from app.config import load_config
    if key not in _KEEP_GROUP_FIELD:
        return 0
    if not dir_path or not os.path.exists(dir_path):
        return 0

    cfg = load_config()
    counts = cfg.get(_KEEP_GROUP_FIELD[key], {})

    files = []
    try:
        for f in os.listdir(dir_path):
            p = os.path.join(dir_path, f)
            if os.path.isfile(p):
                try:
                    files.append({
                        "name": f,
                        "path": p,
                        "mtime": os.path.getmtime(p),
                    })
                except OSError:
                    pass
    except OSError:
        return 0

    groups = {}
    for it in files:
        t = _match_keep_type(key, it["name"])
        groups.setdefault(t, []).append(it)

    deleted = 0
    for t, items in groups.items():
        keep = int(counts.get(t, 5))
        items.sort(key=lambda x: -x["mtime"])
        for it in items[keep:]:
            try:
                os.remove(it["path"])
                deleted += 1
            except OSError:
                pass
    return deleted
def _format_size_split(size_bytes):
    """把字节数拆成 (数值字符串, 单位)"""
    try:
        size_bytes = float(size_bytes)
    except (TypeError, ValueError):
        return "0", "B"
    if size_bytes < 1024:
        return f"{int(size_bytes)}", "B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f}", "KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f}", "MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f}", "GB"
def _format_size(size_bytes):
    """把字节数格式化为易读字符串"""
    num, unit = _format_size_split(size_bytes)
    return f"{num} {unit}"
