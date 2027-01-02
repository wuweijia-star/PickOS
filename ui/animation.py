# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""进度条等控件动画工具"""
from PyQt6.QtCore import (QPropertyAnimation, QEasingCurve)


#进度条动画通用工具
def animate_progress_bar(progress_bar, target_value, duration=1800):
    """
    0 慢慢推到 target_value，开关在 enable_progress_animation，用户想关就关不强求
    """
    from app.config import load_config
    if progress_bar is None:
        return

    target_value = int(target_value)

    # 读取全局开关
    if not load_config().get("enable_progress_animation", True):
        progress_bar.setValue(target_value)
        return

    # 如果旧动画在跑，先停掉
    old = getattr(progress_bar, '_current_anim', None)
    if old is not None:
        try:
            old.stop()
        except Exception:
            pass

    anim = QPropertyAnimation(progress_bar, b"value")
    anim.setDuration(duration)
    anim.setStartValue(0)
    anim.setEndValue(target_value)
    anim.setEasingCurve(QEasingCurve.Type.OutQuad)

    progress_bar._current_anim = anim  # 引用挂在 bar 自身上，防止被 GC

    def on_finished(a=anim, bar=progress_bar):
        if getattr(bar, '_current_anim', None) is a:
            bar._current_anim = None

    anim.finished.connect(on_finished)
    anim.start()

#开机动画
