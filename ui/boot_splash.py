# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""开机动画与打字机标签"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QVBoxLayout, QGraphicsOpacityEffect,
)
from PyQt6.QtGui import (QColor, QPainter)
from PyQt6.QtCore import (Qt, QTimer, QPoint, QPropertyAnimation, QEasingCurve, pyqtProperty)

class AnimatedLabel(QLabel):
    """支持通过 pyqtProperty 动画化字体大小的 QLabel"""

    # 微软雅黑
    FONT_STACK = (
        "'Microsoft YaHei UI', 'Microsoft YaHei', "
        "'Segoe UI', 'Inter', sans-serif"
    )

    def __init__(self, text, color, font_size, parent=None):
        super().__init__(text, parent)
        self._color = color
        self._font_size = font_size
        self._apply_style()

    def _apply_style(self):
        self.setStyleSheet(
            f"color: {self._color}; "
            f"font-family: {self.FONT_STACK}; "
            f"font-size: {self._font_size}px; "
            f"font-weight: 700; "
            f"background: transparent;"
        )
        self.adjustSize()

    def get_font_size(self):
        return self._font_size

    def set_font_size(self, size):
        """改变字体大小时保持控件中心位置不变"""
        x, y = self.x(), self.y()
        w, h = self.width(), self.height()
        self._font_size = int(size)
        self._apply_style()
        w2, h2 = self.width(), self.height()
        self.move(x + (w - w2) // 2, y + (h - h2) // 2)

    font_size = pyqtProperty(int, get_font_size, set_font_size)


#开机动画
class BootSplash(QWidget):
    """开机动画，版权，P升起，P 缩小ick淡入，Pick左移OS滑入，OPenPick上滑，Powered by展开

看一次挺惊艳，看一千次就该设置里关掉了，不然那是真的很爱看了
    """

    FINAL_SIZE = 160        # PickOS最终字体大小
    BIG_SIZE = 330          # P起始字体大小
    COLOR_PICK = "#FFFFFF"  # Pick白色
    COLOR_OS = "#2196F3"    

    def __init__(self, callback, enable_animation=True):
        super().__init__()
        self.callback = callback

        # 窗口设置
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(1280, 720)
        self.center()

        self.bg_color = QColor(10, 14, 23)

        # 自定义属性所用的内部状态
        self._powered_width_value = 0

        # 版权页
        self._build_credit_page()

        # PickOS
        self.p_label = AnimatedLabel("P", self.COLOR_PICK, self.BIG_SIZE, self)
        self.p_label.hide()

        self.ick_label = AnimatedLabel("ick", self.COLOR_PICK, self.FINAL_SIZE, self)
        self.ick_label.hide()

        self.os_label = AnimatedLabel("OS", self.COLOR_OS, self.FINAL_SIZE, self)
        self.os_label.hide()

        # P 初始定位到屏幕下方之外
        self.p_label.move(
            (self.width() - self.p_label.width()) // 2,
            self.height() + 30,
        )

        # 底部信息
        self._build_bottom_labels()

        self._animations = []
        self._ick_effect = None

        self.show()

        if not enable_animation:
            QTimer.singleShot(100, self.skip)
        else:
            QTimer.singleShot(2000, self._start_animation)

    
    def _build_credit_page(self):
        from app.constants import COPYRIGHT_UI
        self.credit_page = QWidget(self)
        self.credit_page.setGeometry(0, 0, self.width(), self.height())
        self.credit_page.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self.credit_page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addStretch(1)

        credit_label = QLabel(COPYRIGHT_UI)
        credit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        credit_label.setStyleSheet(
            "color: white; "
            "font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', "
            "'Segoe UI', sans-serif; "
            "font-size: 44px; font-weight: bold; "
            "background: transparent;"
        )
        layout.addWidget(credit_label)

        layout.addStretch(1)

   
    def _build_bottom_labels(self):
        # OPenPick
        self.openpick_label = QLabel("OPenPick", self)
        self.openpick_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.openpick_label.setStyleSheet(
            "color: white; "
            "font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', "
            "'Segoe UI', sans-serif; "
            "font-size: 28px; font-weight: bold; "
            "background: transparent;"
        )
        self.openpick_label.adjustSize()
        self._openpick_target_x = (self.width() - self.openpick_label.width()) // 2
        self._openpick_target_y = self.height() - 60   # 距屏幕底部约 120px
        self.openpick_label.move(self._openpick_target_x, self.height() + 40)
        self.openpick_label.hide()

   
        self.powered_container = QWidget(self)
        self.powered_container.setStyleSheet("background: transparent;")
 

        self.powered_label = QLabel("—— Powered by ——", self.powered_container)
        self.powered_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.powered_label.setWordWrap(False)
        self.powered_label.setStyleSheet(
            "color: rgba(255,255,255,0.75); "
            "font-family: 'Microsoft YaHei UI', 'Microsoft YaHei', "
            "'Segoe UI', sans-serif; "
            "font-size: 18px; "
            "background: transparent;"
        )
        self.powered_label.adjustSize()
        self._powered_full_width = self.powered_label.width()
        self._powered_height = self.powered_label.height()
        self.powered_label.setFixedSize(
            self._powered_full_width, self._powered_height
        )

        # Powered by 的目标 y：在 OPenPick 上方留 12px 间距
        self._powered_target_y = (
            self._openpick_target_y - self._powered_height - 12
        )

        # 容器初始宽度为 0，位置在屏幕中央
        self.powered_container.setFixedSize(0, self._powered_height)
        self.powered_container.move(self.width() // 2, self._powered_target_y)
        self.powered_label.move(-self._powered_full_width // 2, 0)
        self.powered_container.hide()


    def _get_powered_width(self):
        return self._powered_width_value

    def _set_powered_width(self, v):
        self._powered_width_value = int(v)
        w = self._powered_width_value
        # 容器宽度变化，且始终保持在屏幕水平居中
        self.powered_container.setFixedWidth(max(0, w))
        self.powered_container.move(
            (self.width() - w) // 2, self._powered_target_y
        )
        # 子 QLabel 相对容器居中
        self.powered_label.move((w - self._powered_full_width) // 2, 0)

    powered_width = pyqtProperty(int, fget=_get_powered_width, fset=_set_powered_width)

   
    @staticmethod
    def _align_baseline(label_a, label_b, base_y):
        fm_a = label_a.fontMetrics()
        fm_b = label_b.fontMetrics()
        baseline_a = base_y + (label_a.height() - fm_a.height()) // 2 + fm_a.ascent()
        b_top = baseline_a - fm_b.ascent() - (label_b.height() - fm_b.height()) // 2
        return b_top


    # 隐藏版权页
  
    def _start_animation(self):
        self.credit_page.hide()
        self.p_label.show()

        target_x = (self.width() - self.p_label.width()) // 2
        target_y = (self.height() - self.p_label.height()) // 2

        anim = QPropertyAnimation(self.p_label, b"pos", self)
        anim.setDuration(700)
        anim.setStartValue(QPoint(target_x, self.height() + 30))
        anim.setEndValue(QPoint(target_x, target_y))
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(self._step_shrink)
        anim.start()
        self._animations.append(anim)

   
    # P 缩小同时 ick 出现

    def _step_shrink(self):
        tmp_ratio = self.FINAL_SIZE / self.BIG_SIZE
        p_w_small = int(self.p_label.width() * tmp_ratio)
        p_h_small = int(self.p_label.height() * tmp_ratio)

        ick_w = self.ick_label.width()
        ick_h = self.ick_label.height()

        pick_w = p_w_small + ick_w
        pick_start_x = (self.width() - pick_w) // 2
        final_y = (self.height() - p_h_small) // 2

        anim_shrink = QPropertyAnimation(self.p_label, b"font_size", self)
        anim_shrink.setDuration(400)
        anim_shrink.setStartValue(self.BIG_SIZE)
        anim_shrink.setEndValue(self.FINAL_SIZE)
        anim_shrink.setEasingCurve(QEasingCurve.Type.OutCubic)

        anim_move = QPropertyAnimation(self.p_label, b"pos", self)
        anim_move.setDuration(400)
        anim_move.setStartValue(self.p_label.pos())
        anim_move.setEndValue(QPoint(pick_start_x, final_y))
        anim_move.setEasingCurve(QEasingCurve.Type.OutCubic)

        ick_x = pick_start_x + p_w_small
        ick_y = final_y + (p_h_small - ick_h) // 2
        self.ick_label.move(ick_x, ick_y)
        self.ick_label.show()

        effect = QGraphicsOpacityEffect(self.ick_label)
        effect.setOpacity(0.0)
        self.ick_label.setGraphicsEffect(effect)
        self._ick_effect = effect

        anim_fade = QPropertyAnimation(effect, b"opacity", self)
        anim_fade.setDuration(400)
        anim_fade.setStartValue(0.0)
        anim_fade.setEndValue(1.0)

        def _after_shrink():
            p_w = self.p_label.width()
            ick_w_now = self.ick_label.width()
            pick_w_now = p_w + ick_w_now
            new_start_x = (self.width() - pick_w_now) // 2
            new_y = (self.height() - self.p_label.height()) // 2
            self.p_label.move(new_start_x, new_y)

            ick_top = self._align_baseline(self.p_label, self.ick_label, new_y)
            self.ick_label.move(new_start_x + p_w, ick_top)

            QTimer.singleShot(250, self._step_add_os)

        anim_shrink.finished.connect(_after_shrink)

        anim_shrink.start()
        anim_move.start()
        anim_fade.start()

        self._animations.extend([anim_shrink, anim_move, anim_fade])

 
    # ：Pick 左移，OS 从右侧滑入
   
    def _step_add_os(self):
        if self._ick_effect is not None:
            self.ick_label.setGraphicsEffect(None)
            self._ick_effect = None

        p_w = self.p_label.width()
        ick_w = self.ick_label.width()
        os_w = self.os_label.width()

        pick_w = p_w + ick_w
        total_w = pick_w + os_w

        total_start_x = (self.width() - total_w) // 2
        final_y = self.p_label.y()

        pick_new_x = total_start_x
        os_new_x = total_start_x + pick_w

        os_new_y = self._align_baseline(self.p_label, self.os_label, final_y)

        os_start_x = self.width() + 60
        self.os_label.move(os_start_x, os_new_y)
        self.os_label.show()

        anim_p_slide = QPropertyAnimation(self.p_label, b"pos", self)
        anim_p_slide.setDuration(1000)
        anim_p_slide.setStartValue(self.p_label.pos())
        anim_p_slide.setEndValue(QPoint(pick_new_x, final_y))
        anim_p_slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        ick_new_x = pick_new_x + p_w

        anim_ick_slide = QPropertyAnimation(self.ick_label, b"pos", self)
        anim_ick_slide.setDuration(600)
        anim_ick_slide.setStartValue(self.ick_label.pos())
        anim_ick_slide.setEndValue(QPoint(ick_new_x, self.ick_label.y()))
        anim_ick_slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        anim_os_slide = QPropertyAnimation(self.os_label, b"pos", self)
        anim_os_slide.setDuration(800)
        anim_os_slide.setStartValue(QPoint(os_start_x, os_new_y))
        anim_os_slide.setEndValue(QPoint(os_new_x, os_new_y))
        anim_os_slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        # OS 滑入完成后，开始 OPenPick 上滑
        anim_os_slide.finished.connect(self._step_show_openpick)

        anim_p_slide.start()
        anim_ick_slide.start()
        anim_os_slide.start()

        self._animations.extend([anim_p_slide, anim_ick_slide, anim_os_slide])
    # OPenPick 从下方滑入
    def _step_show_openpick(self):
        self.openpick_label.show()

        anim = QPropertyAnimation(self.openpick_label, b"pos", self)
        anim.setDuration(500)
        anim.setStartValue(QPoint(self._openpick_target_x, self.height() + 40))
        anim.setEndValue(QPoint(self._openpick_target_x, self._openpick_target_y))
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(self._step_expand_powered)
        anim.start()
        self._animations.append(anim)


    # 第五步：Powered by 从中间向两边展开
   
    def _step_expand_powered(self):
        # 重置到初始状态
        self._powered_width_value = 0
        self.powered_container.setFixedWidth(0)
        self.powered_container.move(self.width() // 2, self._powered_target_y)
        self.powered_label.move(-self._powered_full_width // 2, 0)
        self.powered_container.show()

      
        anim = QPropertyAnimation(self, b"powered_width", self)
        anim.setDuration(500)
        anim.setStartValue(0)
        anim.setEndValue(self._powered_full_width)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._animations.append(anim)

        # 停留后结束
        QTimer.singleShot(1000, self.skip)

    
    def center(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), self.bg_color)

    def skip(self):
        """开机动画收工，关窗、点火、拉起主窗口"""
        if getattr(self, "_skip_done", False):
            return
        self._skip_done = True

        app = QApplication.instance()
        if app is not None:
            app.setQuitOnLastWindowClosed(False)

        self.close()
        if self.callback:
            cb = self.callback
            self.callback = None   # 防止重复触发
            QTimer.singleShot(0, cb)

    def _fade_out_and_launch(self):
        """立即关闭开机动画并启动主窗口（无渐暗）"""
        app = QApplication.instance()
        if app is not None:
            app.setQuitOnLastWindowClosed(False)
        self.close()
        if self.callback:
            QTimer.singleShot(0, self.callback)
