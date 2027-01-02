# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""彩蛋特效：现代卡片便签、触发卡、爱心雨与感谢卡"""
import math
import random
import time

from PyQt6.QtCore import (
    Qt, QTimer, QRectF, QPointF, QPropertyAnimation, QEasingCurve, pyqtProperty
)
from PyQt6.QtGui import (
    QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPixmap
)
from PyQt6.QtWidgets import QApplication, QDialog, QWidget

from app.theme import get_theme_colors


ACCENT = "#3B82F6"
ACCENT_LIGHT = "#64B5F6"

#彩蛋时间轴
HEART_FORM_SPREAD = 0.0042    
HEART_FORM_DUR = 0.25        
HEART_HOLD_END = 2.80      
HEART_FADE_DUR = 0.55       

SCATTER_START = HEART_HOLD_END  
SCATTER_SPAN = 2.05         
SCATTER_FADE_IN = 0.40
SCATTER_FADE_OUT = 0.70
SCATTER_END_MIN = 9.55
SCATTER_END_MAX = 10.15

THANK_START = 6.00             
THANK_FADE_IN = 0.50
THANK_HOLD_END = 10.15
THANK_FADE_OUT = 0.55
NORMAL_TOTAL = 10.85
THANK_ONLY_TOTAL = 4.35


def _mix(c1, c2, ratio):
    a, b = QColor(c1), QColor(c2)
    r = int(a.red() + (b.red() - a.red()) * ratio)
    g = int(a.green() + (b.green() - a.green()) * ratio)
    bl = int(a.blue() + (b.blue() - a.blue()) * ratio)
    return QColor(r, g, bl)


def _palette():
    c = get_theme_colors()
    bg = c.get("bg", "#F0F2F5")
    fg = c.get("fg", "#1A1A24")
    dark = QColor(bg).lightnessF() < 0.5
    return {
        "dark": dark,
        "bg": QColor(bg),
        "card": _mix(bg, fg, 0.06 if dark else 0.00),
        "card_alt": _mix(bg, fg, 0.11 if dark else 0.035),
        "border": _mix(bg, fg, 0.18 if dark else 0.12),
        "fg": QColor(fg),
        "sub": _mix(fg, bg, 0.42),
        "accent": QColor(ACCENT_LIGHT if dark else ACCENT),
        "accent_soft": QColor(96, 165, 250, 42 if dark else 28),
    }


def _heart_path(cx, cy, size):
    path = QPainterPath()
    x, y, s = cx, cy, size
    path.moveTo(x, y + s * 0.34)
    path.cubicTo(
        x - s * 0.54, y - s * 0.10,
        x - s * 0.48, y - s * 0.58,
        x, y - s * 0.22
    )
    path.cubicTo(
        x + s * 0.48, y - s * 0.58,
        x + s * 0.54, y - s * 0.10,
        x, y + s * 0.34
    )
    return path


def _ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def _note_colors(pal, idx):
    """按主题生成柔和、协调的便签配色"""
    if pal["dark"]:
        pairs = [
            (QColor(59, 130, 246, 38),  QColor(96, 165, 250, 110), QColor("#E5EDFF")),
            (QColor(236, 72, 153, 34),  QColor(244, 114, 182, 105), QColor("#FFE4F1")),
            (QColor(139, 92, 246, 38),  QColor(167, 139, 250, 110), QColor("#EFE8FF")),
            (QColor(16, 185, 129, 34),  QColor(52, 211, 153, 100),  QColor("#DDFBF2")),
            (QColor(245, 158, 11, 34),  QColor(251, 191, 36, 100),  QColor("#FFF4D6")),
            (QColor(14, 165, 233, 36),  QColor(56, 189, 248, 105),  QColor("#DFF4FF")),
        ]
    else:
        pairs = [
            (QColor(239, 246, 255, 242), QColor(147, 197, 253, 210), QColor("#1E3A5F")),
            (QColor(255, 241, 247, 244), QColor(249, 168, 212, 205), QColor("#5B2444")),
            (QColor(245, 243, 255, 244), QColor(196, 181, 253, 205), QColor("#3E2D68")),
            (QColor(236, 253, 245, 242), QColor(110, 231, 183, 200), QColor("#14523A")),
            (QColor(255, 251, 235, 244), QColor(252, 211, 77, 200),  QColor("#5C4308")),
            (QColor(240, 249, 255, 242), QColor(125, 211, 252, 205), QColor("#164E63")),
        ]
    return pairs[idx % len(pairs)]


