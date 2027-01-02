# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""修改密码与智能解锁设置对话框"""
from PyQt6.QtWidgets import (
    QApplication, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QMessageBox,
    QDialog, QVBoxLayout, QHBoxLayout,
    QInputDialog,
)
from PyQt6.QtCore import (Qt, QTimer)

class _ChangePasswordDialog(QDialog):
    def __init__(self, parent=None):
        from ui.widgets.neu import _NeuButton, _NeuLineEdit, _NeuTipCard
        super().__init__(parent)
        self.setWindowTitle("更改密码")
        self.setFixedSize(650, 700)
        self.setObjectName("changePwdDialog")
        self.setStyleSheet("#changePwdDialog{background-color:#e0e5ec;}")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        #标题 
        lbl_title = QLabel("设置新密码")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet(
            "color:#5a6b8c;font-size:18pt;font-weight:700;background:transparent;"
        )
        layout.addWidget(lbl_title)

        
        tip = _NeuTipCard(
            "使用 4 位以上密码，可用数字或字母组合\n密码以哈希值加密储存，忘记无法找回！",
            font_size=11,
        )
        tip.setFixedSize(495, 110)
        layout.addWidget(tip, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addSpacing(10)

        # 加大字号
        _PWD_STYLE = (
            "QLineEdit{background:transparent;border:none;color:#5a6b8c;"
            "font-size:20pt;font-weight:600;"
            "selection-background-color:#b7c4d8;selection-color:#ffffff;}"
        )

        self.new_pwd = _NeuLineEdit("新密码（至少 4 位）", password=True)
        self.new_pwd.setFixedSize(520, 130)
        self.new_pwd._blur = 10
        self.new_pwd._distance = 4
        self.new_pwd._cache = None
        self.new_pwd.edit.setStyleSheet(_PWD_STYLE)
        layout.addWidget(self.new_pwd, alignment=Qt.AlignmentFlag.AlignCenter)

        self.confirm_pwd = _NeuLineEdit("确认新密码", password=True)
        self.confirm_pwd.setFixedSize(520, 130)
        self.confirm_pwd._blur = 10
        self.confirm_pwd._distance = 4
        self.confirm_pwd._cache = None
        self.confirm_pwd.edit.setStyleSheet(_PWD_STYLE)
        layout.addWidget(self.confirm_pwd, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()

       
        row = QHBoxLayout()
        row.setSpacing(20)
        row.addStretch()

        BTN_W = 170
        BTN_H = 110

        self.hold_btn = _NeuButton("查看")
        self.hold_btn.setFixedSize(BTN_W, BTN_H)
        self.hold_btn._radius = 20.0
        self.hold_btn._blur = 10
        self.hold_btn._distance = 4
        self.hold_btn._cache = None
        self.hold_btn._font.setPointSize(16)
        self.hold_btn.mousePressEvent = self._hold_press
        self.hold_btn.mouseReleaseEvent = self._hold_release
        row.addWidget(self.hold_btn)

        ok_btn = _NeuButton("保存")
        ok_btn.setFixedSize(BTN_W, BTN_H)
        ok_btn._radius = 20.0
        ok_btn._blur = 10
        ok_btn._distance = 4
        ok_btn._cache = None
        ok_btn._font.setPointSize(16)
        ok_btn.clicked.connect(self._save)
        row.addWidget(ok_btn)

        cancel_btn = _NeuButton("取消")
        cancel_btn.setFixedSize(BTN_W, BTN_H)
        cancel_btn._radius = 20.0
        cancel_btn._blur = 10
        cancel_btn._distance = 4
        cancel_btn._cache = None
        cancel_btn._font.setPointSize(16)
        cancel_btn.clicked.connect(self.reject)
        row.addWidget(cancel_btn)

        row.addStretch()
        layout.addLayout(row)

       
        # 新密码框按 Enter跳到确认密码框
        self.new_pwd.edit.returnPressed.connect(self._on_new_pwd_enter)
        # 确认密码框按 Enter直接保存
        self.confirm_pwd.edit.returnPressed.connect(self._save)

        # 打开时自动聚焦到新密码框
        QTimer.singleShot(0, self.new_pwd.edit.setFocus)

    # 新密码框 Enter 
    def _on_new_pwd_enter(self):
        """新密码框按 Enter焦点跳到确认密码框并全选"""
        self.confirm_pwd.edit.setFocus()
        self.confirm_pwd.edit.selectAll()

    #  按住查看 
    def _hold_press(self, e):
        from ui.widgets.neu import _NeuButton
        if e.button() == Qt.MouseButton.LeftButton:
            self.new_pwd.edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirm_pwd.edit.setEchoMode(QLineEdit.EchoMode.Normal)
        # 调用父类做动画
        _NeuButton.mousePressEvent(self.hold_btn, e)

    def _hold_release(self, e):
        from ui.widgets.neu import _NeuButton
        if e.button() == Qt.MouseButton.LeftButton:
            self.new_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)
        # 调用父类做回弹
        _NeuButton.mouseReleaseEvent(self.hold_btn, e)

    # 把密文恢复回来
    def _on_force_release(self):
        self.new_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)

    def _save(self):
        # 按住查看时误点保存先恢复密文再校验
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.security import _hash_password
        self.new_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pwd.edit.setEchoMode(QLineEdit.EchoMode.Password)

        pwd1 = self.new_pwd.edit.text()
        pwd2 = self.confirm_pwd.edit.text()

        # 失败时把焦点回到出错的框并全选，方便直接重输
        if not pwd1:
            show_toast(self, "密码不能为空", "warning")
            self.new_pwd.edit.setFocus()
            return
        if len(pwd1) < 4:
            show_toast(self, "密码不能少于4位", "warning")
            self.new_pwd.edit.setFocus()
            self.new_pwd.edit.selectAll()
            return
        if pwd1 != pwd2:
            show_toast(self, "两次输入的密码不一致", "warning")
            self.confirm_pwd.edit.setFocus()
            self.confirm_pwd.edit.selectAll()
            return

        cfg = load_config()
        cfg["password_hash"] = _hash_password(pwd1)
        save_config(cfg)

        # 先弹成功提示，用户点确定后关闭所有对话框并返回
        self._show_success_tip()
        self._close_all_and_back_to_settings()

    def _show_success_tip(self):
        """保存成功后的新拟物风格提示框"""
        from ui.widgets.neu import _NeuButton
        dlg = QDialog(self)
        dlg.setWindowTitle("保存成功")
        dlg.setFixedSize(460, 260)
        dlg.setObjectName("succDlg")
        dlg.setStyleSheet("#succDlg{background-color:#e0e5ec;}")

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(30, 30, 30, 25)
        lay.setSpacing(20)

        lbl = QLabel("✅ 密码已保存")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            "color:#4CAF50;font-size:20pt;font-weight:700;background:transparent;"
        )
        lay.addWidget(lbl)

        lay.addStretch()

       
        ok_btn = _NeuButton("确定")
        ok_btn.setFixedSize(220, 100)
        ok_btn._radius = 24.0
        ok_btn._blur = 10
        ok_btn._distance = 4
        ok_btn._cache = None
        ok_btn._font.setPointSize(18)
        ok_btn.clicked.connect(dlg.accept)
        lay.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        dlg.exec()

    def _close_all_and_back_to_settings(self):
        """关闭当前对话框及其所有父对话框，返回设置界面"""
        # 先收集父级 QDialog（PasswordSettingsDialog / 密码验证框等）
        parents = []
        p = self.parent()
        while p is not None:
            if isinstance(p, QDialog):
                parents.append(p)
            p = p.parent() if hasattr(p, "parent") else None

        # 关闭自身
        try:
            self.accept()
        except Exception:
            self.close()

        # 依次关闭父对话框
        for d in parents:
            try:
                d.accept()
            except Exception:
                try:
                    d.reject()
                except Exception:
                    try:
                        d.close()
                    except Exception:
                        pass
