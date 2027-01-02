# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""事由管理、选人、分类编辑对话框"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QRadioButton,
    QFormLayout, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QDialogButtonBox,
    QVBoxLayout, QHBoxLayout,
    QSpinBox,
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QMessageBox,
    QDialog, QDialogButtonBox, QLineEdit
)
from PyQt6.QtCore import (Qt)

    

#事由管理对话框
class ReasonManagerDialog(QDialog):
    def __init__(self, parent, app):
        from ui.widgets.scrolling_header import install_scrolling_header
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.app = app
        self.setWindowTitle("📝 管理事由")
        self.resize(750, 550)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("📝 管理事由")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        info = QLabel("事由用于积分录入时自动填充类型、分数和类别。")
        info.setStyleSheet("color: #A0A0A0; font-size: 14px;")
        layout.addWidget(info)

        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setAutoFillBackground(True)
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["事由名称", "类型", "默认分数", "匹配类别"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)   # 隐藏行号
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        add_btn = QPushButton("➕ 添加")
        add_btn.clicked.connect(self.add_reason)
        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.clicked.connect(self.edit_reason)
        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.clicked.connect(self.delete_reason)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        self.load_data()

    def load_data(self):
        from app.config import load_config
        cfg = load_config()
        self.reasons = cfg.get("custom_reasons", [])
        # 迁移：为旧数据补上 category 字段
        for r in self.reasons:
            if "category" not in r:
                r["category"] = ""
        self.table.setRowCount(len(self.reasons))
        for i, r in enumerate(self.reasons):
            self.table.setItem(i, 0, QTableWidgetItem(r["name"]))
            self.table.setItem(i, 1, QTableWidgetItem(r["type"]))
            self.table.setItem(i, 2, QTableWidgetItem(str(r["score"])))
            self.table.setItem(i, 3, QTableWidgetItem(r.get("category", "")))

    def add_reason(self):
        from ui.notifications import show_toast
        dialog = QDialog(self)
        dialog.setWindowTitle("添加事由")
        dialog.resize(350, 300)
        layout = QFormLayout(dialog)
        name_edit = QLineEdit()
        layout.addRow("事由名称：", name_edit)
        type_plus = QRadioButton("加分")
        type_minus = QRadioButton("扣分")
        type_plus.setChecked(True)
        type_widget = QWidget()
        type_layout = QHBoxLayout(type_widget)
        type_layout.addWidget(type_plus)
        type_layout.addWidget(type_minus)
        layout.addRow("类型：", type_widget)
        score_edit = QLineEdit()
        layout.addRow("默认分数：", score_edit)
        # 类别下拉框
        category_combo = QComboBox()
        category_combo.addItems(["（不匹配）", "日常", "听写", "背诵", "班干加分", "考试加分"])
        category_combo.setCurrentIndex(0)
        layout.addRow("匹配类别：", category_combo)
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addRow(btn_box)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_edit.text().strip()
            if not name:
                show_toast(self, "名称不能为空", "error")
                return
            try:
                score = float(score_edit.text().strip())
            except:
                show_toast(self, "分数须为数字", "error")
                return
            if any(r["name"] == name for r in self.reasons):
                show_toast(self, "已存在同名事由", "warning")
                return
            type_ = "+" if type_plus.isChecked() else "-"
            category = category_combo.currentText()
            if category == "（不匹配）":
                category = ""
            self.reasons.append({"name": name, "type": type_, "score": score, "category": category})
            self.save_and_refresh()

    def edit_reason(self):
        from ui.notifications import show_toast
        row = self.table.currentRow()
        if row < 0:
            show_toast(self, "请先选择一条事由", "warning")
            return
        old = self.reasons[row]
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑事由")
        dialog.resize(350, 300)
        layout = QFormLayout(dialog)
        name_edit = QLineEdit(old["name"])
        layout.addRow("事由名称：", name_edit)
        type_plus = QRadioButton("加分")
        type_minus = QRadioButton("扣分")
        if old["type"] == "+":
            type_plus.setChecked(True)
        else:
            type_minus.setChecked(True)
        type_widget = QWidget()
        type_layout = QHBoxLayout(type_widget)
        type_layout.addWidget(type_plus)
        type_layout.addWidget(type_minus)
        layout.addRow("类型：", type_widget)
        score_edit = QLineEdit(str(old["score"]))
        layout.addRow("默认分数：", score_edit)
        category_combo = QComboBox()
        category_combo.addItems(["（不匹配）", "日常", "听写", "背诵", "班干加分", "考试加分"])
        current_cat = old.get("category", "")
        index = 0
        if current_cat:
            try:
                index = ["日常", "听写", "背诵", "班干加分", "考试加分"].index(current_cat) + 1
            except ValueError:
                index = 0
        category_combo.setCurrentIndex(index)
        layout.addRow("匹配类别：", category_combo)
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addRow(btn_box)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name = name_edit.text().strip()
            if not name:
                show_toast(self, "名称不能为空", "error")
                return
            try:
                score = float(score_edit.text().strip())
            except:
                show_toast(self, "分数须为数字", "error")
                return
            if any(i != row and r["name"] == name for i, r in enumerate(self.reasons)):
                show_toast(self, "已存在同名事由", "warning")
                return
            type_ = "+" if type_plus.isChecked() else "-"
            category = category_combo.currentText()
            if category == "（不匹配）":
                category = ""
            self.reasons[row] = {"name": name, "type": type_, "score": score, "category": category}
            self.save_and_refresh()

    def delete_reason(self):
        from ui.notifications import show_toast
        row = self.table.currentRow()
        if row < 0:
            show_toast(self, "请先选择一条事由", "warning")
            return
        if QMessageBox.question(self, "确认删除", f"确定要删除事由“{self.reasons[row]['name']}”吗？",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            del self.reasons[row]
            self.save_and_refresh()

    def save_and_refresh(self):
        from app.config import load_config, save_config
        cfg = load_config()
        # 确保所有事由都有 category 字段
        for r in self.reasons:
            if "category" not in r:
                r["category"] = ""
        cfg["custom_reasons"] = self.reasons
        save_config(cfg)
        self.load_data()
        self.app.refresh_input_reasons()
class StudentSelectionDialog(QDialog):
    """从班级名单中选择学生（支持搜索、多选），按学号排序，已选成员置顶并高亮"""
    def __init__(self, parent, stu_df, id_to_name, selected_ids=None):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        _c = get_theme_colors()
        self.stu_df = stu_df
        self.id_to_name = id_to_name
        self.selected_ids = set(selected_ids or [])
        self.result_ids = []
        self.setWindowTitle("选择学生")
        self.resize(500, 450)
        self.setStyleSheet(DIALOG_STYLE + f"""
            QListWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 8px;
                outline: none;
            }}
            QListWidget::item {{
                padding: 6px;
                border-bottom: 1px solid {_c['border']};
                color: {_c['fg']};
            }}
            QListWidget::item:selected {{
                background: #64B5F6;
                color: #FFFFFF;
                font-weight: bold;
                border-left: 3px solid #42A5F5;
            }}
            QListWidget::item:hover {{
                background: {_c['bg_card']};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # 搜索框
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("搜索："))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入学号或姓名")
        self.search_edit.textChanged.connect(self.filter_students)
        search_layout.addWidget(self.search_edit)
        layout.addLayout(search_layout)

        # 学生列表（多选）
        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        layout.addWidget(self.list_widget)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept_selection)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # 加载所有学生并按学号排序
        self.all_students = []
        for _, row in stu_df.iterrows():
            sid = str(row["学号"])
            name = row["姓名"]
            self.all_students.append((sid, name))
        self.all_students.sort(key=lambda x: int(x[0]))

        self.filter_students()

    def filter_students(self):
        """根据搜索关键字过滤，并将已选成员置顶"""
        keyword = self.search_edit.text().strip().lower()
        matched = []
        for sid, name in self.all_students:
            if keyword and keyword not in sid.lower() and keyword not in name.lower():
                continue
            matched.append((sid, name))
        # 分离已选和未选
        selected = [item for item in matched if item[0] in self.selected_ids]
        unselected = [item for item in matched if item[0] not in self.selected_ids]
        sorted_items = selected + unselected
        self.list_widget.clear()
        for sid, name in sorted_items:
            item = QListWidgetItem(f"{sid}  {name}")
            item.setData(Qt.ItemDataRole.UserRole, sid)
            if sid in self.selected_ids:
                item.setSelected(True)
            self.list_widget.addItem(item)

    def accept_selection(self):
        selected_items = self.list_widget.selectedItems()
        self.result_ids = [item.data(Qt.ItemDataRole.UserRole) for item in selected_items]
        self.accept()
class CategoryEditDialog(QDialog):
    """编辑类别、成员、加分的对话框"""
    def __init__(self, parent, category_data, stu_df, id_to_name):
        """
        category_data: dict with keys "category", "members" (list of student ids), "bonus"
        """
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.parent = parent
        self.stu_df = stu_df
        self.id_to_name = id_to_name
        self.category_data = category_data.copy()
        self.result = None   # 返回修改后的数据

        self.setWindowTitle("编辑条目")
        self.resize(450, 280)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # 类别名称
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self.category_edit = QLineEdit(self.category_data.get("category", ""))
        form_layout.addRow("类别名称：", self.category_edit)

        # 成员（显示已选学生）
        self.member_display = QLabel()
        self.member_display.setWordWrap(True)
        self.member_display.setStyleSheet("color: #A0A0A0; border: 1px solid #3A3A4A; border-radius: 6px; padding: 6px;")
        self.update_member_display()
        member_btn = QPushButton("选择成员")
        member_btn.clicked.connect(self.choose_members)
        member_layout = QHBoxLayout()
        member_layout.addWidget(self.member_display, stretch=1)
        member_layout.addWidget(member_btn)
        form_layout.addRow("成员：", member_layout)

        # 加分
        self.bonus_edit = QSpinBox()
        self.bonus_edit.setRange(-999, 999)
        self.bonus_edit.setValue(self.category_data.get("bonus", 0))
        form_layout.addRow("加分：", self.bonus_edit)

        layout.addLayout(form_layout)

        # 按钮
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.accept_changes)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def choose_members(self):
        """弹出学生选择对话框，多选"""
        from ui.notifications import show_toast
        if self.stu_df is None or self.stu_df.empty:
            show_toast(self, "请先加载班级名单", "error")
            return
        current_ids = set(self.category_data.get("members", []))
        dialog = StudentSelectionDialog(self, self.stu_df, self.id_to_name, selected_ids=current_ids)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.category_data["members"] = dialog.result_ids
            self.update_member_display()

    def update_member_display(self):
        """更新成员显示标签，按学号排序"""
        ids = self.category_data.get("members", [])
        if not ids:
            self.member_display.setText("（无）")
            return
        # 按学号数字排序
        sorted_ids = sorted(ids, key=lambda x: int(x))
        names = []
        for sid in sorted_ids:
            name = self.id_to_name.get(sid, sid)
            names.append(f"{name}（{sid}）")
        self.member_display.setText("、".join(names))

    def accept_changes(self):
        from ui.notifications import show_toast
        category = self.category_edit.text().strip()
        if not category:
            show_toast(self, "类别名称不能为空", "error")
            return
        bonus = self.bonus_edit.value()
        self.result = {
            "category": category,
            "members": self.category_data.get("members", []),
            "bonus": bonus
        }
        self.accept()
