# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""排行榜页"""
from PyQt6.QtGui import (QColor, QBrush)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QVBoxLayout, QHBoxLayout,
)
from PyQt6.QtCore import (Qt, QTimer)
from qfluentwidgets import (
    TitleLabel
)
import pandas as pd


    

# 排行页面
class RankingInterface(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.app = parent
        self.setObjectName("rankingInterface")
        self.search_results = []      # 匹配的行号列表
        self.search_index = -1        # 当前高亮索引
        self.last_keyword = ""        # 上次搜索的关键词
        self.build_ui()

    def build_ui(self):
        from ui.widgets.scrolling_header import install_scrolling_header
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        top = QHBoxLayout()
        title = TitleLabel("📊 积分排行榜", self)
        title.setStyleSheet("font-size: 24px; font-weight: bold;color: {_c['fg']};")
        top.addWidget(title)
        top.addStretch()

        # 搜索框
        top.addWidget(QLabel("搜索："))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("学号或姓名")
        self.search_edit.setFixedWidth(200)
        self.search_edit.returnPressed.connect(self.on_search_enter)   # 回车触发智能搜索/跳转
        top.addWidget(self.search_edit)

        self.search_btn = QPushButton("🔍 搜索")
        self.search_btn.clicked.connect(self.search_student)
        top.addWidget(self.search_btn)

        self.next_btn = QPushButton("下一个")
        self.next_btn.clicked.connect(self.next_match)
        self.next_btn.setEnabled(False)
        top.addWidget(self.next_btn)

        self.clear_btn = QPushButton("清除高亮")
        self.clear_btn.clicked.connect(self.clear_highlight)
        top.addWidget(self.clear_btn)

        layout.addLayout(top)

        self.table = QTableWidget()
        install_scrolling_header(self.table)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self.on_double_click)
        self.table.horizontalHeader().sectionDoubleClicked.connect(self.on_header_double_clicked)
        layout.addWidget(self.table)

        self.stats_label = QLabel("")
        self.stats_label.setStyleSheet("color: #A0A0B0; font-size: 15px;")
        layout.addWidget(self.stats_label, alignment=Qt.AlignmentFlag.AlignCenter)

        back_btn = QPushButton("🔙 返回主菜单")
        back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.load_data()

    def refresh(self):
        """外部调用的刷新方法，重新加载全部数据并清除搜索高亮"""
        self.clear_highlight()
        self.load_data()

    def showEvent(self, event):
        super().showEvent(event)
        # 让 FluentWindow 先把页面切过去、画完首帧，再刷新数据
        QTimer.singleShot(0, self._deferred_refresh)

    def _deferred_refresh(self):
        if not self.isVisible():
            return
        self.refresh()

    def load_data(self):
        from ui.notifications import show_toast
        from core.scores import calc_total_score
        if self.app.stu_df is None:
            show_toast(self, "请先加载名单", "error")
            return

        result, err = calc_total_score(self.app.stu_df, month=None)
        if result is None:
            show_toast(self, err, "warning")
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            self.stats_label.setText("暂无数据")
            return

        columns = ["排名", "学号", "姓名", "日常", "听写", "背诵", "班干加分", "考试加分", "赋分总分", "累计总积分"]
        self.table.setUpdatesEnabled(False)          
        try:
            self.table.setColumnCount(len(columns))
            self.table.setHorizontalHeaderLabels(columns)
            self.table.setRowCount(len(result))
            for i, row in result.iterrows():
                for j, col in enumerate(columns):
                    val = row[col]
                    item = QTableWidgetItem(str(val))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(i, j, item)
            for i, row in result.iterrows():
                self.table.item(i, 1).setData(Qt.ItemDataRole.UserRole, row["学号"])
        finally:
            self.table.setUpdatesEnabled(True)       

        total_scores = result["累计总积分"]
        if not total_scores.empty:
            max_score = total_scores.max()
            min_score = total_scores.min()
            avg_score = total_scores.mean()
            max_row = result[result["累计总积分"] == max_score].iloc[0]
            min_row = result[result["累计总积分"] == min_score].iloc[0]
            stats_text = f"最高：{max_row['姓名']}（{max_row['学号']}）{max_score}分 | 最低：{min_row['姓名']}（{min_row['学号']}）{min_score}分 | 平均：{avg_score:.2f}分"
            self.stats_label.setText(stats_text)
        else:
            self.stats_label.setText("暂无积分数据")

        # 清除搜索高亮
        self.clear_highlight()

    # 搜索与高亮
    def clear_highlight(self):
        """清除所有高亮，重置搜索状态"""
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(QBrush())   # 恢复默认背景
        self.table.clearSelection()
        self.search_results = []
        self.search_index = -1
        self.next_btn.setEnabled(False)
        self.search_edit.clear()
        self.last_keyword = ""  # 重置关键词
        self.stats_label.setText(self.stats_label.text().split(" | ")[0] if " | " in self.stats_label.text() else "搜索已清除")

    def on_search_enter(self):
        """回车事件：智能搜索或跳转下一个"""
        keyword = self.search_edit.text().strip()
        if not keyword:
            self.clear_highlight()
            return

        # 若关键词未变且已有搜索结果，则跳转下一个
        if keyword == self.last_keyword and self.search_results:
            self.next_match()
        else:
          
            self.search_student()

    def search_student(self):
        """执行搜索，高亮第一个匹配行"""
        keyword = self.search_edit.text().strip()
        if not keyword:
            self.clear_highlight()
            return

        # 清除之前的高亮
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(QBrush())
        self.table.clearSelection()

        matches = []
        for row in range(self.table.rowCount()):
            id_item = self.table.item(row, 1)      # 学号
            name_item = self.table.item(row, 2)    # 姓名
            if id_item and name_item:
                sid = id_item.text()
                name = name_item.text()
                if keyword.lower() in sid.lower() or keyword.lower() in name.lower():
                    matches.append(row)

        self.search_results = matches
        self.search_index = -1
        self.last_keyword = keyword   # 记录本次搜索词

        if matches:
            self.next_btn.setEnabled(True)
            self.highlight_next()
            self.stats_label.setText(f"找到 {len(matches)} 条匹配")
        else:
            self.next_btn.setEnabled(False)
            self.stats_label.setText("未找到匹配项")

    def highlight_next(self):
        """高亮下一个匹配行（循环）"""
        if not self.search_results:
            return
        # 清除之前的高亮
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item:
                    item.setBackground(QBrush())
        self.table.clearSelection()

        # 计算下一个索引
        self.search_index = (self.search_index + 1) % len(self.search_results)
        row = self.search_results[self.search_index]

        # 高亮整行
        for col in range(self.table.columnCount()):
            item = self.table.item(row, col)
            if item:
                item.setBackground(QBrush(QColor(255, 255, 0, 80)))   # 半透明黄色

        # 选中行并滚动到可见区域
        self.table.selectRow(row)
        self.table.scrollToItem(self.table.item(row, 0), QTableWidget.ScrollHint.EnsureVisible)

    def next_match(self):
        """点击“下一个”按钮或按回车调用，跳转到下一个匹配"""
        self.highlight_next()

  
    def on_double_click(self, index):
        from ui.dialogs.records import RecordDetailDialog
        row = index.row()
        stu_id_item = self.table.item(row, 1)
        if stu_id_item:
            stu_id = stu_id_item.data(Qt.ItemDataRole.UserRole)
            if stu_id:
                stu_name = self.table.item(row, 2).text()
                RecordDetailDialog(self, stu_id, stu_name, self.app).exec()

    def on_header_double_clicked(self, column):
        """处理表头双击事件，根据列索引清除对应类别的全部记录（自定义样式确认框）"""
        from ui.notifications import show_toast
        from ui.styles import DIALOG_STYLE
        from app.constants import DATA_CSV
        category_map = {
            3: "日常",
            4: "听写",
            5: "背诵",
            6: "班干加分",
            7: "考试加分",
            8: "赋分"
        }
        if column not in category_map:
            return

        category = category_map[column]

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("⚠️ 确认清除")
        msg_box.setText(f"确定要清除所有「{category}」类别的积分记录吗？\n此操作将永久删除该类别的全部数据，不可撤销！")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)  
        reply = msg_box.exec()
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
            if "类别" not in df.columns:
                show_toast(self, "数据文件中没有“类别”列，无法操作", "error")
                return

            df_filtered = df[df["类别"] != category]
            removed_count = len(df) - len(df_filtered)
            if removed_count == 0:
                show_toast(self, f"没有找到「{category}」类别的记录，无需清除", "info")
                return

            df_filtered.to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
            show_toast(self, f"已清除 {removed_count} 条「{category}」类别的记录", "success")
            self.refresh()
        except Exception as e:
            show_toast(self, f"清除失败：{e}", "error")
