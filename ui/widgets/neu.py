# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""新拟态控件族：按钮、输入框、开关、卡片、模糊背景与阴影"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QDialog, QVBoxLayout, QHBoxLayout,
    QSizePolicy,QGraphicsOpacityEffect,
    QGraphicsScene, QGraphicsPixmapItem, QGraphicsBlurEffect,
)
from PyQt6.QtGui import (QColor, QFont, QPalette, QPainter,
                         QPen, QPixmap, QImage, QPainterPath)
from PyQt6.QtCore import (Qt, QTimer, QRectF, QSize, QPointF, 
                          QPropertyAnimation, QEasingCurve, pyqtProperty, pyqtSignal, QEvent)
from PyQt6.QtGui import QPixmap


# 新拟物风格控件


class _NeuColors:
    BASE      = QColor("#e0e5ec")
    LIGHT     = QColor("#ffffff")
    DARK      = QColor("#a3b1c6")
    TEXT      = QColor("#5a6b8c")
    TEXT_SOFT = QColor("#8a9bb5")
    FOCUS     = QColor(120, 150, 200, 90)
    ACCENT    = QColor(100, 181, 246)
    DANGER    = QColor("#d9534f")
_blur_scene = None
def _get_blur_scene():
    global _blur_scene
    if _blur_scene is None:
        _blur_scene = QGraphicsScene()
    return _blur_scene
def _blur_image(img, radius):
    scene = _get_blur_scene()
    item = QGraphicsPixmapItem(QPixmap.fromImage(img))
    eff = QGraphicsBlurEffect()
    eff.setBlurRadius(radius)
    eff.setBlurHints(QGraphicsBlurEffect.BlurHint.QualityHint)
    item.setGraphicsEffect(eff)
    scene.addItem(item)

    out = QImage(img.size(), QImage.Format.Format_ARGB32_Premultiplied)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    scene.render(p, QRectF(out.rect()), QRectF(img.rect()),
                 Qt.AspectRatioMode.IgnoreAspectRatio)
    p.end()
    scene.removeItem(item)
    return out
def _render_outer_shadow(size, radius, color, blur):
    pad = blur * 2 + 4
    w, h = size.width() + pad * 2, size.height() + pad * 2
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawRoundedRect(QRectF(pad, pad, size.width(), size.height()), radius, radius)
    p.end()
    return _blur_image(img, blur), pad
def _render_inner_shadow(size, radius, color, blur):
    pad = blur * 2 + 4
    w, h = size.width() + pad * 2, size.height() + pad * 2
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    outer = QPainterPath()
    outer.addRect(QRectF(-w, -h, w * 3, h * 3))
    inner = QPainterPath()
    inner.addRoundedRect(QRectF(pad, pad, size.width(), size.height()),
                         radius, radius)
    p.fillPath(outer.subtracted(inner), color)
    p.end()
    return _blur_image(img, blur), pad
class _NeuWidget(QWidget):
    """新拟物控件基类：凸起 / 凹陷两种状态，子类只需要实现 paint_content"""
    BODY_MIN_W = 170
    BODY_MIN_H = 60

    def __init__(self, parent=None):
        super().__init__(parent)
        self._base     = QColor(_NeuColors.BASE)
        self._light    = QColor(_NeuColors.LIGHT)
        self._dark     = QColor(_NeuColors.DARK)
        self._radius   = 16.0
        self._distance = 5
        self._blur     = 12
        self._t        = 0.0
        self._cache    = None

    @property
    def margin(self):
        return self._blur * 2 + 4 + self._distance

    def body_rect(self):
        m = self.margin
        return QRectF(m, m, self.width() - 2 * m, self.height() - 2 * m)

    def sizeHint(self):
        return QSize(2 * self.margin + self.BODY_MIN_W,
                     2 * self.margin + self.BODY_MIN_H)

    def _build_cache(self):
        br = self.body_rect()
        size = QSize(max(1, round(br.width())), max(1, round(br.height())))
        key = (size.width(), size.height(), self._radius, self._blur,
               self._distance, self._light.rgba(), self._dark.rgba())
        if self._cache and self._cache[0] == key:
            return
        light, pad = _render_outer_shadow(size, self._radius, self._light, self._blur)
        dark,  _   = _render_outer_shadow(size, self._radius, self._dark,  self._blur)
        din,   _   = _render_inner_shadow(size, self._radius, self._dark,  self._blur)
        lin,   _   = _render_inner_shadow(size, self._radius, self._light, self._blur)
        self._cache = (key, light, dark, din, lin, pad)

    def paintEvent(self, event):
        self._build_cache()
        if not self._cache:
            return
        _, light, dark, din, lin, pad = self._cache
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.fillRect(self.rect(), self._base)

        br = self.body_rect()
        m  = self.margin
        d  = self._distance
        t  = self._t

        path = QPainterPath()
        path.addRoundedRect(br, self._radius, self._radius)

        if t < 0.999:
            p.setOpacity(1.0 - t)
            p.drawImage(QPointF(m - pad - d, m - pad - d), light)
            p.drawImage(QPointF(m - pad + d, m - pad + d), dark)
            p.setOpacity(1.0)

        p.fillPath(path, self._base)

        if t > 0.001:
            p.save()
            p.setClipPath(path)
            p.setOpacity(t)
            p.drawImage(QPointF(m - pad + d, m - pad + d), din)
            p.drawImage(QPointF(m - pad - d, m - pad - d), lin)
            p.restore()

        self.paint_content(p, br)
        p.end()

    def paint_content(self, p, rect):
        pass
