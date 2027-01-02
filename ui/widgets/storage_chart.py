# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""环形图、图例、分类卡片与文件行控件"""
from PyQt6.QtGui import (QColor, QFont, QBrush, QPainter,
                         QPen)
from PyQt6.QtCore import (Qt, QRectF, QPointF, 
                          QPropertyAnimation, QEasingCurve, pyqtProperty)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QVBoxLayout, QHBoxLayout,
)



# 环形图
class DonutChart(QWidget):
    """
    蓝 = user已用
  紫 = 磁盘已用
    白 = 磁盘还能浪
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.segments = []       
        self.total_size = 0
        self.center_num = "0"
        self.center_unit = "B"
        self.center_sub = ""
        self.setMinimumHeight(250)

        self._progress = 0.0     # 0.0 ~ 1.0
        self._anim = None

    
    def _get_progress(self):
        return self._progress

    def _set_progress(self, v):
        self._progress = float(v)
        self.update()

    progress = pyqtProperty(float, fget=_get_progress, fset=_set_progress)

    # 对外接口
    def set_data(self, segments, center_num, center_unit, center_sub, animate=True):
        """设置数据并启动动画"""
        self.segments = segments
        self.total_size = sum(s["size"] for s in segments)
        self.center_num = center_num
        self.center_unit = center_unit
        self.center_sub = center_sub
        self._start_animation(animate)

    def _start_animation(self, animate=True):
        # 停掉旧动画
        from app.config import load_config
        if self._anim is not None:
            try:
                self._anim.stop()
            except Exception:
                pass
            self._anim = None

        # 读取全局开关
        try:
            enabled = load_config().get("enable_progress_animation", True)
        except Exception:
            enabled = True

        if not animate or not enabled:
            self._progress = 1.0
            self.update()
            return

        anim = QPropertyAnimation(self, b"progress")
        anim.setDuration(1400)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._anim = anim

    # 绘制
    def paintEvent(self, event):
        from app.theme import get_theme_colors
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        _c = get_theme_colors()

        w, h = self.width(), self.height()
        size = min(w, h) - 16
        if size <= 10:
            return
        cx, cy = w / 2.0, h / 2.0
        rect = QRectF(cx - size / 2.0, cy - size / 2.0, size, size)

        # 底层灰环（占位）
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(_c["border"])))
        painter.drawEllipse(rect)

        # 三段扇形
        if self.total_size > 0 and self._progress > 0:
            start_angle = 90 * 16
            p = self._progress
            for seg in self.segments:
                if seg["size"] <= 0:
                    continue
                full_span = -int(seg["size"] / self.total_size * 360 * 16)
                span = int(full_span * p)
                if span != 0:
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QBrush(QColor(seg["color"])))
                    painter.drawPie(rect, start_angle, span)
                start_angle += full_span

        # 中心挖空
        inner_size = size * 0.60
        inner_rect = QRectF(cx - inner_size / 2.0, cy - inner_size / 2.0, inner_size, inner_size)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(_c["bg_alt"]))) 
        painter.drawEllipse(inner_rect)

        # 中心文字
        num_font = QFont("Microsoft YaHei", 24, QFont.Weight.Bold)
        unit_font = QFont("Microsoft YaHei", 11)

        painter.setFont(num_font)
        fm_num = painter.fontMetrics()
        num_w = fm_num.horizontalAdvance(self.center_num)

        painter.setFont(unit_font)
        fm_unit = painter.fontMetrics()
        unit_w = fm_unit.horizontalAdvance(" " + self.center_unit)

        total_w = num_w + unit_w
        start_x = cx - total_w / 2.0
        target_center_y = cy - inner_size * 0.06
        baseline_y = target_center_y + (fm_num.ascent() - fm_num.descent()) / 2.0

        painter.setFont(num_font)
        painter.setPen(QPen(QColor(_c["fg_bright"])))
        painter.drawText(QPointF(start_x, baseline_y), self.center_num)

        painter.setFont(unit_font)
        painter.setPen(QPen(QColor(_c["fg_dim"])))
        painter.drawText(QPointF(start_x + num_w + 3, baseline_y - 2), self.center_unit)

        painter.setFont(QFont("Microsoft YaHei", 10))
        painter.setPen(QPen(QColor(_c["fg_dim"])))
        desc_rect = QRectF(cx - inner_size / 2.0, cy + inner_size * 0.06, inner_size, inner_size * 0.22)
        painter.drawText(desc_rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, self.center_sub)
class LegendWidget(QWidget):
    """图例：彩点 + 名称，水平居中"""
    def __init__(self, items=None, parent=None):
        super().__init__(parent)
        self.items = items or []   # [{"name":..., "color":..., "size":...}, ...]
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(22)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._populate()

    def _populate(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        while self._layout.count():
            item = self._layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        for c in self.items:
            wrap = QWidget()
            h = QHBoxLayout(wrap)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(7)

            dot = QFrame()
            dot.setFixedSize(11, 11)
            # 白色圆点加描边，与背景区分
            if c["color"].upper() in ("#F5F5F5", "#FFFFFF"):
                dot.setStyleSheet(
                    f"background: {_c['fg_bright']}; border-radius: 5px; "
                    f"border: 1px solid {_c['border_light']};"
                )
            else:
                dot.setStyleSheet(
                    f"background: {c['color']}; border-radius: 5px; border: none;"
                )
            h.addWidget(dot)

            lbl = QLabel(c["name"])
            lbl.setStyleSheet(
                f"color: {_c['fg']}; font-size: 13px; background: transparent;"
            )
            h.addWidget(lbl)

            self._layout.addWidget(wrap)

    def update_items(self, items):
        self.items = items
        self._populate()


# 大类卡片
class CategoryCard(QFrame):
    """大类卡片：标题 + 右侧按钮 + 大数字 + 描述；点击整卡进入子页"""
    def __init__(self, category, on_open=None, parent=None):
        from app.theme import get_theme_colors
        from core.storage import _format_size_split
        super().__init__(parent)
        _c = get_theme_colors()
        self.category = category
        self.on_open = on_open
        self.setObjectName("categoryCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QFrame#categoryCard {{
                background: {_c['bg_alt']};
                border-radius: 14px;
                border: 1px solid {_c['border']};
            }}
            QFrame#categoryCard:hover {{
                background: {_c['bg_card']};
                border: 1px solid #64B5F6;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        # 第一行：标题 + 按钮
        top_row = QHBoxLayout()
        title = QLabel(category.get("name", ""))
        title.setStyleSheet(
            f"color: {_c['fg_bright']}; font-size: 16px; font-weight: 600;"
            f" background: transparent;"
        )
        top_row.addWidget(title)
        top_row.addStretch()

        button_text = category.get("button_text", "查看")
        self.btn = QPushButton(button_text)
        self.btn.setFixedSize(80, 34)
        self.btn.setStyleSheet("""
            QPushButton {
                background: rgba(100, 181, 246, 0.15);
                color: #64B5F6;
                border: 1px solid rgba(100, 181, 246, 0.35);
                border-radius: 17px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: rgba(100, 181, 246, 0.28);
            }
            QPushButton:pressed {
                background: rgba(100, 181, 246, 0.4);
            }
        """)
        self.btn.clicked.connect(self._emit_open)
        top_row.addWidget(self.btn)
        layout.addLayout(top_row)

        # 第二行：大数字 + 单位
        num_str, unit_str = _format_size_split(category.get("size", 0))
        num_row = QHBoxLayout()
        num_row.setContentsMargins(0, 0, 0, 0)
        num_row.setSpacing(6)

        num_label = QLabel(num_str)
        num_label.setStyleSheet(
            f"color: {_c['fg_bright']}; font-size: 30px; font-weight: 700;"
            f" background: transparent;"
        )
        num_row.addWidget(num_label, 0, Qt.AlignmentFlag.AlignBottom)

        unit_label = QLabel(unit_str)
        unit_label.setStyleSheet(
            f"color: {_c['fg_dim']}; font-size: 14px; font-weight: 500;"
            f" background: transparent; padding-bottom: 6px;"
        )
        num_row.addWidget(unit_label, 0, Qt.AlignmentFlag.AlignBottom)

        num_row.addStretch()
        layout.addLayout(num_row)

        # 第三行：描述
        desc = QLabel(category.get("desc", ""))
        desc.setStyleSheet(
            f"color: {_c['fg_dim']}; font-size: 12px; background: transparent;"
        )
        desc.setWordWrap(True)
        layout.addWidget(desc)

    def _emit_open(self):
        if self.on_open:
            self.on_open(self.category)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._emit_open()
            return
        try:
            super().mousePressEvent(event)
        except RuntimeError:
            pass


#  子页
class FileRow(QFrame):
    """文件行：支持双击触发回调"""
    def __init__(self, item, parent_dialog):
        from app.theme import get_theme_colors
        from core.storage import _format_size
        super().__init__()
        _c = get_theme_colors()
        self.item = item
        self.parent_dialog = parent_dialog
        self.setStyleSheet(f"""
            QFrame {{
                background: {_c['bg_card']};
                border-radius: 10px;
                border: 1px solid {_c['border']};
            }}
            QFrame:hover {{
                background: rgba(100, 181, 246, 0.10);
                border: 1px solid rgba(100, 181, 246, 0.25);
            }}
        """)
        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        h = QHBoxLayout(self)
        h.setContentsMargins(14, 8, 14, 8)

        name = QLabel(item.get("name", ""))
        name.setStyleSheet(
            f"color: {_c['fg']}; font-size: 14px; background: transparent;"
        )
        h.addWidget(name, stretch=1)

        size_label = QLabel(_format_size(item.get("size", 0)))
        size_label.setStyleSheet(
            f"color: {_c['fg_dim']}; font-size: 13px; background: transparent;"
        )
        size_label.setFixedWidth(100)
        size_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        h.addWidget(size_label)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if getattr(self.parent_dialog, "manage_count", False):
                self.parent_dialog.open_file_menu(self.item)
        super().mouseDoubleClickEvent(event)
