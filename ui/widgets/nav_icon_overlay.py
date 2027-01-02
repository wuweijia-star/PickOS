# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""导航图标覆盖层（角标与红点）"""
from PyQt6.QtWidgets import (
    QLabel,
)
from PyQt6.QtGui import (QPainter,
                         QPixmap)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import (Qt, QPoint)

class _NavIconOverlay(QLabel):
    """覆盖在导航图标上的临时浮层，用来显示放大/旋转后的图标"""

    def __init__(self, pixmap, global_center, base_size):
        super().__init__(None)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self._base_pixmap = pixmap
        self._center = QPoint(global_center)
        self._base_size = max(8, int(base_size))
        self._scale = 1.0
        self._angle = 0.0

        self._render()

    def set_scale(self, s):
        self._scale = float(s)
        self._render()

    def set_angle(self, a):
        self._angle = float(a)
        self._render()

    def _render(self):
        try:
            size = max(1, int(self._base_size * self._scale))
            scaled = self._base_pixmap.scaled(
                size, size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            if abs(self._angle) > 0.01:
                rotated = QPixmap(scaled.size())
                rotated.fill(Qt.GlobalColor.transparent)
                painter = QPainter(rotated)
                painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                cx = scaled.width() / 2.0
                cy = scaled.height() / 2.0
                painter.translate(cx, cy)
                painter.rotate(self._angle)
                painter.translate(-cx, -cy)
                painter.drawPixmap(0, 0, scaled)
                painter.end()
                scaled = rotated

            self.setPixmap(scaled)
            self.resize(scaled.size())
            self.move(
                self._center.x() - scaled.width() // 2,
                self._center.y() - scaled.height() // 2,
            )
        except Exception:
            pass