#便签贴图缓存
_PILL_CACHE = {}


def _measure_pill(font, text, min_w, max_w, height, pad_x):
    fm = QFontMetrics(font)
    w = max(min_w, min(max_w, fm.horizontalAdvance(text) + pad_x))
    return w, height


def _make_pill_pixmap(text, bg, border, txt, font, card_w, card_h):
    key = (
        text, bg.rgba(), border.rgba(), txt.rgba(),
        font.pointSize(), card_w, card_h
    )
    pix = _PILL_CACHE.get(key)
    if pix is not None:
        return pix

    pad = 8
    shadow_dy = 3
    pw = card_w + pad * 2
    ph = card_h + pad * 2 + shadow_dy

    pix = QPixmap(pw, ph)
    pix.fill(Qt.GlobalColor.transparent)

    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

    card_rect = QRectF(pad, pad, card_w, card_h)

    # 柔和阴影
    p.setOpacity(0.18)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0))
    p.drawRoundedRect(card_rect.translated(0, shadow_dy), 10, 10)

    # 卡片本体
    p.setOpacity(1.0)
    p.setBrush(bg)
    p.setPen(QPen(border, 1))
    p.drawRoundedRect(card_rect, 10, 10)

    # 文字
    p.setFont(font)
    p.setPen(txt)
    p.drawText(card_rect, Qt.AlignmentFlag.AlignCenter, text)
    p.end()

    _PILL_CACHE[key] = pix
    return pix


class HeartPopup(QDialog):
    """现代圆角便签飘窗（保留原接口，方便单独调用）"""

    def __init__(self, text, x=None, y=None):
        super().__init__()
        self._text = str(text)
        self._pal = _palette()
        self._bg, self._border, self._txt = _note_colors(
            self._pal, random.randint(0, 5)
        )
        self._alpha = 0.0
        self._lift = 14.0

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        fm = QFontMetrics(QFont("Microsoft YaHei", 10, QFont.Weight.DemiBold))
        w = max(130, min(250, fm.horizontalAdvance(self._text) + 44))
        self._pad = 12
        self._card_w = w
        self._card_h = 44
        self.setFixedSize(w + self._pad * 2, self._card_h + self._pad * 2 + 10)

        screen = QApplication.primaryScreen().availableGeometry()
        if x is not None and y is not None:
            px = max(screen.left(), min(x - self._pad, screen.right() - self.width()))
            py = max(screen.top(), min(y - self._pad, screen.bottom() - self.height()))
        else:
            px = random.randint(screen.left(), max(screen.left(), screen.right() - self.width()))
            py = random.randint(screen.top(), max(screen.top(), screen.bottom() - self.height()))
        self.move(px, py)

        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._anim = QPropertyAnimation(self, b"fadeT", self)
        self._anim.setDuration(240)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.start()

    @pyqtProperty(float)
    def fadeT(self):
        return self._alpha

    @fadeT.setter
    def fadeT(self, value):
        self._alpha = float(value)
        self._lift = 14.0 * (1.0 - self._alpha)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.close()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pad = self._pad
        rect = QRectF(pad, pad + self._lift, self._card_w, self._card_h)

        p.setOpacity(self._alpha * 0.22)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0))
        p.drawRoundedRect(rect.translated(0, 3), 12, 12)

        p.setOpacity(self._alpha)
        p.setBrush(self._bg)
        p.setPen(QPen(self._border, 1))
        p.drawRoundedRect(rect, 12, 12)

        font = QFont("Microsoft YaHei", 10, QFont.Weight.DemiBold)
        p.setFont(font)
        p.setPen(self._txt)
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._text)
        p.end()


