# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""名单管理页"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QVBoxLayout, QHBoxLayout,
    QInputDialog,
)
from PyQt6.QtCore import (Qt, QTimer)
from qfluentwidgets import (
    TitleLabel
)
from datetime import datetime

class ListManagerInterface(QWidget):
    """自定义名单管理页面"""
    def __init__(self, parent):
        from core.custom_lists import load_custom_lists
        super().__init__(parent)
        self.app = parent
        self.setObjectName("listManagerInterface")
        self.custom_lists = load_custom_lists()
        self.current_index = -1
        self.build_ui()
        self.refresh_combo()

    def build_ui(self):
        from ui.widgets.scrolling_header import install_scrolling_header
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        #顶部行：标题 + 下拉框 + 名单操作按钮
        top = QHBoxLayout()
        title = TitleLabel("📋 名单管理", self)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: {_c['fg']};")
        top.addWidget(title)
        top.addStretch()

        top.addWidget(QLabel("名单："))
        self.combo = QComboBox()
        self.combo.currentIndexChanged.connect(self.on_combo_changed)
        top.addWidget(self.combo)

        add_list_btn = QPushButton("➕ 新建")
        add_list_btn.clicked.connect(self.add_list)
        top.addWidget(add_list_btn)

        del_list_btn = QPushButton("🗑️ 删除")
        del_list_btn.clicked.connect(self.delete_list)
        top.addWidget(del_list_btn)

        rename_list_btn = QPushButton("✏️ 重命名")
        rename_list_btn.clicked.connect(self.rename_list)
        top.addWidget(rename_list_btn)

        bonus_btn = QPushButton("🎯 班干加分")
        bonus_btn.clicked.connect(self.add_bonus_for_list)
        top.addWidget(bonus_btn)

        layout.addLayout(top)

        # 条目表格
        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["序号", "类别", "成员", "加分"])

        # 一创建就开启自动换行
        self.table.setWordWrap(True)
        # 保证内容完整换行显示
        self.table.setTextElideMode(Qt.TextElideMode.ElideNone)

        # 分列设置宽度
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)        # 序号
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)  # 类别
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)      # 成员
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)        # 加分
        self.table.setColumnWidth(0, 60)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(3, 80)

        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.on_table_double_click)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

       
        bottom = QHBoxLayout()
        self.item_count_label = QLabel("共 0 项")
        self.item_count_label.setStyleSheet("color: #A0A0B0; font-size: 15px;")
        bottom.addWidget(self.item_count_label)

        bottom.addStretch()

        add_item_btn = QPushButton("➕ 添加条目")
        add_item_btn.clicked.connect(self.add_item)
        bottom.addWidget(add_item_btn)

        del_item_btn = QPushButton("🗑️ 删除选中")
        del_item_btn.clicked.connect(self.delete_item)
        bottom.addWidget(del_item_btn)

        layout.addLayout(bottom)

        # 返回按钮
        back_btn = QPushButton("🔙 返回主菜单")
        back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.clear_table()

    #名单下拉框 
    def refresh_combo(self):
        current_name = self.combo.currentText() if self.combo.count() > 0 else ""
        self.combo.clear()
        for item in self.custom_lists:
            self.combo.addItem(item["name"])
        if current_name:
            idx = self.combo.findText(current_name)
            if idx >= 0:
                self.combo.setCurrentIndex(idx)
            else:
                self.combo.setCurrentIndex(0 if self.combo.count() > 0 else -1)
        else:
            self.combo.setCurrentIndex(0 if self.combo.count() > 0 else -1)

        if self.combo.currentIndex() >= 0:
            self.current_index = self.combo.currentIndex()
            self.show_items(self.current_index)
        else:
            self.current_index = -1
            self.clear_table()

    def on_combo_changed(self, index):
        if index < 0 or index >= len(self.custom_lists):
            self.current_index = -1
            self.clear_table()
            return
        self.current_index = index
        self.show_items(index)

    # 表格显示
    def show_items(self, index):
        items = self.custom_lists[index]["items"]
        self.table.setRowCount(len(items))
        id_to_name = self.app.id_to_name
        for i, item in enumerate(items):
            # 序号
            no_item = QTableWidgetItem(str(i + 1))
            no_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, no_item)

            # 类别
            cat_item = QTableWidgetItem(item["category"])
            cat_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, cat_item)

            # 成员（按学号排序显示）
            members = item.get("members", [])
            if members:
                sorted_members = sorted(members, key=lambda x: int(x))
                names = [f"{id_to_name.get(sid, sid)}（{sid}）" for sid in sorted_members]
                member_str = "、".join(names)
            else:
                member_str = ""
            member_item = QTableWidgetItem(member_str)
            #  成员列左对齐
            member_item.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )
            self.table.setItem(i, 2, member_item)

            # 加分
            bonus_item = QTableWidgetItem(str(item.get("bonus", 0)))
            bonus_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, bonus_item)

        self.table.setUpdatesEnabled(False)              
        try:
            self.table.setRowCount(len(items))
            for i, item in enumerate(items):
                no_item = QTableWidgetItem(str(i + 1))
                no_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 0, no_item)

                cat_item = QTableWidgetItem(item["category"])
                cat_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 1, cat_item)

                members = item.get("members", [])
                if members:
                    sorted_members = sorted(members, key=lambda x: int(x))
                    names = [f"{id_to_name.get(sid, sid)}（{sid}）" for sid in sorted_members]
                    member_str = "、".join(names)
                else:
                    member_str = ""
                member_item = QTableWidgetItem(member_str)
                member_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )
                self.table.setItem(i, 2, member_item)

                bonus_item = QTableWidgetItem(str(item.get("bonus", 0)))
                bonus_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 3, bonus_item)
        finally:
            self.table.setUpdatesEnabled(True)         

        self.item_count_label.setText(f"共 {len(items)} 项")

        QTimer.singleShot(0, self._adjust_row_heights)
        QTimer.singleShot(50, self._adjust_row_heights)

    def _adjust_row_heights(self):
        """根据当前列宽和内容重新计算行高"""
        if self.table.rowCount() == 0:
            return
        self.table.resizeRowsToContents()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # 窗口尺寸变化时，延迟重算行高，防止成员内容被裁切
        if not hasattr(self, "_row_height_timer") or self._row_height_timer is None:
            self._row_height_timer = QTimer(self)
            self._row_height_timer.setSingleShot(True)
            self._row_height_timer.timeout.connect(self._adjust_row_heights)
        self._row_height_timer.start(50)   # 50ms 去抖

    def clear_table(self):
        self.table.setRowCount(0)
        self.item_count_label.setText("共 0 项")

    # 名单操作
    def add_list(self):
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        name, ok = QInputDialog.getText(self, "新建名单", "请输入名单名称：")
        if ok and name.strip():
            name = name.strip()
            if any(item["name"] == name for item in self.custom_lists):
                show_toast(self, "已存在同名名单", "warning")
                return
            self.custom_lists.append({"name": name, "items": []})
            save_custom_lists(self.custom_lists)
            self.refresh_combo()
            idx = self.combo.findText(name)
            if idx >= 0:
                self.combo.setCurrentIndex(idx)
            show_toast(self, f"名单“{name}”已创建", "success")

    def delete_list(self):
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        from ui.styles import DIALOG_STYLE
        if self.current_index < 0:
            show_toast(self, "请先选择一个名单", "warning")
            return
        name = self.custom_lists[self.current_index]["name"]
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("确认删除")
        msg_box.setText(f"确定要删除名单“{name}”吗？")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)  # 应用暗色样式
        reply = msg_box.exec()
        if reply == QMessageBox.StandardButton.Yes:
            del self.custom_lists[self.current_index]
            save_custom_lists(self.custom_lists)
            self.current_index = -1
            self.refresh_combo()
            show_toast(self, f"名单“{name}”已删除", "info")

    def rename_list(self):
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        if self.current_index < 0:
            show_toast(self, "请先选择一个名单", "warning")
            return
        old_name = self.custom_lists[self.current_index]["name"]
        new_name, ok = QInputDialog.getText(self, "重命名名单", "请输入新名称：", text=old_name)
        if ok and new_name.strip():
            new_name = new_name.strip()
            if any(item["name"] == new_name for item in self.custom_lists if item["name"] != old_name):
                show_toast(self, "已存在同名名单", "warning")
                return
            self.custom_lists[self.current_index]["name"] = new_name
            save_custom_lists(self.custom_lists)
            self.refresh_combo()
            idx = self.combo.findText(new_name)
            if idx >= 0:
                self.combo.setCurrentIndex(idx)
            show_toast(self, f"已重命名为“{new_name}”", "success")

    def add_bonus_for_list(self):
        """为当前名单的所有成员批量添加班干加分"""
        from ui.notifications import show_toast
        if self.current_index < 0:
            show_toast(self, "请先选择一个名单", "warning")
            return
        if self.app.stu_df is None or self.app.stu_df.empty:
            show_toast(self, "请先加载班级名单", "error")
            return

        items = self.custom_lists[self.current_index]["items"]
        if not items:
            show_toast(self, "当前名单没有条目", "warning")
            return

        bonus_records = []  # 每个元素 (学号, 姓名, 加分值, 类别)
        for item in items:
            category = item.get("category", "")
            members = item.get("members", [])
            bonus = item.get("bonus", 0)
            if not members or bonus == 0:
                continue
            for sid in members:
                if sid not in self.app.id_to_name:
                    continue
                name = self.app.id_to_name[sid]
                bonus_records.append((sid, name, bonus, category))

        if not bonus_records:
            show_toast(self, "没有有效的加分项（成员为空或加分为0）", "warning")
            return

        # 弹出确认对话框
        self.show_bonus_confirm_dialog(bonus_records)

    def show_bonus_confirm_dialog(self, bonus_records):
        """显示确认加分明细的对话框"""
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("确认班干加分")
        dialog.resize(600, 400)
        dialog.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        info = QLabel(f"将为以下 {len(bonus_records)} 名学生添加班干加分，请确认：")
        info.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
        layout.addWidget(info)

        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["学号", "姓名", "加分", "类别"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setRowCount(len(bonus_records))
        for i, (sid, name, bonus, category) in enumerate(bonus_records):
            table.setItem(i, 0, QTableWidgetItem(sid))
            table.setItem(i, 1, QTableWidgetItem(name))
            table.setItem(i, 2, QTableWidgetItem(str(bonus)))
            table.setItem(i, 3, QTableWidgetItem(category))
            table.verticalHeader().setVisible(False)
        layout.addWidget(table)

        total_people = len(bonus_records)
        total_score = sum(b for _, _, b, _ in bonus_records)
        stats = QLabel(f"共 {total_people} 人，总加分 {total_score} 分")
        stats.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 14px;")
        layout.addWidget(stats)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        ok_btn = QPushButton("✅ 确认提交")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.commit_bonus(bonus_records)

    def commit_bonus(self, bonus_records):
        """将加分记录写入积分系统"""
        from ui.notifications import show_toast
        from core.scores import save_score_record
        date_str = datetime.now().strftime("%Y-%m-%d")
        success_count = 0
        for sid, name, bonus, category in bonus_records:
            note = f"班干加分（{category}）"
            ok, msg = save_score_record(
                stu_id=sid,
                name=name,
                date_str=date_str,
                op="+",
                category="班干加分",
                score=bonus,
                note=note,
                assign_score=None
            )
            if ok:
                success_count += 1
            else:
                print(f"加分失败：{sid} {name}，{msg}") 

        show_toast(self, f"成功为 {success_count} 名学生添加班干加分", "success")
        # 刷新排行榜
        if hasattr(self.app, 'refresh_ranking'):
            self.app.refresh_ranking()

    # 条目操作
    def add_item(self):
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        from ui.dialogs.lists import CategoryEditDialog
        if self.current_index < 0:
            show_toast(self, "请先选择一个名单", "warning")
            return
        new_item = {"category": "新类别", "members": [], "bonus": 0}
        dialog = CategoryEditDialog(self, new_item, self.app.stu_df, self.app.id_to_name)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result:
            self.custom_lists[self.current_index]["items"].append(dialog.result)
            save_custom_lists(self.custom_lists)
            self.show_items(self.current_index)
            show_toast(self, "已添加新条目", "success")

    def delete_item(self):
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        from ui.styles import DIALOG_STYLE
        if self.current_index < 0:
            show_toast(self, "请先选择一个名单", "warning")
            return
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            show_toast(self, "请先选择要删除的条目", "warning")
            return
        items = self.custom_lists[self.current_index]["items"]
        to_remove = sorted([idx.row() for idx in selected_rows], reverse=True)
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("确认删除")
        msg_box.setText(f"确定要删除选中的 {len(to_remove)} 个条目吗？")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)
        reply = msg_box.exec()
        if reply == QMessageBox.StandardButton.Yes:
            for idx in to_remove:
                if idx < len(items):
                    del items[idx]
            save_custom_lists(self.custom_lists)
            self.show_items(self.current_index)
            show_toast(self, f"已删除 {len(to_remove)} 个条目", "success")

    def on_table_double_click(self, index):
        """双击表格行，弹出编辑对话框"""
        from ui.notifications import show_toast
        from core.custom_lists import save_custom_lists
        from ui.dialogs.lists import CategoryEditDialog
        if self.current_index < 0:
            return
        row = index.row()
        items = self.custom_lists[self.current_index]["items"]
        if row < 0 or row >= len(items):
            return
        item = items[row].copy()
        dialog = CategoryEditDialog(self, item, self.app.stu_df, self.app.id_to_name)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result:
            items[row] = dialog.result
            save_custom_lists(self.custom_lists)
            self.show_items(self.current_index)
            show_toast(self, "条目已更新", "success")
