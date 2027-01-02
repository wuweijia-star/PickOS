# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""system 文件夹文本/文档/图标读取与占位符渲染，含使用指南加载"""
from PyQt6.QtGui import QPixmap

from app.constants import SYSTEM_DIR_NAME, USER_GUIDE_DOC_NAMES

def load_system_text(*names):
    """读取 system 文件夹下的文本文件（自动尝试常见编码），找不到或为空返回 None"""
    from app.paths import find_system_file
    path = find_system_file(*names)
    if not path:
        print('[system] 未找到文档：' + SYSTEM_DIR_NAME + '/' + str(names[0]))
        return None
    for enc in ('utf-8-sig', 'utf-8', 'gbk', 'utf-16'):
        try:
            with open(path, 'r', encoding=enc) as f:
                text = f.read()
        except (UnicodeError, LookupError):
            continue
        except Exception as e:
            print('[system] 文档读取失败：' + path + '（' + str(e) + '）')
            return None
        if text.strip():
            print('[system] 文档已加载：' + path)
            return text
    print('[system] 文档为空或编码无法识别：' + path)
    return None
def apply_system_vars(text):
    """
    把外部文档里的 {SYSTEM_NAME} 一类占位符替换成实际值。
    用 replace 而不是 format，文档里出现别的花括号也不会报错。
    """
    from app.constants import COPYRIGHT_UI, SYSTEM_AUTHOR, SYSTEM_CONTACT, SYSTEM_LICENSE, SYSTEM_NAME, SYSTEM_VERSION, SYSTEM_WEBSITE, SYSTEM_YEAR
    if not text:
        return text
    for key, value in (
        ('{SYSTEM_NAME}', SYSTEM_NAME),
        ('{SYSTEM_VERSION}', SYSTEM_VERSION),
        ('{SYSTEM_AUTHOR}', SYSTEM_AUTHOR),
        ('{SYSTEM_CONTACT}', SYSTEM_CONTACT),
        ('{SYSTEM_WEBSITE}', SYSTEM_WEBSITE),
        ('{SYSTEM_LICENSE}', SYSTEM_LICENSE),
        ('{SYSTEM_YEAR}', SYSTEM_YEAR),
        ('{COPYRIGHT_UI}', COPYRIGHT_UI),
    ):
        text = text.replace(key, value)
    return text
def load_system_doc(*names):
    """读取并渲染 system 文件夹下的一份文档，找不到返回 None"""
    return apply_system_vars(load_system_text(*names))
def load_system_icon_pixmap():
    """从 system 文件夹读取图标，返回可用的 QPixmap，否则 None"""
    from app.paths import find_system_file
    from app.constants import SYSTEM_ICON_NAMES
    path = find_system_file(*SYSTEM_ICON_NAMES)
    if not path:
        print('[system] 未找到图标：请把 ' + '、'.join(SYSTEM_ICON_NAMES)
              + ' 中任意一个放到 ' + SYSTEM_DIR_NAME + ' 文件夹')
        return None
    try:
        with open(path, 'rb') as f:
            data = f.read()
    except Exception as e:
        print('[system] 图标读取失败：' + path + '（' + str(e) + '）')
        return None
    try:
        pixmap = QPixmap()
        if not pixmap.loadFromData(data):
            print('[system] 图标无法解析：' + path)
            return None
    except Exception as e:
        print('[system] 图标加载异常：' + str(e))
        return None
    print('[system] 图标已加载：' + path)
    return pixmap

    

USER_GUIDE_MISSING_TEXT = (
    "未在 system 文件夹中找到使用指南文档\n\n"
    "请把指南放到程序根目录下的 " + SYSTEM_DIR_NAME + " 文件夹，可用文件名：\n"
    + "、".join(SYSTEM_DIR_NAME + "/" + n for n in USER_GUIDE_DOC_NAMES) + "\n\n"
    "文档中可以使用 {SYSTEM_NAME}、{SYSTEM_VERSION}、{SYSTEM_CONTACT} 等占位符，"
    "程序打开时会自动替换成实际内容。"
)
def load_user_guide_text():
    """使用指南：只从 system 文件夹读取，读不到就提示应放置的文件名"""
    return load_system_doc(*USER_GUIDE_DOC_NAMES) or USER_GUIDE_MISSING_TEXT
