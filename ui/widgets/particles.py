# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""粒子背景、点击/拖拽/滚动粒子与事件过滤器"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QDialog,
)
from PyQt6.QtGui import (QColor, QPainter)
from PyQt6.QtCore import (Qt, QTimer, QPoint, QRect, QPointF, 
                          QObject, QEvent)
import math
import random
import time


# 弹窗关闭粒子效果
class ParticleOverlay(QWidget):
    """弹窗一关，粒子炸开——全屏透明覆盖层，看着就爽"""

    _active = []          # 当前存活的叠加层实例
    _MAX_ACTIVE = 6       # 同时最多保留的粒子层数

    def __init__(self, center_x, center_y, width, height):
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

        try:
            screen = QApplication.primaryScreen().geometry()
        except Exception:
            screen = QRect(0, 0, 1280, 720)
        self.setGeometry(screen)

        # 粒子数量取决于弹窗面积
        area = max(1, int(width) * int(height))
        if area < 6000:
            # 很小的窗口少放一些，看起来自然
            num_particles = max(60, min(140, area // 25))
        else:
            num_particles = max(220, min(650, area // 200))

        self.particles = []
        for _ in range(num_particles):
            px = center_x + random.uniform(-width / 2.0, width / 2.0)
            py = center_y + random.uniform(-height / 2.0, height / 2.0)

            # 以弹窗中心为基准
            dx = px - center_x
            dy = py - center_y
            base_angle = math.atan2(dy, dx) if (dx or dy) else random.uniform(0, 2 * math.pi)
            angle = base_angle + random.uniform(-0.55, 0.55)

            speed = random.uniform(3.0, 10.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(0.5, 2.5)

            size = random.uniform(1.8, 5.5)
            # 寿命略短一些，避免屏幕长时间残留，同时视觉上更"炸开"
            max_life = random.randint(34, 68)

            # 蓝紫渐变，呼应主题色
            r = random.randint(90, 180)
            g = random.randint(150, 220)
            b = random.randint(220, 255)
            color = QColor(r, g, b)

            self.particles.append({
                "x": px, "y": py,
                "vx": vx, "vy": vy,
                "size": size,
                "life": max_life, "max_life": max_life,
                "color": color,
            })

        self._timer = QTimer(self)
        self._timer.setInterval(20)
        self._timer.timeout.connect(self._step)
        self._timer.start()

        # 限制同时存活数量，防止叠加层堆积
        ParticleOverlay._active.append(self)
        while len(ParticleOverlay._active) > ParticleOverlay._MAX_ACTIVE:
            old = ParticleOverlay._active.pop(0)
            try:
                old._timer.stop()
                old.close()
            except Exception:
                pass

    def _step(self):
        any_alive = False
        for p in self.particles:
            if p["life"] > 0:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.20        # 重力
                p["vx"] *= 0.978       # 空气阻力
                p["vy"] *= 0.985
                p["life"] -= 1
                if p["life"] > 0:
                    any_alive = True
        self.update()
        if not any_alive:
            self._finish()

    def _finish(self):
        try:
            self._timer.stop()
        except Exception:
            pass
        try:
            if self in ParticleOverlay._active:
                ParticleOverlay._active.remove(self)
        except Exception:
            pass
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            if p["life"] <= 0:
                continue
            ratio = p["life"] / p["max_life"]
            c = QColor(p["color"])
            c.setAlpha(int(230 * ratio))
            painter.setBrush(c)
            s = p["size"] * (0.35 + 0.65 * ratio)
            painter.drawEllipse(QPointF(p["x"], p["y"]), s, s)
class ClickParticleOverlay(QWidget):
    """轻量点击粒子：在鼠标点击位置溅射一圈小点"""

    _active = []
    _MAX_ACTIVE = 5          # 同时最多 5 个（点击频繁时自动清旧的）
    _MIN_INTERVAL = 0.045    # 最小间隔秒数，避免连点堆爆

    _last_spawn_ts = 0.0

    def __init__(self, center_x, center_y):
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

      
        try:
            screen = QApplication.primaryScreen().geometry()
        except Exception:
            screen = QRect(0, 0, 1280, 720)
        self.setGeometry(screen)

        # 点击粒子的数量少、寿命短、尺寸小，看起来轻快
        num = random.randint(10, 18)
        self.particles = []
        for _ in range(num):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1.6, 5.2)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(0.4, 1.6)   # 整体略微向上

            size = random.uniform(1.5, 3.6)
            max_life = random.randint(20, 36)

            r = random.randint(110, 190)
            g = random.randint(170, 225)
            b = random.randint(230, 255)
            color = QColor(r, g, b)

            self.particles.append({
                "x": float(center_x), "y": float(center_y),
                "vx": vx, "vy": vy,
                "size": size,
                "life": max_life, "max_life": max_life,
                "color": color,
            })

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)
        self._timer.start()

        ClickParticleOverlay._active.append(self)
        while len(ClickParticleOverlay._active) > ClickParticleOverlay._MAX_ACTIVE:
            old = ClickParticleOverlay._active.pop(0)
            try:
                old._timer.stop()
                old.close()
            except Exception:
                pass

    def _step(self):
        any_alive = False
        for p in self.particles:
            if p["life"] > 0:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.16
                p["vx"] *= 0.97
                p["vy"] *= 0.98
                p["life"] -= 1
                if p["life"] > 0:
                    any_alive = True
        self.update()
        if not any_alive:
            self._finish()

    def _finish(self):
        try:
            self._timer.stop()
        except Exception:
            pass
        try:
            if self in ClickParticleOverlay._active:
                ClickParticleOverlay._active.remove(self)
        except Exception:
            pass
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            if p["life"] <= 0:
                continue
            ratio = p["life"] / p["max_life"]
            c = QColor(p["color"])
            c.setAlpha(int(220 * ratio))
            painter.setBrush(c)
            s = p["size"] * (0.4 + 0.6 * ratio)
            painter.drawEllipse(QPointF(p["x"], p["y"]), s, s)
class DragParticleOverlay(QWidget):
    """拖哪跟哪的粒子尾迹，全局单例，一路火花带闪电"""

    _instance = None
    _MAX_PARTICLES = 1800       # 池子上限，超出时裁剪最旧的
    _MAX_IDLE_FRAMES = 40      # 无粒子存活后再空闲这么多帧就关闭自己

    def __init__(self):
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

        try:
            screen = QApplication.primaryScreen().geometry()
        except Exception:
            screen = QRect(0, 0, 1280, 720)
        self.setGeometry(screen)

        self.particles = []
        self._idle_frames = 0

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)
        self._timer.start()

    # 单例入口
    @classmethod
    def get_instance(cls):
        if cls._instance is None or not cls._instance.isVisible():
            try:
                if cls._instance is not None:
                    cls._instance.close()
            except Exception:
                pass
            cls._instance = DragParticleOverlay()
            cls._instance.show()
            cls._instance.raise_()
        return cls._instance

  
    def add_point(self, x, y):
        self._idle_frames = 0
        # 增加尾迹粒子
        num = random.randint(10, 16)
        for _ in range(num):
            # 让粒子稍微围绕路径散开一点
            offset_x = random.uniform(-4.0, 4.0)
            offset_y = random.uniform(-4.0, 4.0)

            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2.4)   # 加一点点扩散
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed + random.uniform(0.15, 0.9)

            size = random.uniform(1.8, 4.2)    # 让粒子更大
            max_life = random.randint(22, 42)  # 停留跟就时间

    
            # 额外加入亮白色高光粒子
            if random.random() < 0.18:
                r, g, b = 230, 240, 255
            else:
                r = random.randint(140, 210)
                g = random.randint(180, 230)
                b = random.randint(240, 255)
            color = QColor(r, g, b)

            self.particles.append({
                "x": float(x) + offset_x,
                "y": float(y) + offset_y,
                "vx": vx, "vy": vy,
                "size": size,
                "life": max_life, "max_life": max_life,
                "color": color,
            })

        if len(self.particles) > self._MAX_PARTICLES:
            self.particles = self.particles[-self._MAX_PARTICLES:]

    #  逐帧推进
    def _step(self):
        any_alive = False
        for p in self.particles:
            if p["life"] > 0:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.07
                p["vx"] *= 0.96
                p["vy"] *= 0.975
                p["life"] -= 1
                if p["life"] > 0:
                    any_alive = True

        self.update()

        if any_alive:
            self._idle_frames = 0
        else:
            self._idle_frames += 1
            if self._idle_frames > self._MAX_IDLE_FRAMES:
                self._finish()

    def _finish(self):
        try:
            self._timer.stop()
        except Exception:
            pass
        DragParticleOverlay._instance = None
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            if p["life"] <= 0:
                continue
            ratio = p["life"] / p["max_life"]
            c = QColor(p["color"])
            c.setAlpha(int(200 * ratio))
            painter.setBrush(c)
            s = p["size"] * (0.3 + 0.7 * ratio)
            painter.drawEllipse(QPointF(p["x"], p["y"]), s, s)
def _spawn_drag_particles(global_x, global_y):
    """在拖动经过的坐标处追加拖尾粒子"""
    from app.config import load_config
    try:
        if not load_config().get("enable_drag_particle_effect", True):
            return
        overlay = DragParticleOverlay.get_instance()
        overlay.add_point(global_x, global_y)
    except Exception as e:
        print(f"拖动粒子异常: {e}")
def _spawn_click_particles(global_x, global_y):
    """点击位置溅一圈粒子，带间隔保护防止连点把屏幕怼爆"""
    from app.config import load_config
    try:
        if not load_config().get("enable_click_particle_effect", True):
            return
        now = time.time()
        if now - ClickParticleOverlay._last_spawn_ts < ClickParticleOverlay._MIN_INTERVAL:
            return
        ClickParticleOverlay._last_spawn_ts = now

        overlay = ClickParticleOverlay(global_x, global_y)
        overlay.show()
    except Exception as e:
        print(f"点击粒子异常: {e}")
class ScrollParticleOverlay(QWidget):
    """滚动粒子：鼠标滚轮滚动时，在光标位置溅射一圈偏向上的小粒子"""

    _active = []
    _MAX_ACTIVE = 6
    _MIN_INTERVAL = 0.035      # 滚动间隔保护
    _last_spawn_ts = 0.0

    def __init__(self, center_x, center_y):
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

        try:
            screen = QApplication.primaryScreen().geometry()
        except Exception:
            screen = QRect(0, 0, 1280, 720)
        self.setGeometry(screen)

        # 数量少、寿命短、向上飘
        num = random.randint(6, 12)
        self.particles = []
        for _ in range(num):
            # 方向偏上：-90° 左右散布
            base_angle = -math.pi / 2.0 + random.uniform(-0.9, 0.9)
            speed = random.uniform(1.2, 3.5)
            vx = math.cos(base_angle) * speed
            vy = math.sin(base_angle) * speed

            size = random.uniform(1.4, 3.0)
            max_life = random.randint(18, 32)

            # 色调偏亮青蓝
            r = random.randint(120, 190)
            g = random.randint(180, 225)
            b = random.randint(235, 255)
            color = QColor(r, g, b)

            self.particles.append({
                "x": float(center_x), "y": float(center_y),
                "vx": vx, "vy": vy,
                "size": size,
                "life": max_life, "max_life": max_life,
                "color": color,
            })

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)
        self._timer.start()

        ScrollParticleOverlay._active.append(self)
        while len(ScrollParticleOverlay._active) > ScrollParticleOverlay._MAX_ACTIVE:
            old = ScrollParticleOverlay._active.pop(0)
            try:
                old._timer.stop()
                old.close()
            except Exception:
                pass

    def _step(self):
        any_alive = False
        for p in self.particles:
            if p["life"] > 0:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.10        # 轻微重力
                p["vx"] *= 0.97
                p["vy"] *= 0.98
                p["life"] -= 1
                if p["life"] > 0:
                    any_alive = True
        self.update()
        if not any_alive:
            self._finish()

    def _finish(self):
        try:
            self._timer.stop()
        except Exception:
            pass
        try:
            if self in ScrollParticleOverlay._active:
                ScrollParticleOverlay._active.remove(self)
        except Exception:
            pass
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            if p["life"] <= 0:
                continue
            ratio = p["life"] / p["max_life"]
            c = QColor(p["color"])
            c.setAlpha(int(210 * ratio))
            painter.setBrush(c)
            s = p["size"] * (0.35 + 0.65 * ratio)
            painter.drawEllipse(QPointF(p["x"], p["y"]), s, s)