class _NeuButton(_NeuWidget):
    clicked = pyqtSignal()
    BODY_MIN_W = 140
    BODY_MIN_H = 50

    def __init__(self, text="", parent=None):
        super().__init__(parent)
        self._text = text
        self._down = False
        self._font = QFont(self.font())
        self._font.setPointSize(11)
        self._font.setWeight(QFont.Weight.DemiBold)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(160, 90)
        self._anim = QPropertyAnimation(self, b"pressT", self)
        self._anim.setDuration(130)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        # 防止按下后拖动导致卡在凹陷状态
        self._poll_timer = QTimer(self)
        self._poll_timer.setInterval(25)
        self._poll_timer.timeout.connect(self._poll_mouse_released)

    
    def _poll_mouse_released(self):
        if self._down and not (QApplication.mouseButtons() & Qt.MouseButton.LeftButton):
            self._down = False
            self._poll_timer.stop()
            self._animate_to(0.0)
            self._on_force_release()

    def _on_force_release(self):
        """子类可重写release丢失被复位时执行的清理逻辑"""
        pass

    @pyqtProperty(float)
    def pressT(self):
        return self._t

    @pressT.setter
    def pressT(self, value):
        self._t = float(value)
        self.update()

    def _animate_to(self, target):
        self._anim.stop()
        self._anim.setStartValue(self._t)
        self._anim.setEndValue(target)
        self._anim.start()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._down = True
            self._animate_to(1.0)
            self._poll_timer.start()            

    def mouseReleaseEvent(self, e):
        was_down = self._down
        self._down = False
        if e.button() == Qt.MouseButton.LeftButton:
            self._poll_timer.stop()            
            self._animate_to(0.0)
            if was_down and self.rect().contains(e.position().toPoint()):
                self.clicked.emit()

    def paint_content(self, p, rect):
        p.setFont(self._font)
        p.setPen(QPen(_NeuColors.TEXT))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._text)