class EggTriggerCard(QDialog):
    """第一阶段触发卡：现代圆角卡片，轻点 5 次进入彩蛋"""

    def __init__(self, parent=None, on_triggered=None):
        super().__init__(parent)
        self._on_triggered = on_triggered
        self._pal = _palette()
        self._clicks = 0
        self._last_click = 0.0
        self._scale = 1.0
        self._finished = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(380, 220)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        self._idle_timer = QTimer(self)
        self._idle_timer.setSingleShot(True)
        self._idle_timer.timeout.connect(self._fade_close)
        self._idle_timer.start(8000)

        self._scale_anim = QPropertyAnimation(self, b"cardScale", self)
        self._scale_anim.setDuration(140)
        self._scale_anim.setEasingCurve(QEasingCurve.Type.OutBack)

    @pyqtProperty(float)
    def cardScale(self):
        return self._scale

    @cardScale.setter
    def cardScale(self, value):
        self._scale = float(value)
        self.update()

    def _pulse(self):
        self._scale_anim.stop()
        self._scale_anim.setStartValue(0.96)
        self._scale_anim.setEndValue(1.0)
        self._scale_anim.start()

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton or self._finished:
            return
        now = time.time()
        if now - self._last_click > 1.0:
            self._clicks = 0
        self._clicks += 1
        self._last_click = now
        self._idle_timer.start(8000)
        self._pulse()
        self.update()

        if self._clicks >= 5:
            self._finished = True
            self._idle_timer.stop()
            QTimer.singleShot(120, self._trigger)

    def _trigger(self):
        try:
            self.close()
        except Exception:
            pass
        if callable(self._on_triggered):
            self._on_triggered()

    def _fade_close(self):
        if not self._finished:
            self._finished = True
            self.close()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        pal = self._pal
        cx, cy = self.width() / 2, self.height() / 2
        w, h = 300 * self._scale, 144 * self._scale
        rect = QRectF(cx - w / 2, cy - h / 2, w, h)

        p.setOpacity(0.20)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0))
        p.drawRoundedRect(rect.translated(0, 6), 24, 24)

        p.setOpacity(1.0)
        p.setBrush(pal["card"])
        p.setPen(QPen(pal["border"], 1))
        p.drawRoundedRect(rect, 24, 24)

        accent_rect = QRectF(rect.left() + 24, rect.top() + 1, rect.width() - 48, 3)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(pal["accent"].red(), pal["accent"].green(), pal["accent"].blue(), 150))
        p.drawRoundedRect(accent_rect, 2, 2)

        font_title = QFont("Microsoft YaHei", 22, QFont.Weight.Black)
        p.setFont(font_title)
        fm = QFontMetrics(font_title)
        pick = "Pick"
        os_txt = "OS"
        total_w = fm.horizontalAdvance(pick) + fm.horizontalAdvance(os_txt)
        start_x = cx - total_w / 2
        baseline_y = rect.top() + 68

        p.setPen(pal["fg"])
        p.drawText(QPointF(start_x, baseline_y), pick)
        p.setPen(pal["accent"])
        p.drawText(QPointF(start_x + fm.horizontalAdvance(pick), baseline_y), os_txt)

        font_sub = QFont("Microsoft YaHei", 9)
        p.setFont(font_sub)
        p.setPen(pal["sub"])
        hint = "轻点 5 次开启彩蛋" if self._clicks == 0 else f"继续轻点（{self._clicks}/5）"
        hint_rect = QRectF(rect.left(), rect.top() + 82, rect.width(), 24)
        p.drawText(hint_rect, Qt.AlignmentFlag.AlignCenter, hint)

        dot_r = 4
        gap = 12
        start_dot_x = cx - (4 * gap) / 2
        dot_y = rect.bottom() - 22
        for i in range(5):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(pal["accent"] if i < self._clicks else pal["border"])
            p.drawEllipse(QPointF(start_dot_x + i * gap, dot_y), dot_r, dot_r)

        p.end()