def _spawn_scroll_particles(global_x, global_y):
    """在鼠标滚轮滚动位置溅射一次轻量粒子（带间隔保护）"""
    from app.config import load_config
    try:
        if not load_config().get("enable_scroll_particle_effect", True):
            return
        now = time.time()
        if now - ScrollParticleOverlay._last_spawn_ts < ScrollParticleOverlay._MIN_INTERVAL:
            return
        ScrollParticleOverlay._last_spawn_ts = now

        overlay = ScrollParticleOverlay(global_x, global_y)
        overlay.show()
    except Exception as e:
        print(f"滚动粒子异常: {e}")
def _spawn_close_particles(widget):
    """在 widget 当前屏幕上位置播放一次粒子散开效果"""
    from app.config import load_config
    try:
        if not load_config().get("enable_particle_effect", True):
            return
        if widget is None:
            return
        rect = widget.geometry()
        if rect.width() <= 0 or rect.height() <= 0:
            return
        try:
            global_tl = widget.mapToGlobal(QPoint(0, 0))
        except Exception:
            return
        cx = global_tl.x() + rect.width() / 2.0
        cy = global_tl.y() + rect.height() / 2.0
        overlay = ParticleOverlay(cx, cy, rect.width(), rect.height())
        overlay.show()
    except Exception as e:
        print(f"粒子效果异常: {e}")
