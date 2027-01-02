# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""密码校验与密码设置对话框"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QDialog, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt, QTimer)

class PasswordPromptDialog(QDialog):
    """启动时的密码验证对话框（新拟物风格，带大号数字键盘）"""

    def __init__(self, parent=None):
        from app.config import load_config
        from ui.widgets.neu import _NeuButton, _NeuLineEdit, _NeuRoundButton
        super().__init__(parent)
        self.setWindowTitle("🔒 请输入密码")
        self.setFixedSize(1280, 720)
        self.setObjectName("pwdPromptDialog")
        self.setStyleSheet("#pwdPromptDialog{background-color:#e0e5ec;}")
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowCloseButtonHint
        )

        cfg = load_config()
        self.anti_peek = cfg.get("anti_peek_enabled", False)

        # 主布局：左右分栏
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(30)

        #  左半部分输入与操作
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(25)

        title = QLabel("密码验证")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color:#5a6b8c;font-size:36pt;font-weight:700;background:transparent;")
        left_layout.addWidget(title)

        desc = QLabel("PickOS 已启用密码保护\n请输入密码以继续")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color:#8a9bb5;font-size:16pt;background:transparent;")
        left_layout.addWidget(desc)

        left_layout.addStretch(1)

        # 大号输入框
        self.pwd_edit = _NeuLineEdit("请输入密码", password=True)
        self.pwd_edit.setFixedSize(460, 140)
        self.pwd_edit._blur = 10
        self.pwd_edit._distance = 4
        self.pwd_edit._cache = None
        self.pwd_edit.edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pwd_edit.edit.setStyleSheet(
            "QLineEdit{background:transparent;border:none;color:#5a6b8c;"
            "font-size:32pt;font-weight:bold;selection-background-color:#b7c4d8;"
            "selection-color:#ffffff;}"
        )
        self.pwd_edit.edit.returnPressed.connect(self._verify)
        # 防窥关闭时，输入发生变化自动验证
        self.pwd_edit.edit.textChanged.connect(self._on_text_changed)
        left_layout.addWidget(self.pwd_edit, alignment=Qt.AlignmentFlag.AlignCenter)

        # 错误提示
        self.error_label = QLabel("")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.setStyleSheet("color:#d9534f;font-size:16pt;font-weight:bold;background:transparent;")
        left_layout.addWidget(self.error_label)

        # 按钮行（按住查看 + 解锁）
        btn_row = QHBoxLayout()
        btn_row.setSpacing(30)
        btn_row.addStretch()

        # 按住查看（圆角矩形，减小阴影边距）
        self.hold_btn = _NeuButton("查看")
        self.hold_btn.setFixedSize(240, 120)
        self.hold_btn._radius = 24.0     
        self.hold_btn._blur = 10
        self.hold_btn._distance = 4
        self.hold_btn._cache = None
        self.hold_btn._font.setPointSize(18)
        self.hold_btn.mousePressEvent = self._hold_press
        self.hold_btn.mouseReleaseEvent = self._hold_release
        btn_row.addWidget(self.hold_btn)

        # 解锁按钮（圆角矩形，减小阴影边距）
        unlock_btn = _NeuButton("解锁")
        unlock_btn.setFixedSize(240, 120)
        unlock_btn._radius = 24.0
        unlock_btn._blur = 10
        unlock_btn._distance = 4
        unlock_btn._cache = None
        unlock_btn._font.setPointSize(18)
        unlock_btn.clicked.connect(self._verify)
        btn_row.addWidget(unlock_btn)

        btn_row.addStretch()
        left_layout.addLayout(btn_row)

        left_layout.addStretch(1)
        main_layout.addWidget(left_widget, stretch=1)

        # 右半部分大号数字键盘
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        grid = QGridLayout()
        grid.setSpacing(15) 
        grid.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_size = 150
        keys = [
            ('1', 0, 0), ('2', 0, 1), ('3', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('7', 2, 0), ('8', 2, 1), ('9', 2, 2),
            ('0', 3, 0)
        ]

        for text, r, c in keys:
            btn = _NeuRoundButton(text)
            btn.setFixedSize(btn_size, btn_size)
            btn._blur = 8          
            btn._distance = 4      
            btn._cache = None      
            btn._font.setPointSize(28)
            btn.clicked.connect(lambda t=text: self._append_digit(t))
            grid.addWidget(btn, r, c)

        back_btn = _NeuButton("Back")
        back_btn.setFixedSize(btn_size * 2 + 15, btn_size)
        back_btn._radius = 40.0          
        back_btn._blur = 8
        back_btn._distance = 4
        back_btn._cache = None
        back_btn._font.setPointSize(22)
        back_btn.clicked.connect(self._backspace)
        grid.addWidget(back_btn, 3, 1, 1, 2)

        right_layout.addLayout(grid)
        main_layout.addWidget(right_widget, stretch=1)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())
        QTimer.singleShot(100, lambda: self.pwd_edit.edit.setFocus())
        #智能解锁实时检测
        self._smart_timer = None
        self._smart_timer = QTimer(self)
        self._smart_timer.setInterval(1000)   # 1秒检测一次
        self._smart_timer.timeout.connect(self._check_smart_unlock_live)
        self._smart_timer.start()

    def _on_text_changed(self):
        # 防窥模式开启时，不自动验证
        from app.config import load_config
        from core.security import _hash_password
        if self.anti_peek:
            return
            
        cfg = load_config()
        pwd_hash = cfg.get("password_hash", "")
        input_pwd = self.pwd_edit.edit.text()
        if input_pwd and _hash_password(input_pwd) == pwd_hash:
            self.accept()

    def _append_digit(self, digit):
        self.pwd_edit.edit.insert(digit)
        self.pwd_edit.edit.setFocus()

    def _backspace(self):
        self.pwd_edit.edit.backspace()
        self.pwd_edit.edit.setFocus()

    def _hold_press(self, e):
        from ui.widgets.neu import _NeuButton
        if e.button() == Qt.MouseButton.LeftButton:
            self.pwd_edit.edit.setEchoMode(QLineEdit.EchoMode.Normal)
        _NeuButton.mousePressEvent(self.hold_btn, e)

    def _hold_release(self, e):
        from ui.widgets.neu import _NeuButton
        if e.button() == Qt.MouseButton.LeftButton:
            self.pwd_edit.edit.setEchoMode(QLineEdit.EchoMode.Password)
        _NeuButton.mouseReleaseEvent(self.hold_btn, e)

    def _on_force_release(self):
        self.pwd_edit.edit.setEchoMode(QLineEdit.EchoMode.Password)

    def _verify(self):
        from app.config import load_config
        from core.security import _hash_password
        cfg = load_config()
        pwd_hash = cfg.get("password_hash", "")
        input_pwd = self.pwd_edit.edit.text()
        
        if self.anti_peek:
            # 防窥模式：检查是否包含连续的正确密码
            found = False
         
            for i in range(len(input_pwd)):
                for j in range(i + 4, len(input_pwd) + 1):
                    if _hash_password(input_pwd[i:j]) == pwd_hash:
                        found = True
                        break
                if found: 
                    break
            
            if found:
                self.accept()
            else:
                self.error_label.setText("密码错误（或未包含正确密码），请重试")
                self.pwd_edit.edit.clear()
                self.pwd_edit.edit.setFocus()
        else:
            if _hash_password(input_pwd) == pwd_hash:
                self.accept()
            else:
                self.error_label.setText("密码错误，请重试")
                self.pwd_edit.edit.clear()
                self.pwd_edit.edit.setFocus()

    def _check_smart_unlock_live(self):
        """密码框还开着的时候，每秒扫一次有没有插U盘：
        1. 开发者U盘直接最高权限
        2. 已绑定的普通盘智能解锁
一看到就弹提示、自动验证、收工
        """
        from core.security import find_bound_smart_unlock_device, find_developer_usb, show_smart_unlock_toast
        try:
            dev = find_developer_usb()
            is_developer = dev is not None

            if dev is None:
                dev = find_bound_smart_unlock_device()
                is_developer = False

            if dev is None:
                return

            # 立即停止定时器，避免重复触发
            if self._smart_timer is not None:
                self._smart_timer.stop()
                self._smart_timer = None

            show_smart_unlock_toast(dev, is_developer)

            # 自动通过验证
            self.accept()
        except Exception as e:
            print(f"智能解锁实时检测失败：{e}")

    def accept(self):
        if self._smart_timer is not None:
            self._smart_timer.stop()
            self._smart_timer = None
        super().accept()

    def reject(self):
        if self._smart_timer is not None:
            self._smart_timer.stop()
            self._smart_timer = None
        super().reject()

    def closeEvent(self, event):
        # 用户点关闭按钮 / Alt+F4 时也停掉
        if self._smart_timer is not None:
            self._smart_timer.stop()
            self._smart_timer = None
        super().closeEvent(event)