class HeartEggOverlay(QWidget):
    """全屏透明覆盖层：先爱心 -> 爱心消失同时全屏铺满便签 -> 感谢卡"""

    def __init__(self, parent=None, tips=None, on_finished=None, thank_only=False):
        super().__init__(parent)
        self._tips = list(tips or [])
        self._on_finished = on_finished
        self._thank_only = bool(thank_only)
        self._pal = _palette()
        self._finished = False
        self._closed = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        scr = None
        if parent is not None:
            try:
                win = parent.window()
                scr = win.screen()
            except Exception:
                scr = None
        if scr is None:
            from PyQt6.QtGui import QCursor
            scr = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()

        screen = scr.availableGeometry()
        self.setGeometry(screen)
        self._w = screen.width()
        self._h = screen.height()

        self._heart_font = QFont("Microsoft YaHei", 8, QFont.Weight.DemiBold)
        self._scatter_font = QFont("Microsoft YaHei", 9, QFont.Weight.DemiBold)
        self._heart_items = []
        self._scatter_items = []
        if not self._thank_only:
            self._build_items()

        self._t_start = time.perf_counter()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        self._timer.start()
        self.update()

    def _build_items(self):
        self._build_heart_items()
        self._build_scatter_items()

    def _build_heart_items(self):
        w, h = self._w, self._h
        tips = self._tips or ["PickOS"]

    
        cx = w / 2.0
        cy = h / 2.0
        scale = min(
            (w * 0.68) / 32.0,
            (h * 0.68) / 28.74
        )

        layers = [
            (1.00, 136),
            (0.90, 42),
            (0.78, 34),
            (0.65, 28),
            (0.51, 22),
            (0.36, 16),
            (0.20, 10),
        ]

        raw = []
        color_seed = 0
        for layer_idx, (k, count) in enumerate(layers):
            for j in range(count):
                t = j / max(1, count) * 2.0 * math.pi
                x_param = 16.0 * (math.sin(t) ** 3)
                y_param = (
                    13.0 * math.cos(t)
                    - 5.0 * math.cos(2 * t)
                    - 2.0 * math.cos(3 * t)
                    - math.cos(4 * t)
                )
            
                y_centered = y_param + 2.63

                px = cx + x_param * scale * k
                py = cy - y_centered * scale * k

                px += random.uniform(-3.0, 3.0)
                py += random.uniform(-2.2, 2.2)

                text = tips[(color_seed * 7 + layer_idx * 3 + j) % len(tips)]
                bg, border, txt = _note_colors(self._pal, color_seed)
                color_seed += 1

                pw, ph = _measure_pill(
                    self._heart_font, text,
                    min_w=50, max_w=128, height=26, pad_x=18
                )
                pix = _make_pill_pixmap(text, bg, border, txt, self._heart_font, pw, ph)
                pad = 8

                # px, py 先作为便签中心，再转成卡片左上角
                x = px - pw / 2.0
                y = py - ph / 2.0
                x = max(18, min(x, w - pw - 18))
                y = max(18, min(y, h - ph - 18))

                raw.append({
                    "text": text,
                    "x": x,
                    "y": y,
                    "w": pw,
                    "h": ph,
                    "pix": pix,
                    "pad": pad,
                    "pix_w": pix.width(),
                    "pix_h": pix.height(),
                })

        # 保持层顺序出现：外轮廓先描边，再逐层填充内部
        for idx, item in enumerate(raw):
            item["t0"] = idx * HEART_FORM_SPREAD
            item["form_dur"] = HEART_FORM_DUR
        self._heart_items = raw

    def _build_scatter_items(self):
        w, h = self._w, self._h
        tips = self._tips or ["PickOS"]

        area_scale = (w * h) / (1280.0 * 720.0)
        # 720p 约 300 条，1080p 约 585 条，2K 封顶 640 条
        n_target = int(max(300, min(640, round(260 * area_scale))))

        margin_x, margin_y = 20, 18
        aspect = w / max(1.0, h)
        cols = max(8, int(round(math.sqrt(n_target * aspect))))
        rows = max(5, int(math.ceil(n_target / cols)))

        cell_w = (w - 2 * margin_x) / cols
        cell_h = (h - 2 * margin_y) / rows

        raw = []
        for r in range(rows):
            for c in range(cols):
                # 隔行/隔列轻微错位，避免整整齐齐像表格
                offset_x = 0.0 if (r % 2 == 0) else 0.28
                offset_y = 0.0 if (c % 2 == 0) else 0.22

                rx = (random.uniform(0.10, 0.90) + offset_x) % 1.0
                ry = (random.uniform(0.10, 0.90) + offset_y) % 1.0

                cx = margin_x + (c + rx) * cell_w
                cy = margin_y + (r + ry) * cell_h

                text = random.choice(tips)
                bg, border, txt = _note_colors(self._pal, len(raw))

                pw, ph = _measure_pill(
                    self._scatter_font, text,
                    min_w=56, max_w=168, height=30, pad_x=24
                )
                pix = _make_pill_pixmap(text, bg, border, txt, self._scatter_font, pw, ph)
                pad = 8

                x = cx - pw / 2.0
                y = cy - ph / 2.0
                x = max(margin_x, min(x, w - pw - margin_x))
                y = max(margin_y, min(y, h - ph - margin_y))

                raw.append({
                    "text": text,
                    "x": x,
                    "y": y,
                    "w": pw,
                    "h": ph,
                    "pix": pix,
                    "pad": pad,
                    "pix_w": pix.width(),
                    "pix_h": pix.height(),
                    "vx": random.uniform(-2.4, 2.4),
                    "vy": random.uniform(-1.8, 1.8),
                    "phase": random.uniform(0, math.tau),
                })

        # 打乱出现顺序，让便签全屏随机铺开
        random.shuffle(raw)

        step = SCATTER_SPAN / max(1, len(raw))
        for idx, item in enumerate(raw):
            t0 = SCATTER_START + idx * step
            end_t = random.uniform(SCATTER_END_MIN, SCATTER_END_MAX)
            item["t0"] = t0
            item["dur"] = max(3.0, end_t - t0)
        self._scatter_items = raw

    def _tick(self):
        elapsed = time.perf_counter() - self._t_start
        total = THANK_ONLY_TOTAL if self._thank_only else NORMAL_TOTAL
        if elapsed >= total:
            self._finish()
            return
        self.update()

    def _finish(self):
        if self._closed:
            return
        self._closed = True
        self._finished = True
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        self.close()
        if callable(self._on_finished):
            cb = self._on_finished
            self._on_finished = None
            try:
                cb()
            except Exception as e:
                print(f"彩蛋结束回调异常：{e}")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._finish()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self._finish()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        if self._timer is not None:
            self._timer.stop()
            self._timer = None
        if not self._closed:
            self._closed = True
            if callable(self._on_finished):
                cb = self._on_finished
                self._on_finished = None
                try:
                    cb()
                except Exception:
                    pass
        super().closeEvent(event)

    def _draw_pill(self, p, item, x, y, alpha, scale=1.0):
        if alpha <= 0.01:
            return

        pad = item["pad"]
        cx = x + item["w"] / 2.0
        cy = y + item["h"] / 2.0

        # 卡片在贴图内的中心是 (pad + w/2, pad + h/2)，把它对齐到卡片中心
        target_x = cx - (pad + item["w"] / 2.0) * scale
        target_y = cy - (pad + item["h"] / 2.0) * scale
        target_w = item["pix_w"] * scale
        target_h = item["pix_h"] * scale

        p.setOpacity(alpha)
        p.drawPixmap(
            QRectF(target_x, target_y, target_w, target_h),
            item["pix"],
            QRectF(item["pix"].rect())
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        elapsed = time.perf_counter() - self._t_start
        pal = self._pal

        if not self._thank_only:
            # 1) 散落便签先画（位于爱心下层）
            for item in self._scatter_items:
                age = elapsed - item["t0"]
                if age < 0 or age >= item["dur"]:
                    continue

                fade_in = _ease_out(min(1.0, age / SCATTER_FADE_IN))
                fade_out = _ease_out(
                    max(0.0, min(1.0, (item["dur"] - age) / SCATTER_FADE_OUT))
                )
                alpha = min(fade_in, fade_out)
                if alpha <= 0.01:
                    continue

                scale = 0.88 + 0.12 * fade_in
                t = age
                x = item["x"] + item["vx"] * t + math.sin(t * 1.3 + item["phase"]) * 4.0
                y = item["y"] + item["vy"] * t + math.cos(t * 1.1 + item["phase"]) * 3.0
                self._draw_pill(p, item, x, y, alpha, scale)

            # 2) 爱心便签：1.2s 左右拼成，保持到 2.80s，再 0.55s 淡出
            for item in self._heart_items:
                age = elapsed - item["t0"]
                if age < 0:
                    continue

                form = _ease_out(min(1.0, age / item["form_dur"]))
                if elapsed <= HEART_HOLD_END:
                    fade = 1.0
                else:
                    fade = max(
                        0.0,
                        1.0 - (elapsed - HEART_HOLD_END) / HEART_FADE_DUR
                    )

                alpha = form * fade
                if alpha <= 0.01:
                    continue

                scale = 0.78 + 0.22 * form
                self._draw_pill(p, item, item["x"], item["y"], alpha, scale)

        # 3) 感谢卡
        if self._thank_only:
            card_start = 0.0
            card_hold_end = 3.70
        else:
            card_start = THANK_START
            card_hold_end = THANK_HOLD_END

        card_age = elapsed - card_start
        card_fade_out_end = card_hold_end + THANK_FADE_OUT
        if 0.0 <= card_age and elapsed <= card_fade_out_end:
            if card_age < THANK_FADE_IN:
                a = _ease_out(card_age / THANK_FADE_IN)
            elif elapsed <= card_hold_end:
                a = 1.0
            else:
                a = _ease_out(
                    max(0.0, (card_fade_out_end - elapsed) / THANK_FADE_OUT)
                )

            scale = 0.94 + 0.06 * _ease_out(min(1.0, card_age / 0.45))
            self._paint_thank_card(p, pal, a, scale)

        p.end()

    def _paint_thank_card(self, p, pal, alpha, scale):
        if alpha <= 0.005:
            return

        cx, cy = self._w / 2, self._h / 2
        cw, ch = 520 * scale, 270 * scale
        rect = QRectF(cx - cw / 2, cy - ch / 2, cw, ch)

        # 外阴影
        p.setPen(Qt.PenStyle.NoPen)
        for spread, dy, op in [(10, 10, 0.08), (5, 5, 0.12)]:
            p.setOpacity(alpha * op)
            p.setBrush(QColor(0, 0, 0))
            p.drawRoundedRect(
                rect.adjusted(-spread, -spread + dy, spread, spread + dy),
                26 + spread, 26 + spread
            )

        # 卡片主体
        p.setOpacity(alpha)
        p.setBrush(pal["card"])
        p.setPen(QPen(pal["border"], 1))
        p.drawRoundedRect(rect, 26, 26)

        # 顶部光晕条
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal["accent_soft"])
        top_glow = QRectF(rect.left() + 40, rect.top() + 1, rect.width() - 80, 4)
        p.drawRoundedRect(top_glow, 2, 2)

        # 心形徽章
        heart_cy = rect.top() + 58 * scale
        heart_path = _heart_path(cx, heart_cy, 34 * scale)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(244, 114, 182, 38))
        p.drawEllipse(QPointF(cx, heart_cy), 28 * scale, 28 * scale)
        p.setBrush(QColor("#F472B6"))
        p.drawPath(heart_path)

        # 感谢语
        f1 = QFont("Microsoft YaHei", int(12 * scale), QFont.Weight.DemiBold)
        p.setFont(f1)
        p.setPen(pal["sub"])
        r1 = QRectF(rect.left(), rect.top() + 98 * scale, rect.width(), 26 * scale)
        p.drawText(r1, Qt.AlignmentFlag.AlignCenter, "感谢您的使用")

        # PickOS 主标
        f2 = QFont("Microsoft YaHei", int(24 * scale), QFont.Weight.Black)
        p.setFont(f2)
        fm2 = QFontMetrics(f2)
        pick, os_txt = "Pick", "OS"
        total_w = fm2.horizontalAdvance(pick) + fm2.horizontalAdvance(os_txt)
        sx = cx - total_w / 2
        base_y = rect.top() + 154 * scale
        p.setPen(pal["fg"])
        p.drawText(QPointF(sx, base_y), pick)
        p.setPen(pal["accent"])
        p.drawText(QPointF(sx + fm2.horizontalAdvance(pick), base_y), os_txt)

        # 副标题
        f3 = QFont("Microsoft YaHei", int(10 * scale), QFont.Weight.Medium)
        p.setFont(f3)
        p.setPen(pal["sub"])
        r3 = QRectF(rect.left(), rect.top() + 180 * scale, rect.width(), 28 * scale)
        p.drawText(r3, Qt.AlignmentFlag.AlignCenter, "有你更出色")