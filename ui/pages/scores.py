# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""成绩页：录入、编辑与统计"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QFileDialog, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt)
from qfluentwidgets import (
    TitleLabel
)
import os
import pandas as pd


# 成绩总览界面
class ScoreInterface(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.app = parent
        self.setObjectName("scoreInterface")
        self.current_data = None
        self.previous_data = None
        self.current_exam = "本次"
        self.build_ui()
        self.load_saved_data()

    def build_ui(self):
        from ui.widgets.scrolling_header import install_scrolling_header
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        top = QHBoxLayout()
        title = TitleLabel("📊 成绩总览", self)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: {_c['fg']};")
        top.addWidget(title)
        top.addStretch()

        top.addWidget(QLabel("考试："))
        self.exam_combo = QComboBox()
        self.exam_combo.addItems(["本次考试", "上次考试", "总览"])
        self.exam_combo.currentTextChanged.connect(self.on_exam_changed)
        top.addWidget(self.exam_combo)

        import_btn = QPushButton("📂 导入成绩")
        import_btn.clicked.connect(self.import_score_file)
        import_btn.setFixedWidth(180)
        top.addWidget(import_btn)

        bonus_btn = QPushButton("🎯 考试加分")
        bonus_btn.clicked.connect(self.open_bonus_dialog)
        bonus_btn.setFixedWidth(180)
        top.addWidget(bonus_btn)

        clear_btn = QPushButton("🗑️ 清空当前")
        clear_btn.clicked.connect(self.clear_current)
        clear_btn.setFixedWidth(180)
        top.addWidget(clear_btn)

        layout.addLayout(top)

        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        # 统计信息标签
        self.stats_label = QLabel("暂无数据")
        self.stats_label.setStyleSheet("color: #A0A0B0; font-size: 15px;")
        self.stats_label.setWordWrap(True)
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.stats_label)

        # 单科王标签
        champion_layout = QHBoxLayout()
        champion_layout.setContentsMargins(0, 0, 0, 0)
        self.subject_champions_label = QLabel("")
        self.subject_champions_label.setStyleSheet("color: #A0A0B0; font-size: 14px;")
        self.subject_champions_label.setWordWrap(True)
        self.subject_champions_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        champion_layout.addWidget(self.subject_champions_label)
        champion_layout.setStretch(0, 1)
        layout.addLayout(champion_layout)

        back_btn = QPushButton("🔙 返回主菜单")
        back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def load_saved_data(self):
        from app.constants import CURRENT_SCORES_FILE, PREVIOUS_SCORES_FILE
        if os.path.exists(CURRENT_SCORES_FILE):
            try:
                df = pd.read_csv(CURRENT_SCORES_FILE, encoding="utf-8-sig")
                if not df.empty:
                    self.current_data = df
                else:
                    self.current_data = None
            except:
                self.current_data = None
        else:
            self.current_data = None

        if os.path.exists(PREVIOUS_SCORES_FILE):
            try:
                df = pd.read_csv(PREVIOUS_SCORES_FILE, encoding="utf-8-sig")
                if not df.empty:
                    self.previous_data = df
                else:
                    self.previous_data = None
            except:
                self.previous_data = None
        else:
            self.previous_data = None

        if self.current_data is not None:
            self.exam_combo.setCurrentText("本次考试")
        elif self.previous_data is not None:
            self.exam_combo.setCurrentText("上次考试")
        else:
            self.exam_combo.setCurrentText("本次考试")

        self.on_exam_changed(self.exam_combo.currentText())

    def on_exam_changed(self, text):
        if text == "本次考试":
            self.current_exam = "本次"
            if self.current_data is not None:
                self.display_data(self.current_data)
            else:
                self.clear_table("暂无本次考试数据，请导入")
        elif text == "上次考试":
            self.current_exam = "上次"
            if self.previous_data is not None:
                self.display_data(self.previous_data)
            else:
                self.clear_table("暂无上次考试数据")
        else:  # 总览
            self.current_exam = "总览"
            self.display_overview()

    def clear_table(self, message="暂无数据"):
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        self.stats_label.setText(message)
        self.subject_champions_label.setText("")

    def import_score_file(self):
        from ui.notifications import show_toast
        from app.config import get_custom_subjects, load_config, save_config
        from core.achievements import check_and_unlock_achievements
        from app.constants import CURRENT_SCORES_FILE, PREVIOUS_SCORES_FILE
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择成绩Excel文件", "",
            "Excel文件 (*.xlsx *.xls);;所有文件 (*)"
        )
        if not file_path:
            return

        try:
            df = pd.read_excel(file_path, engine="openpyxl")
        except Exception as e:
            show_toast(self, f"读取文件失败：{e}", "error")
            return

        required = ["姓名", "学号"]
        missing = [col for col in required if col not in df.columns]
        if missing:
            show_toast(self, f"文件缺少必要列：{', '.join(missing)}", "error")
            return

        priority = ["学号", "姓名"]
        for subj in get_custom_subjects():
            priority.append(subj["name"])
            if subj.get("use_assign"):
                priority.append(f"{subj['name']}赋分")
        priority.extend(["总分", "原分校名", "赋分总分", "赋分校名", "赋分班名"])
        all_cols = df.columns.tolist()
        available_cols = [col for col in priority if col in all_cols]
        other_cols = [col for col in all_cols if col not in available_cols and col != "班次"]
        available_cols.extend(other_cols)

        df_clean = df[available_cols].copy()
        df_clean["学号"] = df_clean["学号"].astype(str)

        if self.current_data is not None:
            try:
                self.current_data.to_csv(PREVIOUS_SCORES_FILE, index=False, encoding="utf-8-sig")
                self.previous_data = self.current_data.copy()
            except Exception as e:
                show_toast(self, f"备份上次考试失败：{e}", "error")
                return

        try:
            df_clean.to_csv(CURRENT_SCORES_FILE, index=False, encoding="utf-8-sig")
            self.current_data = df_clean
            # 增加导入次数成就计数
            cfg = load_config()
            cfg["import_count"] = cfg.get("import_count", 0) + 1
            save_config(cfg)
            check_and_unlock_achievements()  # 立即检查成就
        
            show_toast(self, f"成功导入并保存 {len(df_clean)} 条记录作为本次考试", "success")
        except Exception as e:
            show_toast(self, f"保存本次考试失败：{e}", "error")
            return

        self.exam_combo.setCurrentText("本次考试")

    def display_data(self, df):
        from app.config import get_custom_subjects, resolve_subject_column
        if df is None or df.empty:
            self.clear_table("无数据")
            return

        columns = df.columns.tolist()
        self.table.setUpdatesEnabled(False)         
        try:
            self.table.setColumnCount(len(columns))
            self.table.setHorizontalHeaderLabels(columns)

            self.table.setRowCount(len(df))
            for i, row in df.iterrows():
                for j, col in enumerate(columns):
                    val = row[col]
                    if isinstance(val, float):
                        if val.is_integer():
                            val = int(val)
                        else:
                            val = round(val, 2)
                    item = QTableWidgetItem(str(val))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(i, j, item)

            for i in range(len(df)):
                self.table.setRowHeight(i, 30)
        finally:
            self.table.setUpdatesEnabled(True)      

        self.table.resizeColumnsToContents()
        for i in range(self.table.columnCount()):
            w = self.table.columnWidth(i)
            if w < 80:
                self.table.setColumnWidth(i, 80)
            elif w > 200:
                self.table.setColumnWidth(i, 200)

        # 总分统计
        score_col = None
        if "赋分总分" in df.columns:
            score_col = "赋分总分"
        elif "总分" in df.columns:
            score_col = "总分"

        if score_col:
            scores = pd.to_numeric(df[score_col], errors='coerce')
            if not scores.empty and scores.notna().any():
                valid_scores = scores.dropna()
                if not valid_scores.empty:
                    max_score = valid_scores.max()
                    min_score = valid_scores.min()
                    avg_score = valid_scores.mean()
                    max_row = df[df[score_col] == max_score].iloc[0]
                    min_row = df[df[score_col] == min_score].iloc[0]
                    stats_text = (f"最高：{max_row['姓名']}（{max_row['学号']}）{max_score}分 | "
                                  f"最低：{min_row['姓名']}（{min_row['学号']}）{min_score}分 | "
                                  f"平均：{avg_score:.2f}分")
                    self.stats_label.setText(stats_text)
                else:
                    self.stats_label.setText("无有效成绩")
            else:
                self.stats_label.setText("无有效成绩")
        else:
            self.stats_label.setText(f"共 {len(df)} 名学生，无有效成绩列")

        # 单科王
        champion_texts = []
        for subj in get_custom_subjects():
            display_name = subj["name"]
            col = resolve_subject_column(subj, df.columns)
            if col is None:
                continue
            scores = pd.to_numeric(df[col], errors='coerce')
            valid_scores = scores.dropna()
            if valid_scores.empty:
                continue
            max_score = valid_scores.max()
            max_rows = df[df[col] == max_score]
            students = []
            for _, row in max_rows.iterrows():
                stu_id = row.get('学号', '')
                stu_name = row.get('姓名', '')
                if stu_name and stu_id:
                    students.append(f"{stu_name}({stu_id})")
            if students:
                champion_texts.append(f"{display_name}:{', '.join(students)}{max_score}分")
        if champion_texts:
            lines = []
            for i in range(0, len(champion_texts), 6):
                lines.append(" | ".join(champion_texts[i:i + 6]))
            self.subject_champions_label.setText("\n".join(lines))
        else:
            self.subject_champions_label.setText("")

    # 总览对比视图
    def display_overview(self):
        """显示本次与上次考试的对比数据"""
        from app.config import load_config
        if self.current_data is None or self.previous_data is None:
            self.clear_table("缺少本次或上次考试数据，无法对比")
            return

        # 合并数据
        current = self.current_data.copy()
        previous = self.previous_data.copy()
        current["学号"] = current["学号"].astype(str)
        previous["学号"] = previous["学号"].astype(str)

        merged = pd.merge(current, previous, on="学号", how="outer", suffixes=("_本次", "_上次"))
        merged["姓名"] = merged["姓名_本次"].fillna(merged["姓名_上次"])

        # 确保列存在
        for col in ["赋分总分_本次", "赋分校名_本次", "赋分班名_本次"]:
            if col not in merged.columns:
                merged[col] = ""
        for col in ["赋分总分_上次", "赋分校名_上次", "赋分班名_上次"]:
            if col not in merged.columns:
                merged[col] = ""

        # 直接计算数值差值
  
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

        # 读取配置，选择排序依据
        cfg = load_config()
        rank_by = cfg.get("overview_rank_by", "赋分班名")   # 默认赋分班名
        if rank_by == "赋分总分":
            diff_col = "_diff_total"
        elif rank_by == "赋分校名":
            diff_col = "_diff_school"
        else:  # 赋分班名
            diff_col = "_diff_class"

        #学号数字排序
        merged = merged.dropna(subset=["学号"])
        merged["学号_int"] = merged["学号"].astype(int)
        merged = merged.sort_values("学号_int").reset_index(drop=True)

        # 填充表格
        def format_diff(val):
            if pd.isna(val):
                return ""
            if val > 0:
                return f"+{val:.1f}" if isinstance(val, float) and val % 1 != 0 else f"+{int(val)}"
            else:
                return f"{val:.1f}" if isinstance(val, float) and val % 1 != 0 else f"{int(val)}"

        merged["较上次赋分总分"] = merged["_diff_total"].apply(format_diff)
        merged["较上次赋分校名"] = merged["_diff_school"].apply(lambda x: format_diff(x) if pd.notna(x) else "")
        merged["较上次赋分班名"] = merged["_diff_class"].apply(lambda x: format_diff(x) if pd.notna(x) else "")

        display_cols = [
            "学号", "姓名",
            "赋分总分_上次", "赋分校名_上次", "赋分班名_上次",
            "赋分总分_本次", "赋分校名_本次", "赋分班名_本次",
            "较上次赋分总分", "较上次赋分校名", "较上次赋分班名"
        ]
        header_names = [
            "学号", "姓名",
            "上次赋分总分", "上次赋分校名", "上次赋分班名",
            "本次赋分总分", "本次赋分校名", "本次赋分班名",
            "较上次赋分总分", "较上次校名", "较上次班名"
        ]
        df_display = merged[display_cols].copy()
        df_display.columns = header_names

        self.table.setUpdatesEnabled(False)         
        try:
            self.table.setColumnCount(len(header_names))
            self.table.setHorizontalHeaderLabels(header_names)
            self.table.setRowCount(len(df_display))
            for i, row in df_display.iterrows():
                for j, col in enumerate(header_names):
                    val = row[col]
                    if isinstance(val, float):
                        if val.is_integer():
                            val = int(val)
                        else:
                            val = round(val, 2)
                    item = QTableWidgetItem(str(val) if pd.notna(val) else "")
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(i, j, item)
            for i in range(len(df_display)):
                self.table.setRowHeight(i, 30)
        finally:
            self.table.setUpdatesEnabled(True)      

        self.table.resizeColumnsToContents()
        for i in range(self.table.columnCount()):
            w = self.table.columnWidth(i)
            if w < 80:
                self.table.setColumnWidth(i, 80)
            elif w > 200:
                self.table.setColumnWidth(i, 200)

        # 进步/退步排行榜
        top_n = cfg.get("overview_top_n", 5)
        valid = merged[merged[diff_col].notna()].copy()
        if valid.empty:
            self.stats_label.setText("无有效差值数据")
            self.subject_champions_label.setText("")
            return

        # 进步榜（差值 > 0）
        prog_valid = valid[valid[diff_col] > 0].copy()
        if not prog_valid.empty:
            prog_sorted = prog_valid.sort_values(diff_col, ascending=False).reset_index(drop=True)
            if len(prog_sorted) > top_n:
                threshold_prog = prog_sorted.iloc[top_n-1][diff_col]
                prog_df = prog_sorted[prog_sorted[diff_col] >= threshold_prog]
            else:
                prog_df = prog_sorted
        else:
            prog_df = pd.DataFrame()

        # 退步榜（差值 < 0）
        reg_valid = valid[valid[diff_col] < 0].copy()
        if not reg_valid.empty:
            reg_sorted = reg_valid.sort_values(diff_col, ascending=True).reset_index(drop=True)
            if len(reg_sorted) > top_n:
                threshold_reg = reg_sorted.iloc[top_n-1][diff_col]
                reg_df = reg_sorted[reg_sorted[diff_col] <= threshold_reg]
            else:
                reg_df = reg_sorted
        else:
            reg_df = pd.DataFrame()

        stats_lines = []
        if not prog_df.empty:
            prog_list = []
            for _, row in prog_df.iterrows():
                name = row["姓名"]
                stu_id = row["学号"]
                diff_val = row[diff_col]
                # 显示差值时保留整数或一位小数
                if isinstance(diff_val, float) and diff_val.is_integer():
                    diff_str = f"{int(diff_val):+d}"
                else:
                    diff_str = f"{diff_val:+.1f}"
                prog_list.append(f"{name}({stu_id}){diff_str}")
            stats_lines.append("🏆 进步前{}：".format(top_n) + " ".join(prog_list))
        else:
            stats_lines.append("🏆 进步前{}：无".format(top_n))

        if not reg_df.empty:
            reg_list = []
            for _, row in reg_df.iterrows():
                name = row["姓名"]
                stu_id = row["学号"]
                diff_val = row[diff_col]
                if isinstance(diff_val, float) and diff_val.is_integer():
                    diff_str = f"{int(diff_val):+d}"
                else:
                    diff_str = f"{diff_val:+.1f}"
                reg_list.append(f"{name}({stu_id}){diff_str}")
            stats_lines.append("📉 退步前{}：".format(top_n) + " ".join(reg_list))
        else:
            stats_lines.append("📉 退步前{}：无".format(top_n))

        self.stats_label.setText("\n".join(stats_lines))
        self.subject_champions_label.setText("")

    def clear_current(self):
        from ui.notifications import show_toast
        from app.constants import CURRENT_SCORES_FILE, PREVIOUS_SCORES_FILE
        if self.current_exam == "本次":
            if not os.path.exists(CURRENT_SCORES_FILE):
                show_toast(self, "本次考试数据已为空", "info")
                return
            # 自定义确认对话框
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("确认清空")
            msg_box.setText("确定要清空本次考试的所有数据吗？\n此操作不可恢复！")
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)
            msg_box.setStyleSheet("""
                QMessageBox {
                    background: #16161E;
                }
                QLabel {
                    color: #E0E0E0;
                    font-size: 15px;
                }
                QPushButton {
                    border-radius: 10px;
                    padding: 8px 24px;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                stop:0 #64B5F6, stop:1 #42A5F5);
                    color: white;
                    font-weight: 600;
                    border: 1px solid rgba(100,181,246,0.3);
                    min-width: 80px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                stop:0 #42A5F5, stop:1 #1E88E5);
                    border-color: #64B5F6;
                }
                QPushButton:pressed {
                    background: #1E88E5;
                }
            """)
            reply = msg_box.exec()
            if reply != QMessageBox.StandardButton.Yes:
                return
            os.remove(CURRENT_SCORES_FILE)
            self.current_data = None
            self.clear_table("本次考试已清空")
            show_toast(self, "本次考试数据已清空", "info")

        elif self.current_exam == "上次":
            if not os.path.exists(PREVIOUS_SCORES_FILE):
                show_toast(self, "上次考试数据已为空", "info")
                return
         
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("确认清空")
            msg_box.setText("确定要清空上次考试的所有数据吗？\n此操作不可恢复！")
            msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            msg_box.setDefaultButton(QMessageBox.StandardButton.No)
            msg_box.setStyleSheet("""
                QMessageBox {
                    background: #16161E;
                }
                QLabel {
                    color: #E0E0E0;
                    font-size: 15px;
                }
                QPushButton {
                    border-radius: 10px;
                    padding: 8px 24px;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                stop:0 #64B5F6, stop:1 #42A5F5);
                    color: white;
                    font-weight: 600;
                    border: 1px solid rgba(100,181,246,0.3);
                    min-width: 80px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                                stop:0 #42A5F5, stop:1 #1E88E5);
                    border-color: #64B5F6;
                }
                QPushButton:pressed {
                    background: #1E88E5;
                }
            """)
            reply = msg_box.exec()
            if reply != QMessageBox.StandardButton.Yes:
                return
            os.remove(PREVIOUS_SCORES_FILE)
            self.previous_data = None
            self.clear_table("上次考试已清空")
            show_toast(self, "上次考试数据已清空", "info")

        else:
            show_toast(self, "总览模式下不能清空，请切换到具体考试", "warning")

    def open_bonus_dialog(self):
        from ui.notifications import show_toast
        from ui.dialogs.exam_bonus import ExamBonusDialog
        if self.current_data is None or self.current_data.empty:
            show_toast(self, "请先导入本次考试成绩", "warning")
            return
        # 检查是否有 stu_df 和 id_to_name
        if self.app.stu_df is None:
            show_toast(self, "请先加载学生名单", "warning")
            return
        dialog = ExamBonusDialog(self, self.current_data, self.previous_data,
                                self.app.stu_df, self.app.id_to_name)
        dialog.exec()
