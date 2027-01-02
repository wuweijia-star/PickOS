# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""程序根目录与 system 资源目录定位、资源文件查找"""
import os
import sys

def get_program_root():
    """程序根目录：打包运行取 exe 所在目录，源码运行取脚本所在目录"""
    return os.path.dirname(os.path.abspath(
        sys.executable if getattr(sys, 'frozen', False) else __file__
    ))
def get_system_dir():
    """
    外部根目录下的 system 文件夹。
    先看程序根目录下的 system，再看根目录上一级的 system，
    哪个真实存在就用哪个；都不存在时返回程序根目录下的 system。
    """
    from app.constants import SYSTEM_DIR_NAME
    root = get_program_root()
    candidates = [
        os.path.join(root, SYSTEM_DIR_NAME),
        os.path.join(os.path.dirname(root), SYSTEM_DIR_NAME),
    ]
    for path in candidates:
        try:
            if os.path.isdir(path):
                return path
        except Exception:
            continue
    return candidates[0]
def find_system_file(*names):
    """在 system 文件夹里按顺序找，返回第一个存在的文件绝对路径，找不到返回 None"""
    system_dir = get_system_dir()
    for name in names:
        path = os.path.join(system_dir, name)
        try:
            if os.path.isfile(path):
                return path
        except Exception:
            continue
    return None