class ParticleEventFilter(QObject):
    """全局事件过滤器，五感俱全：
弹窗一关，粒子腾起
左键按下，点击粒子
按住拖动，拖尾粒子
滚轮一转，滚动粒子
全程只读事件不拦截，对悬浮窗、滚动条、窗口拖动零干扰。
    """

    #   开机动画阶段所有粒子触发都被屏蔽
    _app_ready = False

    
    _mouse_pressed = False
    _last_drag_pos = None
    _last_drag_ts = 0.0
    _DRAG_MIN_DIST_SQ = 9.0       # 3px 平方
    _DRAG_MIN_INTERVAL = 0.011     # ~90Hz 采样上限

    def eventFilter(self, obj, event):
        # 应用还没就绪不触发任何粒子
        if not ParticleEventFilter._app_ready:
            return False
        
        try:
            et = event.type()

            #  弹窗隐藏
            if isinstance(obj, QDialog):
                if et == QEvent.Type.Hide:
                    if not getattr(obj, "_particle_hide_emitted", False):
                        obj._particle_hide_emitted = True
                        _spawn_close_particles(obj)
                elif et == QEvent.Type.Show:
                    obj._particle_hide_emitted = False

            #  鼠标事件 
            if et == QEvent.Type.MouseButtonPress:
                try:
                    if hasattr(event, "button") and event.button() == Qt.MouseButton.LeftButton:
                        gp = event.globalPosition().toPoint()
                        ParticleEventFilter._mouse_pressed = True
                        ParticleEventFilter._last_drag_pos = gp
                        ParticleEventFilter._last_drag_ts = time.time()
                        # 点击粒子
                        _spawn_click_particles(gp.x(), gp.y())
                except Exception:
                    pass

            elif et == QEvent.Type.MouseButtonRelease:
                try:
                    if hasattr(event, "button") and event.button() == Qt.MouseButton.LeftButton:
                        ParticleEventFilter._mouse_pressed = False
                        ParticleEventFilter._last_drag_pos = None
                except Exception:
                    pass

            elif et == QEvent.Type.MouseMove:
                if ParticleEventFilter._mouse_pressed:
                    try:
                        
                        btns = getattr(event, "buttons", None)
                        if btns is not None and callable(btns):
                            if not (btns() & Qt.MouseButton.LeftButton):
                                ParticleEventFilter._mouse_pressed = False
                                ParticleEventFilter._last_drag_pos = None
                                return False

                        gp = event.globalPosition().toPoint()
                        last = ParticleEventFilter._last_drag_pos
                        now = time.time()

                        if last is None:
                            ParticleEventFilter._last_drag_pos = gp
                            ParticleEventFilter._last_drag_ts = now
                        else:
                            dx = gp.x() - last.x()
                            dy = gp.y() - last.y()
                            dist_sq = dx * dx + dy * dy
                            if (dist_sq >= ParticleEventFilter._DRAG_MIN_DIST_SQ
                                    and now - ParticleEventFilter._last_drag_ts >= ParticleEventFilter._DRAG_MIN_INTERVAL):
                                _spawn_drag_particles(gp.x(), gp.y())
                                ParticleEventFilter._last_drag_pos = gp
                                ParticleEventFilter._last_drag_ts = now
                    except Exception:
                        pass

            # 鼠标滚轮粒子
            elif et == QEvent.Type.Wheel:
                try:
                    gp = event.globalPosition().toPoint()
                    _spawn_scroll_particles(gp.x(), gp.y())
                except Exception:
                    pass

        except Exception:
            pass

        
        return False