# 密码设置对话框

class PasswordSettingsDialog(QDialog):
    """密码设置：开启/关闭会联动密码与防窥模式（新拟物风格）"""

    def __init__(self, parent=None):
        from app.config import load_config
        from ui.widgets.neu import _NeuButton, _NeuHintCard, _NeuSwitch
        super().__init__(parent)
        self.setWindowTitle("🔒 密码设置")
        self.setFixedSize(650, 700)                     
        self.setObjectName("passwordDialog")
        self.setStyleSheet("#passwordDialog{background-color:#e0e5ec;}")

        cfg = load_config()
        self._pwd_enabled = bool(cfg.get("password_enabled", False))
        self._anti_peek_enabled = bool(cfg.get("anti_peek_enabled", False))
        self._pwd_hash = cfg.get("password_hash", "")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 28, 40, 28)
        layout.setSpacing(10)                            

        # 标题
        title = QLabel("密码设置")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "color:#5a6b8c;font-size:24pt;font-weight:700;background:transparent;"
        )
        layout.addWidget(title)

        #  第一行启用密码保护
        row1 = QHBoxLayout()
        lbl1 = QLabel("启用密码保护")
        lbl1.setStyleSheet(
            "color:#5a6b8c;font-size:15pt;font-weight:600;background:transparent;"
        )
        self.pwd_switch = _NeuSwitch(self._pwd_enabled)
        self.pwd_switch.toggled.connect(self._on_pwd_switch)
        row1.addWidget(lbl1, stretch=1)
        row1.addWidget(self.pwd_switch)
        layout.addLayout(row1)

        hint1 = _NeuHintCard(
            "开启后，每次启动程序都需要输入密码才能进入。\n"
            "关闭会清除已保存的密码，下次开启需重新设置。"
        )
        layout.addWidget(hint1)

        #  第二行启用防窥模式
        row2 = QHBoxLayout()
        lbl2 = QLabel("启用防窥模式")
        lbl2.setStyleSheet(
            "color:#5a6b8c;font-size:15pt;font-weight:600;background:transparent;"
        )
        self.anti_peek_switch = _NeuSwitch(self._anti_peek_enabled)
        self.anti_peek_switch.toggled.connect(self._on_anti_peek_switch)
        row2.addWidget(lbl2, stretch=1)
        row2.addWidget(self.anti_peek_switch)
        layout.addLayout(row2)

        hint2 = _NeuHintCard(
            "开启后，密码输入中可混入无关字符，\n"
            "只要包含连续正确密码即可解锁（需手动提交）。\n"
            "关闭密码保护时会自动关闭此模式。"
        )
        layout.addWidget(hint2)

        layout.addStretch(1)

        #三个等宽按钮，关闭贴最右
        row3 = QHBoxLayout()
        row3.setSpacing(20)
        row3.addStretch()

        BTN_W = 180          
        BTN_H = 110

        self.change_pwd_btn = _NeuButton("更改密码")
        self.change_pwd_btn.setFixedSize(BTN_W, BTN_H)
        self.change_pwd_btn._radius = 20.0
        self.change_pwd_btn._blur = 10
        self.change_pwd_btn._distance = 4
        self.change_pwd_btn._cache = None
        self.change_pwd_btn._font.setPointSize(16)
        self.change_pwd_btn.clicked.connect(self._on_change_pwd)
        row3.addWidget(self.change_pwd_btn)

        self.smart_unlock_btn = _NeuButton("智能解锁")
        self.smart_unlock_btn.setFixedSize(BTN_W, BTN_H)
        self.smart_unlock_btn._radius = 20.0
        self.smart_unlock_btn._blur = 10
        self.smart_unlock_btn._distance = 4
        self.smart_unlock_btn._cache = None
        self.smart_unlock_btn._font.setPointSize(16)
        self.smart_unlock_btn.clicked.connect(self._on_smart_unlock)
        row3.addWidget(self.smart_unlock_btn)

        # 中间 stretch 把关闭推到最右
        row3.addStretch()

        close_btn = _NeuButton("关闭")
        close_btn.setFixedSize(BTN_W, BTN_H)
        close_btn._radius = 20.0
        close_btn._blur = 10
        close_btn._distance = 4
        close_btn._cache = None
        close_btn._font.setPointSize(16)
        close_btn.clicked.connect(self.accept)
        row3.addWidget(close_btn)

        layout.addLayout(row3)
        layout.addStretch(1)

        

    #开关联动
    def _on_pwd_switch(self, checked):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from ui.dialogs.security import _ChangePasswordDialog
        if checked:
            # 直接跳设置密码界面
            if not self._pwd_hash:
                dlg = _ChangePasswordDialog(self)
                if dlg.exec() != QDialog.DialogCode.Accepted:
                    self.pwd_switch.setChecked(False)
                    return
                cfg = load_config()
                self._pwd_hash = cfg.get("password_hash", "")
                if not self._pwd_hash:
                    self.pwd_switch.setChecked(False)
                    return
            self._pwd_enabled = True
            cfg = load_config()
            cfg["password_enabled"] = True
            save_config(cfg)
            show_toast(self, "密码保护已开启", "success")
        else:
            # 关闭：清空密码 + 自动关防窥 + 清除已保存的U盘智能解锁数据
            from core.security import clear_saved_usb_data

            self._pwd_enabled = False
            self._pwd_hash = ""
            cfg = load_config()
            cfg["password_enabled"] = False
            cfg["password_hash"] = ""
            cfg["anti_peek_enabled"] = False
            clear_saved_usb_data(cfg)
            save_config(cfg)

            if hasattr(self, "anti_peek_switch"):
                self.anti_peek_switch.setChecked(False)
            self._anti_peek_enabled = False
            show_toast(self, "密码保护已关闭，密码与保存的U盘解锁数据已清除", "success")

    def _on_anti_peek_switch(self, checked):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        if checked and not self._pwd_hash:
            show_toast(self, "请先设置密码", "warning")
            self.anti_peek_switch.setChecked(False)
            return
        self._anti_peek_enabled = checked
        cfg = load_config()
        cfg["anti_peek_enabled"] = checked
        save_config(cfg)
        show_toast(self, "防窥模式已" + ("开启" if checked else "关闭"), "success")

    def _on_change_pwd(self):
        from app.config import load_config, save_config
        from ui.dialogs.security import _ChangePasswordDialog
        dlg = _ChangePasswordDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            cfg = load_config()
            self._pwd_hash = cfg.get("password_hash", "")
            if not self._pwd_enabled:
                self._pwd_enabled = True
                self.pwd_switch.setChecked(True)
                cfg["password_enabled"] = True
                save_config(cfg)

    def _on_smart_unlock(self):
        # 智能解锁依赖密码保护，若尚未设置密码则提示
        from ui.notifications import show_toast
        from ui.dialogs.security import _SmartUnlockDialog
        if not self._pwd_hash:
            show_toast(self, "请先启用密码保护并设置密码", "warning")
            return
        dlg = _SmartUnlockDialog(self)
        dlg.exec()
