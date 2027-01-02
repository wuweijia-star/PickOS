# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""最近记录对话框"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)
import pandas as pd

class RecentRecordsDialog(QDialog):
    """最近录入记录窗口：支持点击勾选删除、双击修改/删除"""

    def __init__(self, parent, app, limit=None):
        from app.config import load_config
        from ui.widgets.scrolling_header import install_scrolling_header
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.app = app
        if limit is None:
            limit = load_config().get("recent_records_limit", 100)
        self.limit = limit
        self.full_df = pd.DataFrame()
        self.setWindowTitle("📋 最近录入记录")
        self.resize(1000, 600)
        self.setStyleSheet(DIALOG_STYLE + """
            QTableWidget::item { padding: 8px; }
            QTableView::indicator {
                width: 22px;
                height: 22px;
                border-radius: 5px;
                border: 2px solid #5A5A6A;
                background: #1A1A24;
            }
            QTableView::indicator:hover {
                border-color: #64B5F6;
                background: #1E1E2A;
            }
            QTableView::indicator:checked {
                background: #64B5F6;
                border-color: #64B5F6;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # 顶部工具栏
        top = QHBoxLayout()
        info_label = QLabel(
            f"显示最近 {self.limit} 条记录（点击左侧方块勾选，双击行可修改/删除）"
        )
        info_label.setStyleSheet("color: #A0A0B0; font-size: 14px;")
        top.addWidget(info_label)
        top.addStretch()

        select_all_btn = QPushButton("✅ 全选")
        select_all_btn.clicked.connect(self.select_all)
        top.addWidget(select_all_btn)

        unselect_all_btn = QPushButton("◻️ 全不选")
        unselect_all_btn.clicked.connect(self.unselect_all)
        top.addWidget(unselect_all_btn)

        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self.load_data)
        top.addWidget(refresh_btn)

        delete_btn = QPushButton("🗑️ 删除选中")
        delete_btn.clicked.connect(self.delete_checked)
        top.addWidget(delete_btn)
        layout.addLayout(top)

        # 表格
        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(
            ["选择", "序号", "日期", "学号", "姓名", "类型", "类别", "分数", "备注"]
        )
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        self.table.setColumnWidth(0, 70)
        self.table.setColumnWidth(1, 55)
        self.table.setColumnWidth(2, 105)
        self.table.setColumnWidth(3, 105)
        self.table.setColumnWidth(4, 85)
        self.table.setColumnWidth(5, 65)
        self.table.setColumnWidth(6, 95)
        self.table.setColumnWidth(7, 75)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(40)   # 行高加大，更好按
        self.table.doubleClicked.connect(self.on_double_click)
        layout.addWidget(self.table)

        # 底部
        bottom = QHBoxLayout()
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #A0A0B0;")
        bottom.addWidget(self.status_label)
        bottom.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        bottom.addWidget(close_btn)
        layout.addLayout(bottom)

        self.load_data()

    # 切换勾选
    

    def select_all(self):
        for i in range(self.table.rowCount()):
            item = self.table.item(i, 0)
            if item:
                item.setCheckState(Qt.CheckState.Checked)

    def unselect_all(self):
        for i in range(self.table.rowCount()):
            item = self.table.item(i, 0)
            if item:
                item.setCheckState(Qt.CheckState.Unchecked)

    #数据加载
    def load_data(self):
        from app.constants import DATA_CSV
        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        except Exception:
            df = pd.DataFrame()
        self.full_df = df

        if df.empty:
            self.table.setRowCount(0)
            self.status_label.setText("暂无记录")
            return

        df["学号"] = df["学号"].astype(str)
        recent = df.tail(self.limit).iloc[::-1]   # 倒序显示最近

        self.table.setRowCount(len(recent))
        for i, (idx, row) in enumerate(recent.iterrows()):
            # 复选框
            chk = QTableWidgetItem()
            chk.setFlags(
                Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsUserCheckable
                | Qt.ItemFlag.ItemIsSelectable
            )
            chk.setCheckState(Qt.CheckState.Unchecked)
            chk.setData(Qt.ItemDataRole.UserRole, idx)
            chk.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, chk)

            def make_item(text):
                item = QTableWidgetItem(str(text) if pd.notna(text) else "")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return item

            self.table.setItem(i, 1, make_item(i + 1))
            self.table.setItem(i, 2, make_item(row.get("日期", "")))
            self.table.setItem(i, 3, make_item(row.get("学号", "")))
            self.table.setItem(i, 4, make_item(row.get("姓名", "")))
            self.table.setItem(i, 5, make_item(row.get("变动类型", "")))
            self.table.setItem(i, 6, make_item(row.get("类别", "")))
            self.table.setItem(i, 7, make_item(row.get("分数", "")))
            self.table.setItem(i, 8, make_item(row.get("备注", "")))

        self.status_label.setText(f"共显示 {len(recent)} 条记录（总计 {len(df)} 条）")

    #勾选删除
    def get_checked_indices(self):
        result = []
        for i in range(self.table.rowCount()):
            item = self.table.item(i, 0)
            if item and item.checkState() == Qt.CheckState.Checked:
                idx = item.data(Qt.ItemDataRole.UserRole)
                if idx is not None:
                    result.append(idx)
        return result

    def delete_checked(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from ui.styles import DIALOG_STYLE
        from app.constants import DATA_CSV
        indices = self.get_checked_indices()
        if not indices:
            show_toast(self, "请先勾选要删除的记录", "warning")
            return

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("确认删除")
        msg_box.setText(f"确定要删除选中的 {len(indices)} 条记录吗？\n此操作不可撤销！")
        msg_box.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)
        if msg_box.exec() != QMessageBox.StandardButton.Yes:
            return

        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
            valid_indices = [i for i in indices if i in df.index]
            df = df.drop(valid_indices).reset_index(drop=True)
            df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")

            cfg = load_config()
            cfg["total_records_count"] = max(
                0, cfg.get("total_records_count", 0) - len(valid_indices)
            )
            save_config(cfg)

            self.load_data()
            self.app.refresh_ranking()
            show_toast(self, f"已删除 {len(valid_indices)} 条记录", "success")
        except Exception as e:
            show_toast(self, f"删除失败：{e}", "error")

    # 双击修改/删除
    def on_double_click(self, index):
        from ui.notifications import show_toast
        from ui.styles import DIALOG_STYLE
        from app.constants import DATA_CSV
        row = index.row()
        col = index.column()
        # 第一列只用于勾选，不触发修改/删除
        if col == 0:
            return

        chk = self.table.item(row, 0)
        if chk is None:
            return
        idx = chk.data(Qt.ItemDataRole.UserRole)
        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        except Exception:
            return
        if idx not in df.index:
            show_toast(self, "记录已被删除", "warning")
            self.load_data()
            return

        record = df.loc[idx].to_dict()

        dlg = QDialog(self)
        dlg.setWindowTitle("操作记录")
        dlg.setFixedSize(460, 200)
        dlg.setStyleSheet(DIALOG_STYLE)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(25, 25, 25, 25)
        lay.setSpacing(15)

        info = QLabel(
            f"学号：{record.get('学号', '')}    姓名：{record.get('姓名', '')}\n"
            f"日期：{record.get('日期', '')}    类别：{record.get('类别', '')}    "
            f"类型：{record.get('变动类型', '')}    分数：{record.get('分数', '')}"
        )
        info.setStyleSheet("color: #E0E0E0; font-size: 14px;")
        info.setWordWrap(True)
        lay.addWidget(info)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        edit_btn = QPushButton("✏️ 修改")
        edit_btn.clicked.connect(lambda: (dlg.accept(), self._do_edit(idx)))
        del_btn = QPushButton("🗑️ 删除")
        del_btn.clicked.connect(lambda: (dlg.accept(), self._do_delete(idx)))
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dlg.reject)
        btn_row.addWidget(edit_btn)
        btn_row.addWidget(del_btn)
        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        lay.addLayout(btn_row)

        dlg.exec()

    def _do_edit(self, idx):
        from ui.notifications import show_toast
        from ui.dialogs.records import ModifyRecordDialog
        from app.constants import DATA_CSV
        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
        except Exception as e:
            show_toast(self, f"读取失败：{e}", "error")
            return
        if idx not in df.index:
            show_toast(self, "记录已被删除", "warning")
            self.load_data()
            return
        record = df.loc[idx].to_dict()
        dlg = ModifyRecordDialog(self, record, idx, self.app)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.load_data()
            self.app.refresh_ranking()
            show_toast(self, "记录已修改", "success")

    def _do_delete(self, idx):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from ui.styles import DIALOG_STYLE
        from app.constants import DATA_CSV
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("确认删除")
        msg_box.setText("确定要删除这条记录吗？此操作不可撤销！")
        msg_box.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)
        if msg_box.exec() != QMessageBox.StandardButton.Yes:
            return
        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
            if idx in df.index:
                df = df.drop(idx).reset_index(drop=True)
                df.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
                cfg = load_config()
                cfg["total_records_count"] = max(
                    0, cfg.get("total_records_count", 0) - 1
                )
                save_config(cfg)
                self.load_data()
                self.app.refresh_ranking()
                show_toast(self, "记录已删除", "success")
        except Exception as e:
            show_toast(self, f"删除失败：{e}", "error")