class _NeuRoundButton(_NeuButton):
    """圆形新拟物按钮"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setMinimumSize(80, 80)
        self._font.setPointSize(18)

    def resizeEvent(self, e):
        br = self.body_rect()
        self._radius = max(1.0, min(br.width(), br.height()) / 2.0)
        self._cache = None
        super().resizeEvent(e)

    def paint_content(self, p, rect):
        p.setFont(self._font)
        p.setPen(QPen(_NeuColors.TEXT))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._text)
class _NeuLineEdit(_NeuWidget):
    BODY_MIN_W = 280
    BODY_MIN_H = 56

    def __init__(self, placeholder="", password=False, parent=None):
        super().__init__(parent)
        self._t = 1.0
        self._radius = 14.0
        self._focused = False
        self.edit = QLineEdit(self)
        self.edit.setPlaceholderText(placeholder)
        self.edit.setFrame(False)
        self.edit.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        if password:
            self.edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.edit.setStyleSheet(
            "QLineEdit{background:transparent;border:none;color:#5a6b8c;"
            "font-size:11pt;selection-background-color:#b7c4d8;"
            "selection-color:#ffffff;}"
        )
        pal = self.edit.palette()
        pal.setColor(QPalette.ColorRole.PlaceholderText, QColor("#9aabc2"))
        self.edit.setPalette(pal)
        self.edit.installEventFilter(self)

    def eventFilter(self, obj, event):
        if obj is self.edit:
            if event.type() == QEvent.Type.FocusIn:
                self._focused = True
                self.update()
            elif event.type() == QEvent.Type.FocusOut:
                self._focused = False
                self.update()
        return super().eventFilter(obj, event)

    def resizeEvent(self, e):
        br = self.body_rect()
        px, py = 22, 8
        self.edit.setGeometry(int(br.x() + px), int(br.y() + py),
                              int(br.width() - 2 * px),
                              int(br.height() - 2 * py))
        super().resizeEvent(e)

    def paint_content(self, p, rect):
        if self._focused:
            p.setPen(QPen(_NeuColors.FOCUS, 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(rect.adjusted(1, 1, -1, -1),
                              self._radius, self._radius)
class _NeuSwitch(QWidget):
    """新拟物风格开关：凹陷轨道 + 凸起圆钮，可点击切换"""
    toggled = pyqtSignal(bool)

    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self._checked = bool(checked)
        self.setFixedSize(84, 44)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def isChecked(self):
        return self._checked

    def setChecked(self, checked):
        self._checked = bool(checked)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._checked = not self._checked
            self.toggled.emit(self._checked)
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), _NeuColors.BASE)

        br = QRectF(10, 9, self.width() - 20, self.height() - 18)
        radius = br.height() / 2

        # 凹陷轨道
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_NeuColors.DARK)
        p.drawRoundedRect(br, radius, radius)
        inner = br.adjusted(2, 2, -2, -2)
        p.setBrush(_NeuColors.DARK.darker(112))
        p.drawRoundedRect(inner, inner.height() / 2, inner.height() / 2)

        # 圆钮
        knob_size = br.height() - 8
        if self._checked:
            knob_x = br.right() - knob_size - 4
            knob_color = _NeuColors.ACCENT
        else:
            knob_x = br.left() + 4
            knob_color = _NeuColors.LIGHT

        # 圆钮阴影
        p.setBrush(_NeuColors.DARK)
        p.drawEllipse(QRectF(knob_x - 1, br.top() + 5,
                             knob_size + 2, knob_size + 2))
        # 圆钮本体
        p.setBrush(knob_color)
        p.drawEllipse(QRectF(knob_x, br.top() + 4, knob_size, knob_size))
        p.end()
class _NeuHintCard(_NeuWidget):
    """新拟物风格提示卡片"""

    def __init__(self, text, parent=None):
        super().__init__(parent)
        # 凹陷状态：只画内阴影，不画外阴影
        self._t = 1.0
        self._radius = 12.0
        self._blur = 5
        self._distance = 2
        self._cache = None
        self._text = text
        self._font = QFont(self.font())
        self._font.setPointSize(9)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        # 按文字行数估算最小高度
        m = self.margin              # 5*2+4+2 = 16
        lines = text.count('\n') + 1
        self.setMinimumHeight(2 * m + lines * 22 + 12)

    def paint_content(self, p, rect):
        p.setFont(self._font)
        p.setPen(QPen(_NeuColors.TEXT_SOFT))
        text_rect = rect.adjusted(16, 6, -16, -6)
        p.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
            | Qt.TextFlag.TextWordWrap,
            self._text,
        )
class _NeuTipCard(_NeuWidget):
    """新拟物风格凸起提示卡片（向上突出、位于标题与输入框之间）"""

    def __init__(self, text, parent=None, font_size=9):
        super().__init__(parent)
        # 凸起状态只画外阴影，视觉上"浮出"背景
        self._t = 0.0
        self._radius = 16.0
        self._blur = 5
        self._distance = 3
        self._cache = None
        self._text = text
        self._font = QFont(self.font())
        self._font.setPointSize(font_size)     
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )

    def paint_content(self, p, rect):
        p.setFont(self._font)
        p.setPen(QPen(_NeuColors.TEXT))
        text_rect = rect.adjusted(18, 6, -18, -6)
        p.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            self._text,
        )
class _NeuConfirmDialog(QDialog):
    """新拟物风格的确认/取消对话框，用于替换 QMessageBox.question"""

    def __init__(self, parent, title, text, ok_text="确定", cancel_text="取消"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(620, 400)
        self.setObjectName("neuConfirmDialog")
        self.setStyleSheet("#neuConfirmDialog{background-color:#e0e5ec;}")
        # 关闭默认问号图标
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 25)
        layout.setSpacing(16)

        # 标题 
        lbl_title = QLabel(title)
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet(
            "color:#5a6b8c;font-size:18pt;font-weight:700;background:transparent;"
        )
        layout.addWidget(lbl_title)

        # 正文卡片
        card = _NeuTipCard(text, font_size=12)
        card.setFixedSize(520, 180)
        layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()

        # 按钮行 
        btn_row = QHBoxLayout()
        btn_row.setSpacing(30)
        btn_row.addStretch()

        ok_btn = _NeuButton(ok_text)
        ok_btn.setFixedSize(160, 100)
        ok_btn._radius = 22.0
        ok_btn._blur = 10
        ok_btn._distance = 4
        ok_btn._cache = None
        ok_btn._font.setPointSize(16)
        ok_btn.clicked.connect(self.accept)
        btn_row.addWidget(ok_btn)

        cancel_btn = _NeuButton(cancel_text)
        cancel_btn.setFixedSize(160, 100)
        cancel_btn._radius = 22.0
        cancel_btn._blur = 10
        cancel_btn._distance = 4
        cancel_btn._cache = None
        cancel_btn._font.setPointSize(16)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())
class _NeuAutoToast(QDialog):
    """新拟物风格自动关闭提示框，用于"智能解锁成功"等即时反馈"""

    def __init__(self, text, duration=1800):
        super().__init__(None)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(540, 220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(0)

        card = _NeuTipCard(text, font_size=16)
        card.setFixedSize(500, 180)
        layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        # 到点自动关闭
        QTimer.singleShot(duration, self.accept)

    def showEvent(self, event):
        super().showEvent(event)
        # 淡入效果
        try:
            eff = QGraphicsOpacityEffect(self)
            self.setGraphicsEffect(eff)
            eff.setOpacity(0.0)
            anim = QPropertyAnimation(eff, b"opacity", self)
            anim.setDuration(250)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start()
            self._fade_in_anim = anim
        except Exception:
            pass