class _SmartUnlockDialog(QDialog):
    """智能解锁：支持最多绑定 3 个移动磁盘（新拟物风格，650×700）"""

    def __init__(self, parent=None):
        from app.config import load_config
        from ui.widgets.neu import _NeuButton, _NeuHintCard, _NeuSwitch, _NeuTipCard
        super().__init__(parent)
        self.setWindowTitle("智能解锁")
        self.setFixedSize(650, 700)
        self.setObjectName("smartUnlockDialog")
        self.setStyleSheet("#smartUnlockDialog{background-color:#e0e5ec;}")

        cfg = load_config()
        self._enabled = bool(cfg.get("smart_unlock_enabled", False))

        devices = cfg.get("smart_unlock_device", [])
        if isinstance(devices, dict):
            devices = [devices] if devices and devices.get("serial") else []
        if not isinstance(devices, list):
            devices = []
        self._devices = [
            d for d in devices
            if isinstance(d, dict) and d.get("serial")
        ][:3]

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(14)

        #标题
        lbl_title = QLabel("智能解锁")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet(
            "color:#5a6b8c;font-size:18pt;font-weight:700;background:transparent;"
        )
        layout.addWidget(lbl_title)

        #说明卡片
        tip = _NeuTipCard(
            "启用后，插入已绑定的移动磁盘即可自动解锁，\n"
            "无需手动输入密码。\n"
            "最多可绑定 3 个磁盘，适合日常使用。",
            font_size=11,
        )
        tip.setFixedSize(495, 120)
        layout.addWidget(tip, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addSpacing(6)

        #  开关行
        switch_row = QHBoxLayout()
        switch_row.setContentsMargins(55, 0, 55, 0)
        lbl_switch = QLabel("启用智能解锁")
        lbl_switch.setStyleSheet(
            "color:#5a6b8c;font-size:15pt;font-weight:600;background:transparent;"
        )
        self.switch = _NeuSwitch(self._enabled)
        self.switch.toggled.connect(self._on_switch)
        switch_row.addWidget(lbl_switch, stretch=1)
        switch_row.addWidget(self.switch)
        layout.addLayout(switch_row)

        #状态卡片
        self.status_card = _NeuHintCard("")
        self.status_card.setFixedSize(520, 180)
        layout.addWidget(self.status_card, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addSpacing(4)

        # 操作按钮行扫描并绑定 / 解除绑定
        op_row = QHBoxLayout()
        op_row.setSpacing(20)
        op_row.addStretch()

        self.bind_btn = _NeuButton("扫描并绑定")
        self.bind_btn.setFixedSize(170, 110)
        self.bind_btn._radius = 20.0
        self.bind_btn._blur = 10
        self.bind_btn._distance = 4
        self.bind_btn._cache = None
        self.bind_btn._font.setPointSize(15)
        self.bind_btn.clicked.connect(self._on_bind)
        op_row.addWidget(self.bind_btn)

        self.unbind_btn = _NeuButton("解除绑定")
        self.unbind_btn.setFixedSize(170, 110)
        self.unbind_btn._radius = 20.0
        self.unbind_btn._blur = 10
        self.unbind_btn._distance = 4
        self.unbind_btn._cache = None
        self.unbind_btn._font.setPointSize(15)
        self.unbind_btn.clicked.connect(self._on_unbind)
        op_row.addWidget(self.unbind_btn)

        op_row.addStretch()
        layout.addLayout(op_row)

        layout.addStretch(1)

        # 关闭按钮
        close_row = QHBoxLayout()
        close_row.addStretch()
        close_btn = _NeuButton("关闭")
        close_btn.setFixedSize(170, 110)
        close_btn._radius = 20.0
        close_btn._blur = 10
        close_btn._distance = 4
        close_btn._cache = None
        close_btn._font.setPointSize(16)
        close_btn.clicked.connect(self.accept)
        close_row.addWidget(close_btn)
        close_row.addStretch()
        layout.addLayout(close_row)

        #居中 
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        self._refresh_status()

    # 状态显示
    def _refresh_status(self):
        has_device = bool(self._devices)
        self.unbind_btn.setEnabled(has_device)
        self.bind_btn.setEnabled(self._enabled and len(self._devices) < 3)

        if not self._enabled:
            text = (
                "智能解锁当前未启用\n"
                "开启后请插入移动磁盘并点击「扫描并绑定」"
            )
        elif not self._devices:
            text = (
                "尚未绑定移动磁盘\n"
                "请插入 U 盘 / 移动硬盘，然后点击「扫描并绑定」\n"
                "（最多可绑定 3 个）"
            )
        else:
            lines = [f"已绑定 {len(self._devices)}/3 个设备："]
            for i, d in enumerate(self._devices, 1):
                label = d.get("label", "未知设备")
                serial = d.get("serial", "")
                lines.append(f"{i}. {label}  SN: {serial}")
            lines.append("（插入任一绑定磁盘后自动解锁）")
            text = "\n".join(lines)

        self.status_card._text = text
        self.status_card.update()

    #开关
    def _on_switch(self, checked):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        self._enabled = bool(checked)
        cfg = load_config()
        cfg["smart_unlock_enabled"] = self._enabled
        save_config(cfg)
        self._refresh_status()
        show_toast(self, "智能解锁已开启" if checked else "智能解锁已关闭",
                   "success")

    # 扫描并绑定
    def _on_bind(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.security import get_removable_drives
        from ui.widgets.neu import _NeuConfirmDialog
        if not self._enabled:
            show_toast(self, "请先开启智能解锁开关", "warning")
            return
        if len(self._devices) >= 3:
            show_toast(self, "最多只能绑定 3 个移动磁盘", "warning")
            return

        drives = get_removable_drives()
        if not drives:
            QMessageBox.information(
                self, "未检测到移动磁盘",
                "未检测到可移动磁盘。\n\n请插入 U 盘 / 移动硬盘后重试。"
            )
            return

        selected = None
        if len(drives) == 1:
            selected = drives[0]
        else:
            items = [
                f"{d['path']}  {d['label']}  [SN {d['serial']}]"
                for d in drives
            ]
            choice, ok = QInputDialog.getItem(
                self, "选择磁盘", "请选择要绑定的移动磁盘：",
                items, 0, False
            )
            if not ok or not choice:
                return
            try:
                selected = drives[items.index(choice)]
            except ValueError:
                return

        if not selected or not selected.get("serial"):
            QMessageBox.warning(self, "无法绑定",
                                "无法读取该磁盘的序列号，请尝试其他设备。")
            return

        selected_serial = str(selected.get("serial", "")).strip().upper()
        for d in self._devices:
            if str(d.get("serial", "")).strip().upper() == selected_serial:
                show_toast(self, "该磁盘已经绑定过了", "info")
                return

        confirm = _NeuConfirmDialog(
            self,
            "确认绑定",
            "确定将以下磁盘绑定为智能解锁设备吗？\n\n"
            f"盘符：{selected['path']}\n"
            f"标签：{selected['label']}\n"
            f"序列号：{selected['serial']}",
            ok_text="确定绑定",
            cancel_text="取消",
        )
        if confirm.exec() != QDialog.DialogCode.Accepted:
            return

        self._devices.append(selected)
        self._devices = self._devices[:3]
        cfg = load_config()
        cfg["smart_unlock_device"] = self._devices
        save_config(cfg)
        self._refresh_status()
        show_toast(self, f"已绑定磁盘：{selected['label']}", "success")

    # 解除绑定
    def _on_unbind(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from ui.widgets.neu import _NeuConfirmDialog
        if not self._devices:
            return

        if len(self._devices) == 1:
            target = self._devices[0]
        else:
            items = [
                f"{d.get('label', '未知')}  [SN {d.get('serial', '')}]"
                for d in self._devices
            ]
            choice, ok = QInputDialog.getItem(
                self, "选择要解绑的磁盘", "请选择要解除绑定的磁盘：",
                items, 0, False
            )
            if not ok or not choice:
                return
            try:
                target = self._devices[items.index(choice)]
            except ValueError:
                return

        confirm = _NeuConfirmDialog(
            self,
            "解除绑定",
            "确定要解除以下磁盘的绑定吗？\n\n"
            f"标签：{target.get('label', '未知')}\n"
            f"序列号：{target.get('serial', '')}\n\n"
            "解除后将无法通过该磁盘自动解锁。",
            ok_text="解除绑定",
            cancel_text="取消",
        )
        if confirm.exec() != QDialog.DialogCode.Accepted:
            return

        self._devices = [
            d for d in self._devices
            if str(d.get("serial", "")).strip().upper()
            != str(target.get("serial", "")).strip().upper()
        ]
        cfg = load_config()
        cfg["smart_unlock_device"] = self._devices
        save_config(cfg)
        self._refresh_status()
        show_toast(self, "已解除磁盘绑定", "info")
