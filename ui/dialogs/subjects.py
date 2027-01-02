# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""科目管理对话框"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QCheckBox, QFormLayout, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QDialogButtonBox,
    QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)

class SubjectManagerDialog(QDialog):
    """科目管理对话框"""
    def __init__(self, parent=None):
        from ui.widgets.scrolling_header import install_scrolling_header
        from app.theme import get_theme_colors
        from app.config import get_custom_subjects
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("📚 管理科目")
        self.resize(700, 560)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("📚 管理科目")
        title.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {get_theme_colors()['fg']};"
        )
        layout.addWidget(title)

        info = QLabel(
            "导入成绩时确保有下列科目列和“总分”“原分校名”列\n"
            "如需使用考试成绩对比（总览）功能，请确保有“赋分总分”“赋分校名”“赋分班名”列\n"
            "「使用赋分列」开启后，若成绩表存在「科目名赋分」列则优先用它（如 化学 → 化学赋分）。"
        )
        info.setStyleSheet("color: #A0A0A0; font-size: 13px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["科目名称", "使用赋分列", "顺序"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 120)
        self.table.setColumnWidth(2, 80)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        add_btn = QPushButton("➕ 添加")
        add_btn.clicked.connect(self.add_subject)
        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.clicked.connect(self.edit_subject)
        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.clicked.connect(self.delete_subject)
        up_btn = QPushButton("⬆️ 上移")
        up_btn.clicked.connect(lambda: self.move_subject(-1))
        down_btn = QPushButton("⬇️ 下移")
        down_btn.clicked.connect(lambda: self.move_subject(1))
        reset_btn = QPushButton("↺ 恢复默认")
        reset_btn.clicked.connect(self.reset_default)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(up_btn)
        btn_layout.addWidget(down_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(reset_btn)
        layout.addLayout(btn_layout)

        bottom = QHBoxLayout()
        bottom.addStretch()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_and_accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        bottom.addWidget(save_btn)
        bottom.addWidget(cancel_btn)
        layout.addLayout(bottom)

        self.subjects = [dict(s) for s in get_custom_subjects()]
        self.load_data()

    def load_data(self):
        self.table.setRowCount(len(self.subjects))
        for i, s in enumerate(self.subjects):
            name_item = QTableWidgetItem(s["name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, name_item)

            assign_item = QTableWidgetItem("是" if s.get("use_assign") else "否")
            assign_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, assign_item)

            order_item = QTableWidgetItem(str(i + 1))
            order_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, order_item)

    def _ask_subject(self, title, old_name="", old_use_assign=False):
        from ui.notifications import show_toast
        from ui.styles import DIALOG_STYLE
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(400, 220)
        dialog.setStyleSheet(DIALOG_STYLE)
        lay = QFormLayout(dialog)
        lay.setContentsMargins(25, 25, 25, 25)
        lay.setSpacing(14)
        name_edit = QLineEdit(old_name)
        name_edit.setPlaceholderText("例如 语文 / 政治 / 信息技术")
        lay.addRow("科目名称：", name_edit)
        use_assign_check = QCheckBox("使用赋分列")
        use_assign_check.setToolTip("若成绩表存在「科目名赋分」列则优先用它")
        use_assign_check.setChecked(old_use_assign)
        lay.addRow(use_assign_check)
        btn_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        lay.addRow(btn_box)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        name = name_edit.text().strip()
        if not name:
            show_toast(self, "科目名称不能为空", "warning")
            return None
        return {"name": name, "use_assign": use_assign_check.isChecked()}

    def add_subject(self):
        from ui.notifications import show_toast
        data = self._ask_subject("添加科目")
        if data is None:
            return
        if any(s["name"] == data["name"] for s in self.subjects):
            show_toast(self, "已存在同科目", "warning")
            return
        self.subjects.append(data)
        self.load_data()

    def edit_subject(self):
        from ui.notifications import show_toast
        row = self.table.currentRow()
        if row < 0:
            show_toast(self, "请先选择一个科目", "warning")
            return
        old = self.subjects[row]
        data = self._ask_subject("编辑科目", old["name"], old.get("use_assign", False))
        if data is None:
            return
        if any(i != row and s["name"] == data["name"] for i, s in enumerate(self.subjects)):
            show_toast(self, "已存在同科目", "warning")
            return
        self.subjects[row] = data
        self.load_data()

    def delete_subject(self):
        from ui.notifications import show_toast
        row = self.table.currentRow()
        if row < 0:
            show_toast(self, "请先选择一个科目", "warning")
            return
        name = self.subjects[row]["name"]
        if QMessageBox.question(
            self, "确认删除", f"确定要删除科目「{name}」吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ) != QMessageBox.StandardButton.Yes:
            return
        del self.subjects[row]
        self.load_data()

    def move_subject(self, delta):
        from ui.notifications import show_toast
        row = self.table.currentRow()
        if row < 0:
            show_toast(self, "请先选择一个科目", "warning")
            return
        new_row = row + delta
        if new_row < 0 or new_row >= len(self.subjects):
            return
        self.subjects[row], self.subjects[new_row] = self.subjects[new_row], self.subjects[row]
        self.load_data()
        self.table.selectRow(new_row)

    def reset_default(self):
        from app.constants import DEFAULT_SUBJECTS
        if QMessageBox.question(
            self, "恢复默认", "确定要把科目列表恢复为默认吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ) != QMessageBox.StandardButton.Yes:
            return
        self.subjects = [dict(s) for s in DEFAULT_SUBJECTS]
        self.load_data()

    def save_and_accept(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        if not self.subjects:
            show_toast(self, "至少保留一个科目", "warning")
            return
        cfg = load_config()
        cfg["custom_subjects"] = [dict(s) for s in self.subjects]
        save_config(cfg)
        show_toast(self, "科目设置已保存", "success")
        self.accept()
