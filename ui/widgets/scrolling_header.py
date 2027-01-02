# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""滚动标题头及其安装工具"""
from PyQt6.QtGui import (QColor)
from PyQt6.QtWidgets import (
    QHeaderView,
)
from PyQt6.QtCore import (Qt, QTimer)



#可滚动表头
class ScrollingHeaderView(QHeaderView):
    STEP_PX = 1
    INTERVAL_MS = 80
    GAP_PX = 40
    PADDING_PX = 6
    BG_COLOR = "#1E1E2A"
    TEXT_COLOR = "#C0C0D0"

    def __init__(self, orientation, parent=None):
        from app.theme import get_theme_colors
        super().__init__(orientation, parent)
        self.setHighlightSections(False)

        try:
            _c = get_theme_colors()
            self.BG_COLOR = _c["bg_card"]
            self.TEXT_COLOR = _c["fg_dim"]
        except Exception:
            pass

        self._offset = 0
        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVAL_MS)
        self._timer.timeout.connect(self._on_tick)
        self._timer.start()

    def _on_tick(self):
        if self._has_overflow():
            self._offset += self.STEP_PX
            self.viewport().update()

    def _has_overflow(self):
        """检查是否存在放不下的表头文字"""
        model = self.model()
        if model is None:
            return False
        fm = self.fontMetrics()
        for i in range(self.count()):
            text = model.headerData(i, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole)
            if text is None:
                continue
            text = str(text)
            if not text:
                continue
            if fm.horizontalAdvance(text) > self.sectionSize(i) - self.PADDING_PX:
                return True
        return False

    def paintSection(self, painter, rect, logicalIndex):
        # 先让默认实现绘制背景、边框、排序箭头等
        super().paintSection(painter, rect, logicalIndex)

        model = self.model()
        if model is None:
            return
        text = model.headerData(logicalIndex, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole)
        if text is None:
            return
        text = str(text)
        if not text:
            return

        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(text)
        if text_width <= rect.width() - self.PADDING_PX:
            return  # 能完整显示，沿用默认绘制

        # 无法完整显示 —— 覆盖原文字并绘制滚动文本
        painter.save()
        painter.fillRect(rect, QColor(self.BG_COLOR))
        painter.setClipRect(rect)
        painter.setPen(QColor(self.TEXT_COLOR))

        cycle = text_width + self.GAP_PX
        offset = self._offset % cycle
        text_top = rect.y() + (rect.height() - fm.height()) // 2
        baseline_y = text_top + fm.ascent()

        x = rect.x() + self.PADDING_PX // 2 - offset
        right = rect.x() + rect.width()
        while x < right:
            painter.drawText(x, baseline_y, text)
            x += cycle

        painter.restore()
def install_scrolling_header(table_widget):
    """为 QTableWidget 的横向表头启用文字滚动效果"""
    old = table_widget.horizontalHeader()

    header = ScrollingHeaderView(Qt.Orientation.Horizontal, table_widget)

    # 把旧表头的属性拷贝过来
    if old is not None:
        header.setSectionsClickable(old.sectionsClickable())
        header.setHighlightSections(False)          #  关掉，防止表头列高亮
        header.setStretchLastSection(old.stretchLastSection())
        header.setDefaultAlignment(old.defaultAlignment())
        header.setSectionsMovable(old.sectionsMovable())
    else:
        header.setHighlightSections(False)         

    table_widget.setHorizontalHeader(header)
    return header
