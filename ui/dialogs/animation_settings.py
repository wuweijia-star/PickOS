# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""动画与粒子参数设置对话框"""
from PyQt6.QtWidgets import (
    QApplication, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QDialog, QFrame, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)
from qfluentwidgets import (
    SwitchButton
)


#设置页面

class AnimationSettingsDialog(QDialog):
    """动画设置：开机动画 + 进度条动画（合并成一个大按钮入口）"""

    def __init__(self, parent=None):
        from app.config import load_config
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("🎬 动画设置")
        self.setFixedSize(500, 380)
        self.setStyleSheet(DIALOG_STYLE)

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 22, 25, 22)
        layout.setSpacing(14)

        # 标题
        title = QLabel("🎬 动画设置")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        desc = QLabel("控制系统启动动画与进度条动画的开关。")
        desc.setStyleSheet("color: #A0A0B0; font-size: 13px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # 分割线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background: #2A2A3A; max-height: 1px; border: none;")
        layout.addWidget(line)

        cfg = load_config()

        # 开机动画
        row1 = QHBoxLayout()
        info1 = QVBoxLayout()
        info1.setSpacing(2)
        label1 = QLabel("开机动画")
        label1.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub1 = QLabel("程序启动时是否播放 PickOS 开机动画（重启后生效）")
        sub1.setStyleSheet("color: #808090; font-size: 12px;")
        sub1.setWordWrap(True)
        info1.addWidget(label1)
        info1.addWidget(sub1)
        row1.addLayout(info1, stretch=1)

        self.boot_switch = SwitchButton(self)
        self.boot_switch.setChecked(cfg.get("show_boot_animation", True))
        row1.addWidget(self.boot_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row1)

        # 进度条动画 
        row2 = QHBoxLayout()
        info2 = QVBoxLayout()
        info2.setSpacing(2)
        label2 = QLabel("进度条动画")
        label2.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub2 = QLabel("切换到页面时，进度条与圆环从 0 缓动到当前值")
        sub2.setStyleSheet("color: #808090; font-size: 12px;")
        sub2.setWordWrap(True)
        info2.addWidget(label2)
        info2.addWidget(sub2)
        row2.addLayout(info2, stretch=1)

        self.progress_anim_switch = SwitchButton(self)
        self.progress_anim_switch.setChecked(cfg.get("enable_progress_animation", True))
        row2.addWidget(self.progress_anim_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row2)

        # 导航栏切换动画
        row3 = QHBoxLayout()
        info3 = QVBoxLayout()
        info3.setSpacing(2)
        label3 = QLabel("导航栏切换动画")
        label3.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub3 = QLabel("点击左侧导航按钮时，图标弹动；切换到设置时齿轮额外旋转")
        sub3.setStyleSheet("color: #808090; font-size: 12px;")
        sub3.setWordWrap(True)
        info3.addWidget(label3)
        info3.addWidget(sub3)
        row3.addLayout(info3, stretch=1)

        self.nav_anim_switch = SwitchButton(self)
        self.nav_anim_switch.setChecked(cfg.get("enable_nav_animation", True))
        row3.addWidget(self.nav_anim_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row3)

        layout.addStretch()

        #  底部按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedWidth(110)
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("确定")
        ok_btn.setFixedWidth(110)
        ok_btn.clicked.connect(self._on_ok)
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def _on_ok(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["show_boot_animation"] = self.boot_switch.isChecked()
        cfg["enable_progress_animation"] = self.progress_anim_switch.isChecked()
        cfg["enable_nav_animation"] = self.nav_anim_switch.isChecked()
        save_config(cfg)

        if self.parent() is not None:
            show_toast(self.parent(), "动画设置已保存", "success")
        self.accept()

#粒子效果设置对话框
class ParticleSettingsDialog(QDialog):
    """粒子效果设置：窗口关闭粒子 + 鼠标点击粒子"""

    def __init__(self, parent=None):
        from app.config import load_config
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("✨ 粒子效果设置")
        self.setFixedSize(500, 400)
        self.setStyleSheet(DIALOG_STYLE)

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 22, 25, 22)
        layout.setSpacing(14)

        #  标题 
        title = QLabel("✨ 粒子效果")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        desc = QLabel("控制系统内各处粒子动画的开关，关闭后对应粒子效果将不再播放。")
        desc.setStyleSheet("color: #A0A0B0; font-size: 13px;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # 分割线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background: #2A2A3A; max-height: 1px; border: none;")
        layout.addWidget(line)

        # 窗口关闭粒子
        cfg = load_config()

        row1 = QHBoxLayout()
        info1 = QVBoxLayout()
        info1.setSpacing(2)
        label1 = QLabel("窗口关闭粒子效果")
        label1.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub1 = QLabel("弹窗、主窗口关闭、最小化、悬浮窗双击时，播放粒子散开效果")
        sub1.setStyleSheet("color: #808090; font-size: 12px;")
        sub1.setWordWrap(True)
        info1.addWidget(label1)
        info1.addWidget(sub1)
        row1.addLayout(info1, stretch=1)

        self.close_particle_switch = SwitchButton(self)
        self.close_particle_switch.setChecked(cfg.get("enable_particle_effect", True))
        row1.addWidget(self.close_particle_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row1)

        # 鼠标点击粒子
        row2 = QHBoxLayout()
        info2 = QVBoxLayout()
        info2.setSpacing(2)
        label2 = QLabel("鼠标点击粒子效果")
        label2.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub2 = QLabel("鼠标左键点击任意位置时，在点击处溅射小粒子")
        sub2.setStyleSheet("color: #808090; font-size: 12px;")
        sub2.setWordWrap(True)
        info2.addWidget(label2)
        info2.addWidget(sub2)
        row2.addLayout(info2, stretch=1)

        self.click_particle_switch = SwitchButton(self)
        self.click_particle_switch.setChecked(cfg.get("enable_click_particle_effect", True))
        row2.addWidget(self.click_particle_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row2)

        #拖动拖尾粒子
        row3 = QHBoxLayout()
        info3 = QVBoxLayout()
        info3.setSpacing(2)
        label3 = QLabel("鼠标拖动粒子效果")
        label3.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub3 = QLabel("按住鼠标左键拖动时，在光标路径上拖出粒子尾迹")
        sub3.setStyleSheet("color: #808090; font-size: 12px;")
        sub3.setWordWrap(True)
        info3.addWidget(label3)
        info3.addWidget(sub3)
        row3.addLayout(info3, stretch=1)

        self.drag_particle_switch = SwitchButton(self)
        self.drag_particle_switch.setChecked(cfg.get("enable_drag_particle_effect", True))
        row3.addWidget(self.drag_particle_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row3)

        #鼠标滚动粒子
        row4 = QHBoxLayout()
        info4 = QVBoxLayout()
        info4.setSpacing(2)
        label4 = QLabel("鼠标滚轮粒子效果")
        label4.setStyleSheet("color: {_c['fg']}; font-size: 15px; font-weight: 600;")
        sub4 = QLabel("鼠标滚轮滚动时，在光标位置溅射向上飘的粒子")
        sub4.setStyleSheet("color: #808090; font-size: 12px;")
        sub4.setWordWrap(True)
        info4.addWidget(label4)
        info4.addWidget(sub4)
        row4.addLayout(info4, stretch=1)

        self.scroll_particle_switch = SwitchButton(self)
        self.scroll_particle_switch.setChecked(cfg.get("enable_scroll_particle_effect", True))
        row4.addWidget(self.scroll_particle_switch, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(row4)

        layout.addStretch()

        #  底部按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedWidth(110)
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("确定")
        ok_btn.setFixedWidth(110)
        ok_btn.clicked.connect(self._on_ok)
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def _on_ok(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["enable_particle_effect"] = self.close_particle_switch.isChecked()
        cfg["enable_click_particle_effect"] = self.click_particle_switch.isChecked()
        cfg["enable_drag_particle_effect"] = self.drag_particle_switch.isChecked()
        cfg["enable_scroll_particle_effect"] = self.scroll_particle_switch.isChecked()  
        save_config(cfg)

        if self.parent() is not None:
            show_toast(self.parent(), "粒子效果设置已保存", "success")
        self.accept()
