# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""Toast、升级弹窗、成就弹窗与成就面板入口"""
from qfluentwidgets import (
    InfoBar, InfoBarPosition
)
from PyQt6.QtWidgets import (
    QApplication,
)
from PyQt6.QtCore import (Qt)

def show_level_up_notification(new_level):
    """升级喽，蹦个自定义弹窗庆祝一下，生活要有仪式感"""
    from app.theme import get_theme_colors
    from core.level import LEVEL_TITLES
    from ui.styles import DIALOG_STYLE
    from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
    title = LEVEL_TITLES.get(new_level, "未知")
    _c = get_theme_colors()

    dialog = QDialog()
    dialog.setWindowTitle("🎉 升级")
    dialog.setFixedSize(400, 200)
    dialog.setStyleSheet(DIALOG_STYLE)   # 跟随主题

    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.setSpacing(10)

    title_label = QLabel(f"🎉 升级！Lv.{new_level}")
    title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #64B5F6;")
    layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)

    content_label = QLabel(f"恭喜晋升「{title}」！")
    content_label.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
    layout.addWidget(content_label, alignment=Qt.AlignmentFlag.AlignCenter)

    btn_layout = QHBoxLayout()
    btn_layout.addStretch()
    ok_btn = QPushButton("知道了")
    ok_btn.setFixedWidth(120)
    ok_btn.clicked.connect(dialog.accept)
    btn_layout.addWidget(ok_btn)
    btn_layout.addStretch()
    layout.addLayout(btn_layout)

    screen = QApplication.primaryScreen().availableGeometry()
    dialog.move(screen.center() - dialog.rect().center())
    dialog.exec()
def show_achievement_notification(ach, exp):
    """自定义通知弹窗，狠狠的夸"""
    from app.theme import get_theme_colors
    from ui.styles import DIALOG_STYLE
    from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
    _c = get_theme_colors()

    dialog = QDialog()
    dialog.setWindowTitle("🎉 解锁成就")
    dialog.setFixedSize(420, 200)
    dialog.setStyleSheet(DIALOG_STYLE)   # 不再硬编码

    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.setSpacing(10)

    title = QLabel(f"🎉 解锁成就【{ach['name']}】")
    title.setStyleSheet("font-size: 20px; font-weight: bold; color: #64B5F6;")
    layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

    desc = QLabel(ach['desc'])
    desc.setStyleSheet(f"color: {_c['fg']}; font-size: 14px;")   # 跟随主题
    layout.addWidget(desc, alignment=Qt.AlignmentFlag.AlignCenter)

    exp_label = QLabel(f"获得 {exp} 经验")
    exp_label.setStyleSheet("color: #FFD700; font-size: 16px; font-weight: bold;")
    layout.addWidget(exp_label, alignment=Qt.AlignmentFlag.AlignCenter)

    btn_layout = QHBoxLayout()
    btn_layout.addStretch()
    view_btn = QPushButton("查看成就")
    view_btn.clicked.connect(lambda: (dialog.accept(), open_achievement_panel()))
    confirm_btn = QPushButton("确认")
    confirm_btn.clicked.connect(dialog.accept)
    btn_layout.addWidget(view_btn)
    btn_layout.addWidget(confirm_btn)
    layout.addLayout(btn_layout)

    screen = QApplication.primaryScreen().availableGeometry()
    dialog.move(screen.center() - dialog.rect().center())
    dialog.exec()
def open_achievement_panel():
    """从通知跳转到成就面板"""
    from app.constants import get_main_window
    main = get_main_window()
    if main and hasattr(main, 'settingsInterface'):
        main.settingsInterface.open_achievement()

# Toast通知
def show_toast(parent, msg, type_="info", duration=2000):
    titles = {
        "success": "成功",
        "error": "错误",
        "warning": "⚠️ 警告",
        "info": "提示"
    }
    title = titles.get(type_, "提示")
    if type_ == "success":
        InfoBar.success(title=title, content=msg, parent=parent,
                        position=InfoBarPosition.TOP_RIGHT, duration=duration)
    elif type_ == "error":
        InfoBar.error(title=title, content=msg, parent=parent,
                      position=InfoBarPosition.TOP_RIGHT, duration=duration)
    elif type_ == "warning":
        InfoBar.warning(title=title, content=msg, parent=parent,
                        position=InfoBarPosition.TOP_RIGHT, duration=duration)
    else:
        InfoBar.info(title=title, content=msg, parent=parent,
                     position=InfoBarPosition.TOP_RIGHT, duration=duration)
