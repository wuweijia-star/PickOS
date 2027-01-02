# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""记录详情与修改记录对话框"""
from qfluentwidgets import (
    ComboBox
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QRadioButton,
    QFormLayout, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QDialogButtonBox,
    QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)
from datetime import datetime
import pandas as pd


# 记录明细对话框
class RecordDetailDialog(QDialog):
    def __init__(self, parent, stu_id, stu_name, app):
        from ui.widgets.scrolling_header import install_scrolling_header
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.app = app
        self.stu_id = stu_id
        self.full_df = None
        self.setWindowTitle(f"📋 {stu_name} ({stu_id}) 的积分明细")
        self.resize(850, 550)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel(f"📋 {stu_name} ({stu_id}) 的积分明细")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setAutoFillBackground(True)
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["序号", "日期", "变动类型", "类别", "分数", "赋分总分", "备注"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        self.modify_btn = QPushButton("✏️ 修改选中")
        self.modify_btn.clicked.connect(self.modify_selected)
        self.delete_btn = QPushButton("🗑️ 删除选中")
        self.delete_btn.clicked.connect(self.delete_selected)
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.modify_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

        self.load_data()

    def load_data(self):
        from app.constants import DATA_CSV
        df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        df["学号"] = df["学号"].astype(str)
        self.full_df = df
        records = df[df["学号"] == self.stu_id]
        self.records = records
        self.table.setRowCount(len(records))
        for i, (idx, row) in enumerate(records.iterrows()):
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.table.setItem(i, 1, QTableWidgetItem(str(row["日期"])))
            self.table.setItem(i, 2, QTableWidgetItem(str(row["变动类型"])))
            self.table.setItem(i, 3, QTableWidgetItem(str(row["类别"])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row["分数"])))
            self.table.setItem(i, 5, QTableWidgetItem(str(row["赋分总分"]) if pd.notna(row["赋分总分"]) else ""))
            self.table.setItem(i, 6, QTableWidgetItem(str(row["备注"]) if pd.notna(row["备注"]) else ""))
            self.table.item(i, 0).setData(Qt.ItemDataRole.UserRole, idx)

    def get_selected_row(self):
        from ui.notifications import show_toast
        current = self.table.currentRow()
        if current < 0:
            show_toast(self, "请先选择一条记录", "warning")
            return None
        return current

    def modify_selected(self):
        from ui.notifications import show_toast
        row = self.get_selected_row()
        if row is None:
            return
        idx = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        record = self.full_df.loc[idx].to_dict()
        dialog = ModifyRecordDialog(self, record, idx, self.app)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()
            show_toast(self, " 记录已修改", "success")
            self.app.refresh_ranking()

    def delete_selected(self):
        from ui.notifications import show_toast
        from app.constants import DATA_CSV
        row = self.get_selected_row()
        if row is None:
            return
        idx = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "确认删除", "确定要删除这条记录吗？此操作不可撤销！",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.full_df = self.full_df.drop(idx)
            self.full_df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
            self.load_data()
            show_toast(self, " 记录已删除", "success")
            self.app.refresh_ranking()
class ModifyRecordDialog(QDialog):
    def __init__(self, parent, record, idx, app):
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.app = app
        self.record = record
        self.idx = idx
        self.setWindowTitle("✏️ 修改记录")
        self.resize(450, 450)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QFormLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(14)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.date_edit = QLineEdit(record["日期"])
        layout.addRow("日期 (YYYY-MM-DD):", self.date_edit)

        self.op_plus = QRadioButton("加分")
        self.op_minus = QRadioButton("扣分")
        if record["变动类型"] == "+":
            self.op_plus.setChecked(True)
        else:
            self.op_minus.setChecked(True)
        op_widget = QWidget()
        op_layout = QHBoxLayout(op_widget)
        op_layout.setContentsMargins(0, 0, 0, 0)
        op_layout.setSpacing(15)
        op_layout.addWidget(self.op_plus)
        op_layout.addWidget(self.op_minus)
        layout.addRow("变动类型:", op_widget)

        self.category_combo = ComboBox()
        self.category_combo.addItems(["日常", "听写", "背诵", "班干加分", "考试加分"])
        self.category_combo.setCurrentText(record["类别"])
        layout.addRow("类别:", self.category_combo)

        self.score_edit = QLineEdit(str(abs(record["分数"])))
        layout.addRow("分数（正数）:", self.score_edit)

        self.assign_edit = QLineEdit(str(record["赋分总分"]) if pd.notna(record["赋分总分"]) else "")
        layout.addRow("赋分总分:", self.assign_edit)

        self.note_edit = QLineEdit(str(record["备注"]) if pd.notna(record["备注"]) else "")
        layout.addRow("备注:", self.note_edit)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.save_changes)
        btn_box.rejected.connect(self.reject)
        for btn in btn_box.buttons():
            btn.setStyleSheet("""
                QPushButton {
                    border-radius: 10px;
                    padding: 6px 16px;
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #64B5F6,stop:1 #42A5F5);
                    color: white;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #42A5F5,stop:1 #1E88E5);
                }
            """)
        layout.addRow(btn_box)

    def save_changes(self):
        from ui.notifications import show_toast
        from app.constants import DATA_CSV
        date_str = self.date_edit.text().strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except:
            show_toast(self, " 日期格式应为 YYYY-MM-DD", "error")
            return
        try:
            score_abs = float(self.score_edit.text().strip())
        except:
            show_toast(self, " 分数须为数字", "error")
            return
        op = "+" if self.op_plus.isChecked() else "-"
        score = score_abs if op == "+" else -score_abs
        category = self.category_combo.currentText()
        assign_str = self.assign_edit.text().strip()
        assign_score = None
        if assign_str:
            try:
                assign_score = float(assign_str)
            except:
                show_toast(self, " 赋分总分须为数字", "error")
                return
        note = self.note_edit.text().strip()

        new_record = {
            "学号": self.record["学号"],
            "姓名": self.record["姓名"],
            "日期": date_str,
            "变动类型": op,
            "类别": category,
            "分数": score,
            "赋分总分": assign_score if assign_score is not None else None,
            "备注": note
        }

        df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        if self.idx not in df.index:
            show_toast(self, " 记录已被删除", "error")
            return
        # 删除旧行并重置索引
        df = df.drop(self.idx).reset_index(drop=True)
        # 追加新记录
        new_df = pd.DataFrame([new_record])
        df = pd.concat([df, new_df], ignore_index=True)
        df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
        self.accept()
