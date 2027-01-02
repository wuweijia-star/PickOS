# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""表格选中态清理器"""
from PyQt6.QtWidgets import (
    QApplication,
)
from PyQt6.QtCore import (Qt, QPoint, QRect, QObject, QEvent)

class TableSelectionCleaner(QObject):
    """点击表格外区域时，自动清除表格的选中高亮
    只调用 clearSelection()，不会清除 item 的背景色 ——
    因此搜索结果设置的黄色高亮背景会被保留
    点击按钮（含按钮内部子控件）时不清空，避免删除了
       「先选行再点表格外按钮」的交互
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tables = []

    def register(self, table):
        if table is not None and table not in self._tables:
            self._tables.append(table)

    #判断点击是否发生在按钮上
    @staticmethod
    def _is_button_click(obj, gp):
        try:
            from PyQt6.QtWidgets import QAbstractButton
        except Exception:
            return False

        #从事件接收者向上找
        try:
            probe = obj
            depth = 0
            while probe is not None and depth < 25:
                if isinstance(probe, QAbstractButton):
                    return True
                parent = probe.parent() if hasattr(probe, "parent") else None
                probe = parent
                depth += 1
        except Exception:
            pass

        # 2) 从鼠标位置向上找（更保险，覆盖事件被父控件拦截的情况）
        try:
            w = QApplication.widgetAt(gp)
            depth = 0
            while w is not None and depth < 25:
                if isinstance(w, QAbstractButton):
                    return True
                w = w.parentWidget()
                depth += 1
        except Exception:
            pass

        return False

    def eventFilter(self, obj, event):
        if event.type() != QEvent.Type.MouseButtonPress:
            return False
        try:
            if event.button() != Qt.MouseButton.LeftButton:
                return False
            gp = event.globalPosition().toPoint()
        except Exception:
            return False

        # 不清空
        if self._is_button_click(obj, gp):
            return False

        for table in list(self._tables):
            try:
                if table is None or not table.isVisible():
                    continue
                tl = table.mapToGlobal(QPoint(0, 0))
                if not QRect(tl, table.size()).contains(gp):
                    table.clearSelection()
            except Exception:
                pass
        return False
