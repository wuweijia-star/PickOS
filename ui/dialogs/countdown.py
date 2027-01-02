# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""倒计时管理对话框"""
from PyQt6.QtGui import (QColor)
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QPushButton,
    QListWidget, QListWidgetItem, QMessageBox,
    QDialog, QDialogButtonBox, QLineEdit, QDateEdit
)
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QFormLayout, QMessageBox,
    QDialog, QDialogButtonBox,
    QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)
from datetime import datetime



# 倒计时管理对话框
class CountdownManagerDialog(QDialog):
    def __init__(self, parent, events, selected_index):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        _c = get_theme_colors()
        self.parent = parent
        self.events = events.copy()
        self.selected_index = selected_index
        self.setWindowTitle("📌 管理倒计时")
        self.resize(500, 400)
        
        self.setStyleSheet(DIALOG_STYLE + f"""
            QListWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 8px;
                padding: 4px;
                outline: none;
            }}
            QListWidget::item {{
                background: transparent;
                color: {_c['fg']};
                padding: 6px;
            }}
            QListWidget::item:selected {{
                background: {_c['bg_card']};
                color: {_c['fg_bright']};
            }}
            QListWidget::item:hover {{
                background: {_c['bg_card']};
            }}
            QLineEdit, QDateEdit {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {_c['fg']};
            }}
            QLineEdit:focus, QDateEdit:focus {{
                border: 2px solid #64B5F6;
            }}
            QDateEdit::drop-down {{
                border: none;
                width: 20px;
            }}
            QDateEdit QCalendarWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QToolButton {{
                background: {_c['bg_card']};
                color: {_c['fg']};
                border: none;
                padding: 4px;
            }}
            QDateEdit QCalendarWidget QToolButton:hover {{
                background: {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QMenu {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
            }}
            QDateEdit QCalendarWidget QAbstractItemView:enabled {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
                selection-color: white;
            }}
            QDateEdit QCalendarWidget QAbstractItemView:disabled {{
                color: {_c['fg_dim']};
            }}
            QDialogButtonBox QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
                border: none;
            }}
            QDialogButtonBox QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
            }}
            QLabel {{
                color: {_c['fg']};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.list_widget.itemDoubleClicked.connect(self.on_item_double_clicked)
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        add_btn = QPushButton("➕ 添加")
        add_btn.clicked.connect(self.add_event)
        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.clicked.connect(self.edit_event)
        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.clicked.connect(self.delete_event)
        set_btn = QPushButton("✅ 设为当前")
        set_btn.clicked.connect(self.select_item)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(set_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        self.refresh_list()

    def on_item_double_clicked(self):
        idx = self.get_selected_index()
        if idx is not None:
            self.selected_index = idx
            self.accept()

    def refresh_list(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        self.list_widget.clear()
        for i, ev in enumerate(self.events):
            name = ev["name"]
            date = ev["date"]
            try:
                target = datetime.strptime(date, "%Y-%m-%d").date()
                delta = target - datetime.now().date()
                days = delta.days
                if days < 0:
                    days = 0
                text = f"{name}  ({days}天)"
            except:
                text = f"{name}  (日期无效)"
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, i)
            if i == self.selected_index:
                item.setBackground(QColor(_c['bg_card']))
            self.list_widget.addItem(item)

    def get_selected_index(self):
        cur = self.list_widget.currentRow()
        if cur < 0:
            QMessageBox.warning(self, "提示", "请先选择一项")
            return None
        return cur

    def select_item(self):
        idx = self.get_selected_index()
        if idx is not None:
            self.selected_index = idx
            self.refresh_list()

    def add_event(self):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("添加倒计时")
        dialog.resize(300, 200)
        dialog.setStyleSheet(DIALOG_STYLE + f"""
            QLineEdit, QDateEdit {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {_c['fg']};
            }}
            QLineEdit:focus, QDateEdit:focus {{
                border: 2px solid #64B5F6;
            }}
            QDateEdit::drop-down {{
                border: none;
                width: 20px;
            }}
            QDateEdit QCalendarWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QToolButton {{
                background: {_c['bg_card']};
                color: {_c['fg']};
                border: none;
                padding: 4px;
            }}
            QDateEdit QCalendarWidget QToolButton:hover {{
                background: {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QMenu {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
            }}
            QDateEdit QCalendarWidget QAbstractItemView:enabled {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
                selection-color: white;
            }}
            QDateEdit QCalendarWidget QAbstractItemView:disabled {{
                color: {_c['fg_dim']};
            }}
            QDialogButtonBox QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
                border: none;
            }}
            QDialogButtonBox QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
            }}
            QLabel {{
                color: {_c['fg']};
            }}
        """)
        layout = QFormLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        name_edit = QLineEdit()
        layout.addRow("事件名称：", name_edit)
        date_edit = QDateEdit(datetime.now().date())
        date_edit.setCalendarPopup(True)
        layout.addRow("目标日期：", date_edit)
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addRow(btn_box)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_edit.text().strip()
            if not name:
                QMessageBox.warning(self, "错误", "名称不能为空")
                return
            date = date_edit.date().toString("yyyy-MM-dd")
            self.events.append({"name": name, "date": date})
            self.refresh_list()

    def edit_event(self):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        idx = self.get_selected_index()
        if idx is None:
            return
        ev = self.events[idx]
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑倒计时")
        dialog.resize(300, 200)
        dialog.setStyleSheet(DIALOG_STYLE + f"""
            QLineEdit, QDateEdit {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {_c['fg']};
            }}
            QLineEdit:focus, QDateEdit:focus {{
                border: 2px solid #64B5F6;
            }}
            QDateEdit::drop-down {{
                border: none;
                width: 20px;
            }}
            QDateEdit QCalendarWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QToolButton {{
                background: {_c['bg_card']};
                color: {_c['fg']};
                border: none;
                padding: 4px;
            }}
            QDateEdit QCalendarWidget QToolButton:hover {{
                background: {_c['border_light']};
            }}
            QDateEdit QCalendarWidget QMenu {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
            }}
            QDateEdit QCalendarWidget QAbstractItemView:enabled {{
                background: {_c['bg_alt']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
                selection-color: white;
            }}
            QDateEdit QCalendarWidget QAbstractItemView:disabled {{
                color: {_c['fg_dim']};
            }}
            QDialogButtonBox QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: 600;
                border: none;
            }}
            QDialogButtonBox QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
            }}
            QLabel {{
                color: {_c['fg']};
            }}
        """)
        layout = QFormLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        name_edit = QLineEdit(ev["name"])
        layout.addRow("事件名称：", name_edit)
        date_edit = QDateEdit(datetime.strptime(ev["date"], "%Y-%m-%d").date())
        date_edit.setCalendarPopup(True)
        layout.addRow("目标日期：", date_edit)
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addRow(btn_box)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_edit.text().strip()
            if not name:
                QMessageBox.warning(self, "错误", "名称不能为空")
                return
            date = date_edit.date().toString("yyyy-MM-dd")
            self.events[idx] = {"name": name, "date": date}
            self.refresh_list()

    def delete_event(self):
        idx = self.get_selected_index()
        if idx is None:
            return
        if QMessageBox.question(self, "确认删除", f"确定删除“{self.events[idx]['name']}”吗？",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            del self.events[idx]
            if self.selected_index >= len(self.events):
                self.selected_index = -1
            self.refresh_list()
