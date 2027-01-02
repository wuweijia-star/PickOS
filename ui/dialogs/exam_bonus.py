# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""考试加分与名次设置大对话框"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QCheckBox, QFormLayout, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QDialogButtonBox,
    QVBoxLayout, QHBoxLayout,
    QSpinBox,
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QMessageBox,
    QDialog, QDialogButtonBox
)
from PyQt6.QtCore import (Qt)
from datetime import datetime
import pandas as pd


# 考试加分弹窗
class ExamBonusDialog(QDialog):
    def __init__(self, parent, current_data, previous_data, stu_df, id_to_name):
        from app.theme import get_theme_colors
        from app.config import get_custom_subjects, load_config, resolve_subject_column
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        _c = get_theme_colors()
        self.parent = parent
        self.current_data = current_data
        self.previous_data = previous_data
        self.stu_df = stu_df
        self.id_to_name = id_to_name
        self.setWindowTitle("🎯 考试加分规则")
        self.resize(750, 600)
        self.setStyleSheet(DIALOG_STYLE + f"""
            QListWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 8px;
                padding: 4px;
                outline: none;
                color: {_c['fg']};
            }}
            QListWidget::item {{
                padding: 6px 10px;
                border-radius: 4px;
            }}
            QListWidget::item:selected {{
                background: {_c['bg_card']};
                color: {_c['fg_bright']};
            }}
            QListWidget::item:hover {{
                background: {_c['bg_card']};
            }}
            QSpinBox {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                color: {_c['fg']};
                padding: 4px 8px;
            }}
            QSpinBox:focus {{
                border: 2px solid #64B5F6;
            }}
            QComboBox {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {_c['fg']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {_c['fg_dim']};
                margin-right: 6px;
            }}
            QComboBox QAbstractItemView {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 14px;
            }}
            QPushButton {{
                border-radius: 10px;
                padding: 8px 20px;
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #64B5F6,stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: 1px solid rgba(100,181,246,0.3);
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #42A5F5,stop:1 #1E88E5);
            }}
            QPushButton:pressed {{
                background: #1E88E5;
            }}
            QPushButton:disabled {{
                background: #555555;
                color: #888888;
            }}
        """)

        self.rules = load_config().get("exam_bonus_rules", [])
        # 以前这两类叫“进步排名/退步排名”，现在改口叫排行榜了，老规则读进来顺手换个名，
        # 免得谁存好的设置一夜之间变成不认识的类型
        _rename_old = {"进步排名": "进步排行榜", "退步排名": "退步排行榜"}
        for _r in self.rules:
            if _r.get("type") in _rename_old:
                _r["type"] = _rename_old[_r["type"]]
        # 按用户配置生成科目列
        self.subject_columns = []
        for subj in get_custom_subjects():
            col = resolve_subject_column(subj, self.current_data.columns)
            if col is not None:
                self.subject_columns.append(col)
        if not self.subject_columns:
            
            self.subject_columns = [s["name"] for s in get_custom_subjects()]
        self.selected_rule_index = -1

        self.build_ui()
        self.refresh_list()

    def build_ui(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        info = QLabel("定义加减分规则：按名次范围或按间隔（从第几名起、每多少名一档）给学生加分，分数填负数就是扣分")
        info.setWordWrap(True)
        info.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 14px;")
        layout.addWidget(info)

        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        add_btn = QPushButton("➕ 新增")
        add_btn.clicked.connect(self.add_rule)
        edit_btn = QPushButton("✏️ 编辑")
        edit_btn.clicked.connect(self.edit_rule)
        delete_btn = QPushButton("🗑️ 删除")
        delete_btn.clicked.connect(self.delete_rule)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)
        submit_btn = QPushButton("📤 提交加分")
        submit_btn.clicked.connect(self.submit_bonus)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        action_layout.addWidget(submit_btn)
        action_layout.addStretch()
        action_layout.addWidget(close_btn)
        layout.addLayout(action_layout)

    def refresh_list(self):
        self.list_widget.clear()
        for i, rule in enumerate(self.rules):
            desc = self.rule_description(rule)
            item = QListWidgetItem(desc)
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.list_widget.addItem(item)
        if 0 <= self.selected_rule_index < len(self.rules):
            self.list_widget.setCurrentRow(self.selected_rule_index)

    @staticmethod
    def rule_mode(rule):
        # 之前存的规则里没有 mode 这个字段，一律当作按范围，老配置不能因此失效
        return rule.get("mode", "range")

    @staticmethod
    def interval_points(rule, value):
        """间隔模式：先数这名落在第几档，起始分加逐档累进（分数填负就是扣分）"""
        step = int(rule.get("interval_size", 10) or 0)
        if step <= 0:
            return 0
        try:
            v = float(value)
        except (TypeError, ValueError):
            return 0
        if v <= 0:
            return 0
        # 起点默认第1名；进步退步那几类里这个数就是门槛，幅度没跨过就不计档
        start = int(rule.get("interval_start", 1) or 1)
        if start < 1:
            start = 1
        if v < start:
            return 0
        step_score = int(rule["score"])
        tiers = int((v - start) // step) + 1
        if rule.get("interval_base") is not None:
            # 单独指定了起始分：第一档就发这个数，往后每档再累加每档分数
            pts = int(rule["interval_base"]) + (tiers - 1) * step_score
        else:
            # 没勾起始分，就还是老算法：档数直接乘以每档分数
            pts = tiers * step_score
        cap = int(rule.get("interval_cap", 0) or 0)
        # 封顶只压绝对值，别把扣分压成正数
        if cap > 0 and abs(pts) > cap:
            pts = cap if pts > 0 else -cap
        return pts

    def rule_description(self, rule):
        type_map = {
            "赋分总分": "总分",
            "赋分校名": "校名",
            "赋分班名": "班名",
            "进步排行榜": "进步排行",
            "退步排行榜": "退步排行",
            "按进步名次": "进步名次",
            "按退步名次": "退步名次",
            "单科王": "单科王"
        }
        type_str = type_map.get(rule["type"], rule["type"])
        score = rule["score"]
        # 负数就老老实实写成 -5分，看着比 +(-5) 顺眼多了
        score_str = f"+{score}" if score > 0 else f"{score}"
        subject = rule.get("subject", "所有科目")
        if subject == "all":
            subject = "所有科目"
        if self.rule_mode(rule) == "interval":
            step = rule.get("interval_size", 10)
            start = int(rule.get("interval_start", 1) or 1)
            # 起点不是第1名的话写清楚，不然隔年翻回来看不出分是从哪一档开始算的
            head = f"从第{start}名起" if start > 1 else ""
            base = rule.get("interval_base")
            if base is not None:
                b = int(base)
                base_str = f"+{b}" if b > 0 else f"{b}"
                tail = f"{head}每{step}名（分）一档，起始{base_str}分、往后每档{score_str}分"
            else:
                tail = f"{head}每{step}名（分）一档，每档{score_str}分"
            desc = f"{type_str} {tail}"
            cap = rule.get("interval_cap", 0)
            if cap:
                desc += f"（封顶{cap}分）"
            if rule["type"] == "单科王":
                desc = f"单科王({subject}) {desc}"
            return desc
        start = rule["range_start"]
        end = rule["range_end"]
        if rule["type"] == "单科王":
            return f"单科王({subject}) {start}~{end} 名 → {score_str}分"
        return f"{type_str} {start}~{end} 名（分） → {score_str}分"

    def on_item_clicked(self, item):
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is not None:
            self.selected_rule_index = idx

    def get_selected_index(self):
        cur = self.list_widget.currentRow()
        if cur < 0:
            QMessageBox.warning(self, "提示", "请先选择一条规则")
            return None
        return cur

    def add_rule(self):
        self.edit_rule_impl(-1)

    def edit_rule(self):
        idx = self.get_selected_index()
        if idx is None:
            return
        self.edit_rule_impl(idx)

    def delete_rule(self):
        idx = self.get_selected_index()
        if idx is None:
            return
        if QMessageBox.question(self, "确认删除", f"确定删除规则“{self.rule_description(self.rules[idx])}”吗？",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            del self.rules[idx]
            self.selected_rule_index = -1
            self.save_rules()
            self.refresh_list()

    def edit_rule_impl(self, idx):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("编辑规则" if idx >= 0 else "新增规则")
        dialog.resize(480, 430)
        dialog.setStyleSheet(DIALOG_STYLE + f"""
            QSpinBox {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                color: {_c['fg']};
                padding: 4px 8px;
            }}
            QSpinBox:focus {{
                border: 2px solid #64B5F6;
            }}
            QComboBox {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                border-radius: 6px;
                padding: 6px 10px;
                color: {_c['fg']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {_c['fg_dim']};
                margin-right: 6px;
            }}
            QComboBox QAbstractItemView {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border_light']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 14px;
            }}
            QDialogButtonBox QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #64B5F6,stop:1 #42A5F5);
                border-radius: 8px;
                padding: 6px 18px;
                color: white;
                font-weight: 600;
                border: none;
            }}
            QDialogButtonBox QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #42A5F5,stop:1 #1E88E5);
            }}
            QDialogButtonBox QPushButton:pressed {{
                background: #1E88E5;
            }}
        """)

        layout = QFormLayout(dialog)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(14)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # 类型
        type_combo = QComboBox()
        type_combo.addItems(["赋分总分", "赋分校名", "赋分班名", "进步排行榜", "退步排行榜", "按进步名次", "按退步名次", "单科王"])
        type_combo.setCurrentText("赋分校名")
        layout.addRow("类型：", type_combo)

        # 科目
        subject_container = QWidget()
        subject_layout = QHBoxLayout(subject_container)
        subject_layout.setContentsMargins(0, 0, 0, 0)
        subject_combo = QComboBox()
        subject_options = ["所有科目"] + self.subject_columns
        subject_combo.addItems(subject_options)
        subject_layout.addWidget(subject_combo)
        subject_container.setVisible(False)  # 初始隐藏
        layout.addRow("科目：", subject_container)

        # 方式：按范围是以前的老机制，按间隔是每隔多少名累进一档
        mode_combo = QComboBox()
        mode_combo.addItems(["按范围", "按间隔"])
        layout.addRow("方式：", mode_combo)

        # 范围
        range_container = QWidget()
        range_layout = QHBoxLayout(range_container)
        range_layout.setContentsMargins(0, 0, 0, 0)
        range_start = QSpinBox()
        range_start.setRange(-9999, 9999)
        range_start.setValue(1)
        range_end = QSpinBox()
        range_end.setRange(-9999, 9999)
        range_end.setValue(10)
        range_layout.addWidget(QLabel("从"))
        range_layout.addWidget(range_start)
        range_layout.addWidget(QLabel("到"))
        range_layout.addWidget(range_end)
        layout.addRow("范围（名次/分数）：", range_container)

        # 间隔：从第几名开始、每隔多少名一档、起始分要不要单独定、最多加减到多少分
        interval_container = QWidget()
        interval_box = QVBoxLayout(interval_container)
        interval_box.setContentsMargins(0, 0, 0, 0)
        interval_box.setSpacing(8)
        interval_row1 = QHBoxLayout()
        interval_row1.setContentsMargins(0, 0, 0, 0)
        interval_start = QSpinBox()
        interval_start.setRange(1, 9999)
        interval_start.setValue(1)
        interval_size = QSpinBox()
        interval_size.setRange(1, 9999)
        interval_size.setValue(10)
        interval_row1.addWidget(QLabel("从第"))
        interval_row1.addWidget(interval_start)
        interval_row1.addWidget(QLabel("名起，每隔"))
        interval_row1.addWidget(interval_size)
        interval_row1.addWidget(QLabel("名（分）一档"))
        interval_row1.addStretch()
        interval_row2 = QHBoxLayout()
        interval_row2.setContentsMargins(0, 0, 0, 0)
        interval_base_check = QCheckBox("单独定起始分")
        interval_base = QSpinBox()
        interval_base.setRange(-999, 999)
        interval_base.setValue(0)
        # 不勾选就不参与计算，跟以前的行为保持一致
        interval_base.setEnabled(False)
        interval_cap = QSpinBox()
        interval_cap.setRange(0, 9999)
        interval_cap.setValue(0)
        interval_row2.addWidget(interval_base_check)
        interval_row2.addWidget(QLabel("起始"))
        interval_row2.addWidget(interval_base)
        interval_row2.addWidget(QLabel("分，最多"))
        interval_row2.addWidget(interval_cap)
        interval_row2.addWidget(QLabel("分（0=不限）"))
        interval_row2.addStretch()
        interval_box.addLayout(interval_row1)
        interval_box.addLayout(interval_row2)
        interval_container.setVisible(False)
        layout.addRow("间隔设置：", interval_container)

        # 分数（可以填负数，填负数就是扣分）
        score_spin = QSpinBox()
        score_spin.setRange(-999, 999)
        score_spin.setValue(5)
        score_label = QLabel("加减分数：")
        layout.addRow(score_label, score_spin)

        # 填充数据
        if idx >= 0:
            rule = self.rules[idx]
            type_combo.setCurrentText(rule["type"])
            if self.rule_mode(rule) == "interval":
                mode_combo.setCurrentText("按间隔")
                interval_size.setValue(max(1, int(rule.get("interval_size", 10) or 10)))
                interval_start.setValue(max(1, int(rule.get("interval_start", 1) or 1)))
                interval_cap.setValue(max(0, int(rule.get("interval_cap", 0) or 0)))
                # 老规则里压根没有 interval_base 这个键，读不到就不勾，别把人家存好的设置弄丢
                if rule.get("interval_base") is not None:
                    interval_base_check.setChecked(True)
                    interval_base.setValue(int(rule["interval_base"]))
            else:
                mode_combo.setCurrentText("按范围")
            if rule["type"] == "单科王":
                subj = rule.get("subject", "所有科目")
                if subj == "all":
                    subj = "所有科目"
                subject_combo.setCurrentText(subj)
                subject_container.setVisible(True)
                range_start.setValue(1)
                range_end.setValue(1)
                range_start.setEnabled(False)
                range_end.setEnabled(False)
            else:
                range_start.setValue(rule["range_start"])
                range_end.setValue(rule["range_end"])
                range_start.setEnabled(True)
                range_end.setEnabled(True)
            score_spin.setValue(rule["score"])

        # 类型 / 方式切换逻辑
        def apply_mode(text=None):
            is_interval = mode_combo.currentText() == "按间隔"
            range_container.setVisible(not is_interval)
            interval_container.setVisible(is_interval)
            # 同一个分数框，按范围时是整段加的分，按间隔时是一档一档累加的分
            score_label.setText("每档分数（可为负）：" if is_interval else "加减分数（可为负）：")

        def on_type_changed(text):
            if text == "单科王":
                subject_container.setVisible(True)
                range_start.setValue(1)
                range_end.setValue(1)
                range_start.setEnabled(False)
                range_end.setEnabled(False)
            else:
                subject_container.setVisible(False)
                range_start.setEnabled(True)
                range_end.setEnabled(True)
        def on_base_check_changed(checked):
            # 起始分默认跟着每档分数走，想另起一个数才勾上这个框
            interval_base.setEnabled(checked)

        type_combo.currentTextChanged.connect(on_type_changed)
        mode_combo.currentTextChanged.connect(apply_mode)
        interval_base_check.toggled.connect(on_base_check_changed)
        apply_mode()

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addRow(btn_box)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            rule_type = type_combo.currentText()
            is_interval = mode_combo.currentText() == "按间隔"
            new_rule = {
                "type": rule_type,
                "mode": "interval" if is_interval else "range",
                "range_start": range_start.value(),
                "range_end": range_end.value(),
                "interval_size": interval_size.value(),
                "interval_start": interval_start.value(),
                "interval_cap": interval_cap.value(),
                "score": score_spin.value()
            }
            if is_interval and interval_base_check.isChecked():
                # 只在勾了的时候落这个键，没勾就留空，让档数直接乘每档分数
                new_rule["interval_base"] = interval_base.value()
            if rule_type == "单科王":
                subj = subject_combo.currentText()
                new_rule["subject"] = "all" if subj == "所有科目" else subj
                # 固定范围1~1
                new_rule["range_start"] = 1
                new_rule["range_end"] = 1
                # 单科王本来就只占第一档，起点写大了这名就白瞎了，这里直接按住
                new_rule["interval_start"] = 1
            elif not is_interval:
                if new_rule["range_start"] > new_rule["range_end"]:
                    new_rule["range_start"], new_rule["range_end"] = new_rule["range_end"], new_rule["range_start"]

            if idx >= 0:
                self.rules[idx] = new_rule
            else:
                self.rules.append(new_rule)
            self.save_rules()
            self.refresh_list()

    def save_rules(self):
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["exam_bonus_rules"] = self.rules
        save_config(cfg)

    def submit_bonus(self):
        
        from app.config import load_config
        if self.current_data is None or self.current_data.empty:
            QMessageBox.warning(self, "错误", "请先导入本次考试成绩")
            return
        if not self.rules:
            QMessageBox.warning(self, "提示", "没有定义任何规则，请先新增")
            return
        # 准备数据
        current = self.current_data.copy()
        current["学号"] = current["学号"].astype(str)
        previous = None
        if self.previous_data is not None and not self.previous_data.empty:
            previous = self.previous_data.copy()
            previous["学号"] = previous["学号"].astype(str)
        # 合并数据
        if previous is not None:
            merged = pd.merge(current, previous, on="学号", how="outer", suffixes=("_本次", "_上次"))
            merged["姓名"] = merged["姓名_本次"].fillna(merged["姓名_上次"])
            for col in ["赋分总分", "赋分校名", "赋分班名"]:
                if col + "_本次" in merged.columns:
                    merged[col] = merged[col + "_本次"]
                if col + "_上次" in merged.columns:
                    merged[col] = merged[col].fillna(merged[col + "_上次"])
        else:
            merged = current.copy()
            merged["姓名"] = merged["姓名"]
            for col in ["赋分总分", "赋分校名", "赋分班名"]:
                if col not in merged.columns:
                    merged[col] = None
        # 检查进步/退步规则是否需要上次数据
        has_progress_rule = any(r["type"] in ["进步排行榜", "退步排行榜", "按进步名次", "按退步名次"] for r in self.rules)
        if has_progress_rule and previous is None:
            if QMessageBox.question(self, "提示", "缺少上次考试数据，进步/退步规则将无效。是否继续？",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.No:
                return
        # 读取配置，获取排名依据
        cfg = load_config()
        rank_by = cfg.get("overview_rank_by", "赋分班名")
        if rank_by == "赋分总分":
            diff_col = "_diff_total"
        elif rank_by == "赋分校名":
            diff_col = "_diff_school"
        else:
            diff_col = "_diff_class"
        # 预计算差值（用于进步/退步规则）
        if has_progress_rule and previous is not None:
            merged["_diff_total"] = (
                pd.to_numeric(merged["赋分总分_本次"], errors='coerce') -
                pd.to_numeric(merged["赋分总分_上次"], errors='coerce')
            )
            merged["_diff_school"] = -(
                pd.to_numeric(merged["赋分校名_本次"], errors='coerce') -
                pd.to_numeric(merged["赋分校名_上次"], errors='coerce')
            )
            merged["_diff_class"] = -(
                pd.to_numeric(merged["赋分班名_本次"], errors='coerce') -
                pd.to_numeric(merged["赋分班名_上次"], errors='coerce')
            )
            # 预计算单科王
        subject_top_students = {}
        for subj in self.subject_columns:
            # 尝试查找原始列名或带本次的列名
            col_candidates = [subj, subj + "_本次"]
            col = None
            for c in col_candidates:
                if c in merged.columns:
                    col = c
                    break
            if col is None:
                continue
            scores = pd.to_numeric(merged[col], errors='coerce')
            if not scores.isna().all():
                max_score = scores.max()
                top_students = merged[scores == max_score]["学号"].tolist()
                subject_top_students[subj] = top_students
        #预计算进步/退步并列名单
        cfg = load_config()
        rank_by = cfg.get("overview_rank_by", "赋分班名")  # 默认使用赋分班名
        if rank_by == "赋分总分":
            diff_col = "_diff_total"
        elif rank_by == "赋分校名":
            diff_col = "_diff_school"
        else:
            diff_col = "_diff_class"
        has_progress_rule = any(r["type"] in ["进步排行榜", "退步排行榜", "按进步名次", "按退步名次"] for r in self.rules)
        prog_top_students = set()   # 存放进步前名的学号
        reg_top_students = set()    # 存放退步前名的学号
        if has_progress_rule and previous is not None:
            for rule in self.rules:
                rule_type = rule["type"]
                # “按名次”那两类是拿幅度直接比区间，不跟前几名较劲，这里只管排行榜两类
                if rule_type not in ["进步排行榜", "退步排行榜"]:
                    continue
                # 间隔模式不看前几名，改成按进步幅度逐档算（起点那格当门槛），这里直接跳过
                if self.rule_mode(rule) != "range":
                    continue
                n = rule["range_end"]
                if n <= 0:
                    n = 5
                diff_list = []
                for _, row in merged.iterrows():
                    stu_id = str(row["学号"])
                    if pd.isna(stu_id):
                        continue
                    diff_val = row.get(diff_col, None)
                    if pd.isna(diff_val):
                        continue
                    if rule_type == "进步排行榜":
                        if diff_val > 0:
                            diff_list.append((stu_id, diff_val))
                    else:
                        if diff_val < 0:
                            diff_list.append((stu_id, -diff_val))
                if not diff_list:
                    continue
                diff_list.sort(key=lambda x: x[1], reverse=True)
                if len(diff_list) > n:
                    threshold = diff_list[n-1][1]
                    top_ids = [sid for sid, val in diff_list if val >= threshold]
                else:
                    top_ids = [sid for sid, _ in diff_list]
                if rule_type == "进步排行榜":
                    prog_top_students.update(top_ids)
                else:
                    reg_top_students.update(top_ids)

        valid_current_ids = set(current["学号"].astype(str))
        bonus_list = []
        # 遍历每条规则，运行时防护 start>end
        for rule in self.rules:
            if rule["range_start"] > rule["range_end"]:
                rule["range_start"], rule["range_end"] = rule["range_end"], rule["range_start"]

        def get_numeric_value(row, candidates):
            for col in candidates:
                if col not in row:
                    continue
                val = row[col]
                if val is None:
                    continue
                if isinstance(val, (int, float)):
                    return float(val)
                try:
                    return float(val)
                except (ValueError, TypeError):
                    continue
            return None

        for _, row in merged.iterrows():
            stu_id = str(row["学号"])
            # 过滤：只处理本次成绩存在的学生，跳过outer合并带入的旧学生
            if stu_id not in valid_current_ids:
                continue
            name = row.get("姓名", self.id_to_name.get(stu_id, ""))
            if not name:
                continue
            total = 0
            rule_descs = []

            # 动态组装候选字段，区分是否merge过
            if previous is not None:
                cand_total = ["赋分总分_本次", "赋分总分", "总分", "总成绩", "总分（赋分）"]
                cand_school = ["赋分校名_本次", "赋分校名", "校名次", "校排名", "校名", "学校排名"]
                cand_class = ["赋分班名_本次", "赋分班名", "班名次", "班排名", "班级排名", "班名"]
            else:
                cand_total = ["赋分总分", "总分", "总成绩", "总分（赋分）"]
                cand_school = ["赋分校名", "校名次", "校排名", "校名", "学校排名"]
                cand_class = ["赋分班名", "班名次", "班排名", "班级排名", "班名"]

            for rule in self.rules:
                rule_type = rule["type"]
                r_start = rule["range_start"]
                r_end = rule["range_end"]
                score = rule["score"]
                by_interval = self.rule_mode(rule) == "interval"

                value = None
                if rule_type == "赋分总分":
                    value = get_numeric_value(row, cand_total)
                elif rule_type == "赋分校名":
                    value = get_numeric_value(row, cand_school)
                elif rule_type == "赋分班名":
                    value = get_numeric_value(row, cand_class)
                elif rule_type == "进步排行榜":
                    if by_interval:
                        # 每进步多少名加一档，进步35名、间隔10名就是3档
                        diff_val = row.get(diff_col, None)
                        if diff_val is None or pd.isna(diff_val) or diff_val <= 0:
                            continue
                        value = float(diff_val)
                    else:
                        if stu_id in prog_top_students:
                            total += score
                            rule_descs.append(self.rule_description(rule))
                        continue
                elif rule_type == "退步排行榜":
                    if by_interval:
                        diff_val = row.get(diff_col, None)
                        if diff_val is None or pd.isna(diff_val) or diff_val >= 0:
                            continue
                        value = float(-diff_val)
                    else:
                        if stu_id in reg_top_students:
                            total += score
                            rule_descs.append(self.rule_description(rule))
                        continue
                elif rule_type in ("按进步名次", "按退步名次"):
                    # 跟排行榜的区别就在这儿：不问谁进步得最猛，只看这名自己动了多少名
                    # 取的还是差值列，所以设置里进退步依据换成总分、校名还是班名，它跟着一起变
                    diff_val = row.get(diff_col, None)
                    if rule_type == "按进步名次":
                        if diff_val is None or pd.isna(diff_val) or diff_val <= 0:
                            continue
                        value = float(diff_val)
                    else:
                        # 退步本身是负增长，翻成正数当幅度，填范围时就不用让人写负数了
                        if diff_val is None or pd.isna(diff_val) or diff_val >= 0:
                            continue
                        value = float(-diff_val)
                elif rule_type == "单科王":
                    subject = rule.get("subject", "")
                    if subject == "all":
                        for subj in self.subject_columns:
                            if subj in subject_top_students and stu_id in subject_top_students[subj]:
                                total += score
                                rule_descs.append(f"单科王({subj})")
                        continue
                    else:
                        if subject in subject_top_students:
                            if stu_id in subject_top_students[subject]:
                                value = 1
                            else:
                                continue
                        else:
                            continue
                if value is None:
                    continue
                if by_interval:
                    gained = self.interval_points(rule, value)
                    if gained:
                        total += gained
                        rule_descs.append(self.rule_description(rule))
                elif r_start <= value <= r_end:
                    total += score
                    rule_descs.append(self.rule_description(rule))

            if total != 0:
                bonus_list.append((stu_id, name, total, rule_descs))

        if not bonus_list:
            QMessageBox.information(self, "提示", "没有学生符合任何规则，无需加减分")
            return
        self.show_confirm_dialog(bonus_list)

    def show_confirm_dialog(self, bonus_list):
        """显示加分确认表格"""
        from ui.widgets.scrolling_header import install_scrolling_header
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("确认加分明细")
        dialog.resize(750, 450)
        dialog.setStyleSheet(DIALOG_STYLE + f"""
            QTableWidget {{
                background: {_c['bg']};
                alternate-background-color: {_c['bg_alt']};
                gridline-color: {_c['border']};
                border-radius: 8px;
                border: 1px solid {_c['border']};
                selection-background-color: #64B5F6;
                selection-color: white;
            }}
            QTableWidget::item {{
                padding: 6px;
                color: {_c['fg']};
            }}
            QTableWidget::item:selected {{
                background: #64B5F6;
                color: white;
            }}
            QHeaderView::section {{
                background: {_c['bg_card']};
                padding: 6px;
                border: none;
                font-weight: 600;
                color: {_c['fg_dim']};
                border-bottom: 2px solid {_c['border']};
            }}
            QPushButton {{
                border-radius: 8px;
                padding: 6px 18px;
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #64B5F6,stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: none;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #42A5F5,stop:1 #1E88E5);
            }}
            QPushButton:pressed {{
                background: #1E88E5;
            }}
            QPushButton#cancelBtn {{
                background: #555555;
            }}
            QPushButton#cancelBtn:hover {{
                background: #6A6A7A;
            }}
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        add_cnt = sum(1 for x in bonus_list if x[2] > 0)
        cut_cnt = len(bonus_list) - add_cnt
        label = QLabel(f"共 {len(bonus_list)} 名学生涉及加减分（加分 {add_cnt} 人，扣分 {cut_cnt} 人），请确认：")
        label.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
        layout.addWidget(label)

        table = QTableWidget()
        install_scrolling_header(table)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["学号", "姓名", "加减分", "规则"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setRowCount(len(bonus_list))
        for i, (sid, name, score, descs) in enumerate(bonus_list):
            table.setItem(i, 0, QTableWidgetItem(sid))
            table.setItem(i, 1, QTableWidgetItem(name))
            table.setItem(i, 2, QTableWidgetItem(f"{score:+d}分"))
            table.setItem(i, 3, QTableWidgetItem("；".join(descs)))
        layout.addWidget(table)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(dialog.reject)
        ok_btn = QPushButton("✅ 确认提交")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.commit_bonus(bonus_list)

    def commit_bonus(self, bonus_list):
        """实际写入积分（分数带符号，负数表示扣分）"""
        from ui.notifications import show_toast
        from core.scores import save_score_record
        date_str = datetime.now().strftime("%Y-%m-%d")
        success = 0
        add_cnt = 0
        cut_cnt = 0
        for sid, name, score, descs in bonus_list:
            # 变动类型得跟分数符号对上，不然手工翻记录的人要被绕晕
            op = "-" if score < 0 else "+"
            note = ("考试扣分：" if score < 0 else "考试加分：") + "；".join(descs)
            ok, _ = save_score_record(sid, name, date_str, op, "考试加分", score, note, assign_score=None)
            if ok:
                success += 1
                if score < 0:
                    cut_cnt += 1
                else:
                    add_cnt += 1
        show_toast(self.parent.app, f"已为 {success} 名学生记入考试加减分（加分 {add_cnt} 人，扣分 {cut_cnt} 人）", "success")
        # 刷新排行榜就照班干加分那处的老写法来，别再拍脑袋编方法名（上回编了个不存在的，直接崩给用户看了）
        # 分是实打实写进去了的，刷新只是让界面好看点，万一这边出岔子也不能连累提交，所以套个 try 兜住
        try:
            mw = getattr(self.parent, 'app', None)
            if mw is not None and hasattr(mw, 'refresh_ranking'):
                mw.refresh_ranking()
        except Exception as _e:
            print(f"排行榜刷新没跟上，不影响已提交的分数：{_e}")
        self.accept()
