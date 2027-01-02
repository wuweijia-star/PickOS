# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""首页：今日概览、签到、设备信息与快捷入口"""
from qfluentwidgets import (
    CardWidget, BodyLabel, TitleLabel
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox,
    QDialog, QFrame, QVBoxLayout, QHBoxLayout,
    QProgressBar, QInputDialog,
    QScrollArea,QTextEdit,
)
from PyQt6.QtGui import (QFont, QTextCursor)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QSplitter, QMessageBox,
    QInputDialog, QDialog, QLineEdit, QProgressBar
)
from PyQt6.QtCore import (Qt, QTimer, QPropertyAnimation)
import calendar
from datetime import datetime
import json
import os
import pandas as pd
import time
from datetime import timedelta

class HomeInterface(QWidget):
    def __init__(self, parent):
        from app.config import load_config
        from app.constants import SYSTEM_VERSION
        super().__init__(parent)
        self.app = parent
        self.setObjectName("homeInterface")
        
        self.today_date = datetime.now()
        self.start_time = time.time()
        self.version = SYSTEM_VERSION
        
        # 便签数据
        self.notes = []          # 每个元素 {"title": "标题", "content": "内容"}
        self.current_index = -1  # 当前选中的便签索引
        self._load_notes()
        
        # UI 引用
        self.cpu_label = None
        self.mem_label = None
        self.disk_label = None
        self.battery_label = None
        self.net_down_label = None
        self.net_up_label = None
        self.cpu_progress = None
        self.mem_progress = None
        self.disk_progress = None
        self.battery_progress = None
        self.todo_count_label = None
        self.total_count_label = None
        self.top_student_label = None
        self.life_time_label = None
        self.version_label = None
        
        # 便签卡片 UI 引用
        self.notes_list = None
        self.notes_content = None
        self.notes_card = None
        
        self._last_net_recv = 0
        self._last_net_sent = 0
        self._last_net_time = time.time()
        
        # 倒计时数据
        self.countdown_events = []
        self.selected_index = -1
        self._load_countdown_data()
        
        # 日历状态：默认选中今天
        today = datetime.now().date()
        self.calendar_year = today.year
        self.calendar_month = today.month
        self.selected_date = today   # 选中的日期（初始为今天）

        # 进度条动画相关
        self.progress_animation_enabled = load_config().get("enable_progress_animation", True)
        self._progress_needs_animation = True
        self._animating_bars = set()
        self._progress_anims_keepalive = []
        
        self.build_dashboard_ui()
        
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_dashboard_data)
        self.refresh_timer.start(1000)
        QTimer.singleShot(100, self.refresh_dashboard_data)

    # 便签数据持久化
    def _notes_file_path(self):
        from app.constants import DATA_DIR
        return os.path.join(DATA_DIR, "notes.json")

    def _load_notes(self):
        path = self._notes_file_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.notes = json.load(f)
                if not isinstance(self.notes, list):
                    self.notes = []
                for note in self.notes:
                    if "title" not in note:
                        note["title"] = "未命名"
                    if "content" not in note:
                        note["content"] = ""
                if not self.notes:
                    self.notes = [{"title": "欢迎", "content": "此间方寸，\n可容纳万千思绪；\n一纸浅墨，\n以铭记朝暮日常。"}]
                return
            except Exception as e:
                print("加载便签失败:", e)
        self.notes = [{"title": "欢迎", "content": "此间方寸，\n可容纳万千思绪；\n一纸浅墨，\n以铭记朝暮日常。"}]
        self._save_notes()

    def _save_notes(self):
        try:
            with open(self._notes_file_path(), "w", encoding="utf-8") as f:
                json.dump(self.notes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("保存便签失败:", e)

    # 便签卡片 
    def build_notes_card(self, card):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        layout = card.main_layout
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(0)
        splitter.setStyleSheet("QSplitter::handle { background: transparent; }")
        
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 8, 0)
        left_layout.setSpacing(6)
        self.notes_title_label = BodyLabel("请选择一条便签")
        self.notes_title_label.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 13px; font-weight: 600;")
        left_layout.addWidget(self.notes_title_label)
        self.notes_content = QTextEdit()
        self.notes_content.setPlaceholderText("在此编辑便签内容...")
        self.notes_content.setStyleSheet(f"""
            QTextEdit {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border']};
                border-radius: 8px;
                color: {_c['fg']};
                padding: 8px;
                font-size: 14px;
            }}
            QTextEdit:focus {{
                border: 2px solid #64B5F6;
            }}
        """)
        self.notes_content.textChanged.connect(self._on_content_changed)
        left_layout.addWidget(self.notes_content)
        self.save_status = BodyLabel("已保存")
        self.save_status.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 10px;")
        left_layout.addWidget(self.save_status, alignment=Qt.AlignmentFlag.AlignRight)
        
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(8, 0, 0, 0)
        right_layout.setSpacing(6)
        header_layout = QHBoxLayout()
        header_layout.addWidget(BodyLabel("便签列表"))
        header_layout.addStretch()
        add_btn = QPushButton("+ 添加")
        add_btn.setFixedSize(70, 28)
        add_btn.setStyleSheet("""
            QPushButton {
                background: rgba(100,181,246,0.2);
                color: #64B5F6;
                border: 1px solid rgba(100,181,246,0.3);
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(100,181,246,0.3);
            }
        """)
        add_btn.clicked.connect(self._add_note)
        header_layout.addWidget(add_btn)
        right_layout.addLayout(header_layout)
        self.notes_list = QListWidget()
        self.notes_list.setStyleSheet(f"""
            QListWidget {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border']};
                border-radius: 8px;
                padding: 4px;
                outline: none;
            }}
            QListWidget::item {{
                padding: 8px 12px;
                border-radius: 4px;
                color: {_c['fg']};
            }}
            QListWidget::item:selected {{
                background: rgba(100,181,246,0.25);
                border-left: 3px solid #64B5F6;
                color: {_c['fg_bright']};
            }}
            QListWidget::item:hover {{
                background: {_c['bg_card']};
            }}
        """)
        self.notes_list.itemClicked.connect(self._on_note_selected)
        self.notes_list.itemDoubleClicked.connect(self._on_note_double_click)
        right_layout.addWidget(self.notes_list)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([400, 200])
        layout.addWidget(splitter)
        self._refresh_note_list()
        if self.notes:
            self.notes_list.setCurrentRow(0)
            self._on_note_selected(self.notes_list.item(0))

    #便签内容编辑 / 新建
    def _on_content_changed(self):
        """便签内容编辑后自动保存到 notes.json"""
        if self.current_index < 0 or self.current_index >= len(self.notes):
            return
        new_content = self.notes_content.toPlainText()
        self.notes[self.current_index]["content"] = new_content
        self._save_notes()
        self.save_status.setText("已保存")

    def _add_note(self):
        """新建一条便签"""
        from ui.notifications import show_toast
        title, ok = QInputDialog.getText(
            self, "新建便签", "请输入标题：",
            QLineEdit.EchoMode.Normal, "新便签"
        )
        if ok and title.strip():
            title = title.strip()
            self.notes.append({"title": title, "content": ""})
            self._save_notes()
            self._refresh_note_list()
            new_idx = len(self.notes) - 1
            self.notes_list.setCurrentRow(new_idx)
            self._on_note_selected(self.notes_list.item(new_idx))
            # 自动聚焦内容编辑框，并将光标移到最后
            self.notes_content.setFocus()
            self.notes_content.moveCursor(QTextCursor.MoveOperation.End)
            show_toast(self, f"已添加便签：{title}", "success")

    def _refresh_note_list(self):
        self.notes_list.clear()
        for i, note in enumerate(self.notes):
            item = QListWidgetItem(note["title"])
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.notes_list.addItem(item)
        if 0 <= self.current_index < self.notes_list.count():
            self.notes_list.setCurrentRow(self.current_index)
        elif self.notes_list.count() > 0:
            self.notes_list.setCurrentRow(0)

    def _on_note_selected(self, item):
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is None or idx < 0 or idx >= len(self.notes):
            return
        self.current_index = idx
        note = self.notes[idx]
        self.notes_title_label.setText(note["title"])
        self.notes_content.blockSignals(True)
        self.notes_content.setText(note["content"])
        self.notes_content.blockSignals(False)
        self.save_status.setText("已加载")
        self.notes_list.setCurrentRow(idx)

    def _on_note_double_click(self, item):
        from app.theme import get_theme_colors
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is None or idx < 0 or idx >= len(self.notes):
            return
        _c = get_theme_colors()
        note = self.notes[idx]
        title = note["title"]
        dialog = QDialog(self)
        dialog.setWindowTitle("操作便签")
        dialog.setFixedSize(380, 180)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {_c['bg']};
                border-radius: 14px;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 15px;
            }}
            QPushButton {{
                border-radius: 8px;
                padding: 8px 18px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: none;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #42A5F5, stop:1 #1E88E5);
            }}
            QPushButton#deleteBtn {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #EF5350, stop:1 #D32F2F);
            }}
            QPushButton#deleteBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #D32F2F, stop:1 #B71C1C);
            }}
        """)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(18)
        title_label = QLabel(f"便签：{title}")
        
        title_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title_label)
        info_label = QLabel("请选择要执行的操作：")
        info_label.setStyleSheet(f"color: {_c['fg_dim']};")
        layout.addWidget(info_label)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        rename_btn = QPushButton("重命名")
        rename_btn.clicked.connect(lambda: self._rename_note(idx) or dialog.accept())
        delete_btn = QPushButton("删除")
        delete_btn.setObjectName("deleteBtn")
        delete_btn.clicked.connect(lambda: self._delete_note(idx) or dialog.accept())
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(rename_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        dialog.exec()

    def _rename_note(self, idx):
        from ui.notifications import show_toast
        from app.theme import get_theme_colors
        if idx < 0 or idx >= len(self.notes):
            return
        _c = get_theme_colors()
        old_title = self.notes[idx]["title"]
        dialog = QDialog(self)
        dialog.setWindowTitle("重命名便签")
        dialog.setFixedSize(400, 160)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {_c['bg']};
                border-radius: 14px;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 14px;
            }}
            QLineEdit {{
                border-radius: 8px;
                padding: 8px 12px;
                border: 1px solid {_c['border_light']};
                background: {_c['bg_alt']};
                color: {_c['fg']};
                selection-background-color: #64B5F6;
            }}
            QLineEdit:focus {{
                border: 2px solid #64B5F6;
                background: {_c['bg_card']};
            }}
            QPushButton {{
                border-radius: 8px;
                padding: 6px 18px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: none;
                min-width: 70px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #42A5F5, stop:1 #1E88E5);
            }}
        """)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(12)
        label = QLabel("请输入新标题：")
        layout.addWidget(label)
        line_edit = QLineEdit(old_title)
        line_edit.selectAll()
        layout.addWidget(line_edit)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_title = line_edit.text().strip()
            if new_title:
                self.notes[idx]["title"] = new_title
                self._save_notes()
                self._refresh_note_list()
                self.notes_list.setCurrentRow(idx)
                self._on_note_selected(self.notes_list.item(idx))
                show_toast(self, f"已重命名为：{new_title}", "success")
            else:
                show_toast(self, "标题不能为空", "warning")

    def _delete_note(self, idx):
        from ui.notifications import show_toast
        from app.theme import get_theme_colors
        if idx < 0 or idx >= len(self.notes):
            return
        _c = get_theme_colors()
        title = self.notes[idx]["title"]
        dialog = QDialog(self)
        dialog.setWindowTitle("确认删除")
        dialog.setFixedSize(380, 140)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {_c['bg']};
                border-radius: 14px;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 14px;
            }}
            QPushButton {{
                border-radius: 8px;
                padding: 6px 18px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: none;
                min-width: 70px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #42A5F5, stop:1 #1E88E5);
            }}
            QPushButton#deleteBtn {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #EF5350, stop:1 #D32F2F);
            }}
            QPushButton#deleteBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #D32F2F, stop:1 #B71C1C);
            }}
        """)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(12)
        label = QLabel(f"确定要删除便签“{title}”吗？")
        layout.addWidget(label)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        delete_btn = QPushButton("删除")
        delete_btn.setObjectName("deleteBtn")
        delete_btn.clicked.connect(dialog.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.notes.pop(idx)
            self._save_notes()
            self._refresh_note_list()
            if self.notes_list.count() > 0:
                self.notes_list.setCurrentRow(0)
                self._on_note_selected(self.notes_list.item(0))
            else:
                self.current_index = -1
                self.notes_title_label.setText("请添加便签")
                self.notes_content.blockSignals(True)
                self.notes_content.clear()
                self.notes_content.blockSignals(False)
                self.save_status.setText("")
            show_toast(self, f"已删除便签：{title}", "info")

    # 构建整体界面
    def build_dashboard_ui(self):
        from app.theme import _is_dark_color, get_theme_colors
        _c = get_theme_colors()
        _is_dark = _is_dark_color(_c["bg"])
        _bg_grad = ("qradialgradient(cx:0.1, cy:0.1, radius:2, "
                    f"stop:0 {_c['bg']}, stop:1 {_c['bg_alt']})")
        self.setStyleSheet(f"#homeInterface {{ background: {_bg_grad}; }}")
        

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                width: 6px; background: transparent; margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: rgba(150, 150, 150, 0.5); border-radius: 3px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: rgba(150, 150, 150, 0.8); }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")

       
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(24, 16, 24, 16)
        main_layout.setSpacing(18)

        top_header = QHBoxLayout()
        top_header.setSpacing(20)
        left_time_layout = QVBoxLayout()
        left_time_layout.setSpacing(4)
        self.time_large = TitleLabel("18:07")
        self.time_large.setStyleSheet(f"font-size: 46px; font-weight: 900; color: {_c['fg']}; letter-spacing: 1px;")
        self.date_sub = BodyLabel("8月3日 星期一\n农历六月廿一 | 四时有序，今日安好")
        self.date_sub.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 14px; line-height: 1.5;")
        left_time_layout.addWidget(self.time_large)
        left_time_layout.addWidget(self.date_sub)
        top_header.addLayout(left_time_layout)
        top_header.addStretch()
        self.greet_label = BodyLabel("")
        self.greet_label.setStyleSheet(f"font-size: 20px; color: {_c['fg']}; font-weight: 500;")
        self.greet_label.setWordWrap(True)
        top_header.addWidget(self.greet_label)
        top_header.addStretch()
        right_action_layout = QHBoxLayout()
        right_action_layout.setSpacing(12)
        search_edit = QLineEdit()
        search_edit.setPlaceholderText("搜索内容、文件与工具")
        search_edit.setFixedWidth(360)
        
        if _is_dark:
            search_bg = "rgba(255,255,255,0.05)"
            search_border = "rgba(255,255,255,0.1)"
            btn_bg = "rgba(255,255,255,0.2)"
            btn_border = "rgba(255,255,255,0.3)"
            sign_bg = "rgba(120, 160, 190, 0.18)"
            sign_color = "#A8C6E0"
            sign_border = "rgba(120, 160, 190, 0.35)"
        else:
            search_bg = "rgba(0,0,0,0.05)"
            search_border = "rgba(0,0,0,0.1)"
            btn_bg = "rgba(0,0,0,0.05)"
            btn_border = "rgba(0,0,0,0.1)"
            sign_bg = "rgba(120, 160, 190, 0.1)"
            sign_color = "#2E86C1"
            sign_border = "rgba(120, 160, 190, 0.4)"

        search_edit.setStyleSheet(f"background: {search_bg}; color: {_c['fg']}; border-radius: 18px; padding: 8px 16px; border: 1px solid {search_border};")
        right_action_layout.addWidget(search_edit)
        page_map = {
            "录入": self.app.inputInterface,
            "排行": self.app.rankingInterface,
            "成绩": self.app.scoreInterface,
            "名单": self.app.listManagerInterface
        }
        for btn_text in ["录入", "排行", "成绩", "名单"]:
            btn = QPushButton(btn_text)
            btn.setFixedSize(80, 34)
            btn.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {btn_bg};
                    color: {_c['fg']};
                    border: 1px solid {btn_border};
                    border-radius: 18px;
                    padding: 4px 10px;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: {_c['bg_card']};
                    color: {_c['fg_bright']};
                }}
                QPushButton:pressed {{
                    background: rgba(100,181,246,0.5);
                }}
                QPushButton:focus {{
                    outline: none;
                    background: rgba(100,181,246,0.3);
                }}
            """)
            btn.clicked.connect(lambda checked, page=page_map[btn_text]: self.app.switchTo(page))
            right_action_layout.addWidget(btn)
        top_header.addLayout(right_action_layout)
        main_layout.addLayout(top_header)

        sign_btn = QPushButton("📅 签到")
        sign_btn.setFixedSize(80, 34)
        sign_btn.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        sign_btn.setStyleSheet(f"""
            QPushButton {{
                background: {sign_bg};
                color: {sign_color};
                border: 1px solid {sign_border};
                border-radius: 18px;
                padding: 4px 10px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: rgba(120, 160, 190, 0.3);
                color: #C8DDF0;
            }}
            QPushButton:pressed {{
                background: rgba(120, 160, 190, 0.45);
            }}
        """)
        sign_btn.clicked.connect(self.do_sign_in)
        right_action_layout.addWidget(sign_btn)

        row1_layout = QHBoxLayout()
        row1_layout.setSpacing(18)
        self.card_notes = self.create_dashboard_card("📝 便签")
        self.build_notes_card(self.card_notes)
        row1_layout.addWidget(self.card_notes, stretch=1)

        self.card_calendar = self.create_dashboard_card("📅 日历与倒计时")
        self.build_calendar_card(self.card_calendar)
        row1_layout.addWidget(self.card_calendar, stretch=1)
        main_layout.addLayout(row1_layout)

        row2_layout = QHBoxLayout()
        row2_layout.setSpacing(18)
        self.card_device = self.create_dashboard_card("事情正在稳定发展")
        self.build_device_card(self.card_device)
        row2_layout.addWidget(self.card_device, stretch=1)
        self.card_todo = self.create_dashboard_card("星空正在点点汇聚")
        self.build_todo_card(self.card_todo)
        row2_layout.addWidget(self.card_todo, stretch=1)
        self.card_life = self.create_dashboard_card("生活也在缓慢向前")
        self.build_life_card(self.card_life)
        row2_layout.addWidget(self.card_life, stretch=1)
        main_layout.addLayout(row2_layout)
        main_layout.addStretch()

        # 把内容塞进滚动区
        scroll_area.setWidget(content_widget)
        outer_layout.addWidget(scroll_area)

    def create_dashboard_card(self, title_text):
        from app.theme import _is_dark_color, get_theme_colors
        _c = get_theme_colors()
        _is_dark = _is_dark_color(_c["bg"])
        if _is_dark:
            _card_bg     = "rgba(30, 34, 48, 0.6)"
            _card_border = "rgba(255, 255, 255, 0.05)"
            _title_color = "#b0b8c8"
            _dot_color   = "rgba(255, 255, 255, 0.2)"
        else:
            _card_bg     = "rgba(255, 255, 255, 0.9)"
            _card_border = "rgba(0, 0, 0, 0.08)"
            _title_color = "#506070"
            _dot_color   = "rgba(0, 0, 0, 0.2)"

        card = CardWidget()
        card.setStyleSheet(f"""
            CardWidget {{
                background: {_card_bg};
                border: 1px solid {_card_border};
                border-radius: 16px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(10)
        title_row = QHBoxLayout()
        title_label = BodyLabel(title_text)
        title_label.setStyleSheet(
            f"font-weight: 600; font-size: 15px; color: {_title_color};"
        )
        title_row.addWidget(title_label)
        title_row.addStretch()
        for _ in range(3):
            dot_btn = QPushButton("·")
            dot_btn.setFixedSize(20, 20)
            dot_btn.setStyleSheet(
                f"background: transparent; color: {_dot_color}; "
                f"border: none; font-weight: bold;"
            )
            title_row.addWidget(dot_btn)
        card_layout.addLayout(title_row)
        content_layout = QVBoxLayout()
        content_layout.setSpacing(12)
        card_layout.addLayout(content_layout)
        card.main_layout = content_layout
        card.title_label = title_label
        return card

    #日历卡片
    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def build_calendar_card(self, card):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        layout = card.main_layout
        self._clear_layout(layout)

        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 4, 0, 4)

        btn_style = f"""
            QPushButton {{
                background: transparent;
                color: {_c['fg_dim']};
                border: 1px solid {_c['border_light']};
                border-radius: 4px;
                font-size: 18px;
            }}
            QPushButton:hover {{
                background: {_c['bg_card']};
                color: {_c['fg']};
            }}
        """

        left_btn = QPushButton("◀")
        left_btn.setFixedSize(32, 32)
        left_btn.setStyleSheet(btn_style)
        left_btn.clicked.connect(lambda: self._change_month(-1))
        top_row.addWidget(left_btn)

        self.month_label = BodyLabel(f"{self.calendar_year}年 {self.calendar_month}月")
        self.month_label.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {_c['fg']}; padding: 0 10px;")
        self.month_label.mousePressEvent = lambda e: self._edit_year_month()
        self.month_label.setCursor(Qt.CursorShape.PointingHandCursor)
        top_row.addWidget(self.month_label, alignment=Qt.AlignmentFlag.AlignCenter)

        right_btn = QPushButton("▶")
        right_btn.setFixedSize(32, 32)
        right_btn.setStyleSheet(btn_style)
        right_btn.clicked.connect(lambda: self._change_month(1))
        top_row.addWidget(right_btn)

        top_row.addStretch()

        right_widget = QWidget()
        right_layout = QHBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        countdown_widget = QWidget()
        countdown_widget.setStyleSheet(f"background: {_c['bg_alt']}; border-radius: 8px; padding: 4px 12px;")
        countdown_widget.mouseDoubleClickEvent = lambda e: self._show_countdown_manager()
        countdown_layout = QHBoxLayout(countdown_widget)
        countdown_layout.setContentsMargins(8, 4, 8, 4)
        countdown_layout.setSpacing(6)
        self.cd_prefix_label = BodyLabel("距离")
        self.cd_name_label = BodyLabel("")
        self.cd_days_label = BodyLabel("")
        self.cd_days_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #4A90E2;")
        self.cd_suffix_label = BodyLabel("天")
        countdown_layout.addWidget(self.cd_prefix_label)
        countdown_layout.addWidget(self.cd_name_label)
        countdown_layout.addWidget(self.cd_days_label)
        countdown_layout.addWidget(self.cd_suffix_label)
        countdown_layout.addStretch()
        right_layout.addWidget(countdown_widget)

        refresh_btn = QPushButton("⟳")
        refresh_btn.setFixedSize(32, 32)
        refresh_btn.setToolTip("回到今天")
        refresh_btn.setStyleSheet(btn_style)
        refresh_btn.clicked.connect(self._reset_to_today)
        right_layout.addWidget(refresh_btn)

        top_row.addWidget(right_widget)
        layout.addLayout(top_row)

        grid_widget = QWidget()
        grid_widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        grid_widget.wheelEvent = self._on_calendar_wheel
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(6)
        grid_layout.setHorizontalSpacing(12)
        week_list = ["日", "一", "二", "三", "四", "五", "六"]
        for i, w in enumerate(week_list):
            lab = BodyLabel(w)
            lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lab.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 13px;")
            grid_layout.addWidget(lab, 0, i)

        import calendar
        cal = calendar.monthcalendar(self.calendar_year, self.calendar_month)
        for r, week in enumerate(cal):
            for c, day in enumerate(week):
                if day == 0:
                    lab = BodyLabel("")
                    lab.setFixedSize(34, 34)
                    grid_layout.addWidget(lab, r + 1, c)
                    continue
                lab = BodyLabel(str(day))
                lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lab.setFixedSize(34, 34)
                is_selected = (self.selected_date.year == self.calendar_year and 
                               self.selected_date.month == self.calendar_month and 
                               self.selected_date.day == day)
                if is_selected:
                    lab.setStyleSheet("background: #7c6df0; border-radius: 8px; color: #fff; font-weight: bold;")
                else:
                    lab.setStyleSheet(f"color: {_c['fg']};")
                lab.mousePressEvent = lambda event, y=day: self._on_date_clicked(y)
                lab.setCursor(Qt.CursorShape.PointingHandCursor)
                grid_layout.addWidget(lab, r + 1, c)
        layout.addWidget(grid_widget)

        self._update_countdown_display()

    def _change_month(self, delta):
        month = self.calendar_month + delta
        year = self.calendar_year
        if month > 12:
            month = 1
            year += 1
        elif month < 1:
            month = 12
            year -= 1
        self.calendar_year = year
        self.calendar_month = month
        # 若选中日期不在新月份，调整为1号
        try:
            day = self.selected_date.day
            max_day = calendar.monthrange(year, month)[1]
            if day > max_day:
                day = max_day
            self.selected_date = datetime(year, month, day).date()
        except:
            self.selected_date = datetime(year, month, 1).date()
        self.refresh_calendar_card()

    def _on_date_clicked(self, day):
        try:
            new_date = datetime(self.calendar_year, self.calendar_month, day).date()
            self.selected_date = new_date
            self.refresh_calendar_card()
        except ValueError:
            pass

    def _edit_year_month(self):
        """单击年月，分别输入年份和月份（更直观）"""
        from PyQt6.QtWidgets import QInputDialog

        year, ok1 = QInputDialog.getInt(self, "修改年份", "请输入年份 (1900-2100):",
                                        self.calendar_year, 1900, 2100, 1)
        if not ok1:
            return

        month, ok2 = QInputDialog.getInt(self, "修改月份", "请输入月份 (1-12):",
                                         self.calendar_month, 1, 12, 1)
        if not ok2:
            return

        try:
            import calendar
            max_day = calendar.monthrange(year, month)[1]
            day = min(self.selected_date.day, max_day)
            self.calendar_year = year
            self.calendar_month = month
            self.selected_date = datetime(year, month, day).date()
            self.refresh_calendar_card()
        except Exception as e:
            QMessageBox.warning(self, "错误", f"无效的日期：{e}")

    def _reset_to_today(self):
        """重置日历到今天的日期并高亮"""
        today = datetime.now().date()
        self.calendar_year = today.year
        self.calendar_month = today.month
        self.selected_date = today
        self.refresh_calendar_card()

    def _on_calendar_wheel(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            # 按住了 Ctrl 键切换月份
            delta = event.angleDelta().y()
            if delta > 0:
                self._change_month(-1)
            elif delta < 0:
                self._change_month(1)
            event.accept()  # 拦截事件
        else:
            # 没有按 Ctrl 键忽略事件，把滚轮传递给外层
            event.ignore()

    #倒计时管理
    def _load_countdown_data(self):
        from app.config import load_config, save_config
        cfg = load_config()
        events = cfg.get("countdown_events", [])
        if not events:
            today = datetime.now().date()
            year = today.year
            national_day = datetime(year, 10, 1).date()
            if national_day < today:
                national_day = datetime(year + 1, 10, 1).date()
            events = [{"name": "国庆假期", "date": national_day.strftime("%Y-%m-%d")}]
            cfg["countdown_events"] = events
            cfg["selected_countdown_index"] = 0
            save_config(cfg)
        self.countdown_events = events
        self.selected_index = cfg.get("selected_countdown_index", 0)
        if self.selected_index >= len(events):
            self.selected_index = 0 if events else -1

    def _save_countdown_data(self):
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["countdown_events"] = self.countdown_events
        cfg["selected_countdown_index"] = self.selected_index
        save_config(cfg)

    def _update_countdown_display(self):
        if self.selected_index < 0 or self.selected_index >= len(self.countdown_events):
            self.cd_name_label.setText("未选择")
            self.cd_days_label.setText("--")
            return
        event = self.countdown_events[self.selected_index]
        name = event["name"]
        date_str = event["date"]
        try:
            target = datetime.strptime(date_str, "%Y-%m-%d").date()
            delta = target - datetime.now().date()
            days = delta.days
            if days < 0:
                days = 0
            self.cd_name_label.setText(name)
            self.cd_days_label.setText(str(days))
        except:
            self.cd_name_label.setText("无效日期")
            self.cd_days_label.setText("--")

    def refresh_calendar_card(self):
        if hasattr(self, 'card_calendar'):
            self.build_calendar_card(self.card_calendar)

    def _show_countdown_manager(self):
        from ui.dialogs.countdown import CountdownManagerDialog
        dialog = CountdownManagerDialog(self, self.countdown_events, self.selected_index)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.countdown_events = dialog.events
            self.selected_index = dialog.selected_index
            self._save_countdown_data()
            self.refresh_calendar_card()

    #设备监控卡片
    def build_device_card(self, card):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        layout = card.main_layout
        row_top = QHBoxLayout()
        left_dev = QVBoxLayout()
        left_dev.setSpacing(6)
        # CPU
        cpu_row = QHBoxLayout()
        cpu_label = BodyLabel("CPU")
        cpu_label.setFixedWidth(50)
        cpu_label.setStyleSheet(f"color: {_c['fg_dim']};")
        cpu_progress = QProgressBar()
        cpu_progress.setRange(0, 100)
        cpu_progress.setValue(0)
        cpu_progress.setFixedWidth(100)
        cpu_progress.setFixedHeight(6)
        cpu_progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(150, 150, 150, 0.2);
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                border-radius: 3px;
            }
        """)
        self.cpu_progress = cpu_progress
        cpu_val = BodyLabel("0%")
        cpu_val.setStyleSheet(f"color: {_c['fg']}; font-weight: 500;")
        self.cpu_label = cpu_val
        cpu_row.addWidget(cpu_label)
        cpu_row.addWidget(cpu_progress)
        cpu_row.addWidget(cpu_val)
        cpu_row.addStretch()
        left_dev.addLayout(cpu_row)
        # 内存
        mem_row = QHBoxLayout()
        mem_label = BodyLabel("内存")
        mem_label.setFixedWidth(50)
        mem_label.setStyleSheet(f"color: {_c['fg_dim']};")
        mem_progress = QProgressBar()
        mem_progress.setRange(0, 100)
        mem_progress.setValue(0)
        mem_progress.setFixedWidth(100)
        mem_progress.setFixedHeight(6)
        mem_progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(150, 150, 150, 0.2);
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #81C784, stop:1 #4CAF50);
                border-radius: 3px;
            }
        """)
        self.mem_progress = mem_progress
        mem_val = BodyLabel("0 GB / 0 GB")
        mem_val.setStyleSheet(f"color: {_c['fg']}; font-weight: 500;")
        self.mem_label = mem_val
        mem_row.addWidget(mem_label)
        mem_row.addWidget(mem_progress)
        mem_row.addWidget(mem_val)
        mem_row.addStretch()
        left_dev.addLayout(mem_row)
        # 磁盘
        disk_row = QHBoxLayout()
        disk_label = BodyLabel("磁盘")
        disk_label.setFixedWidth(50)
        disk_label.setStyleSheet(f"color: {_c['fg_dim']};")
        disk_progress = QProgressBar()
        disk_progress.setRange(0, 100)
        disk_progress.setValue(0)
        disk_progress.setFixedWidth(100)
        disk_progress.setFixedHeight(6)
        disk_progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(150, 150, 150, 0.2);
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #FFB74D, stop:1 #FF9800);
                border-radius: 3px;
            }
        """)
        self.disk_progress = disk_progress
        disk_val = BodyLabel("0 GB 可用")
        disk_val.setStyleSheet(f"color: {_c['fg']}; font-weight: 500;")
        self.disk_label = disk_val
        disk_row.addWidget(disk_label)
        disk_row.addWidget(disk_progress)
        disk_row.addWidget(disk_val)
        disk_row.addStretch()
        left_dev.addLayout(disk_row)
        # 电量
        battery_row = QHBoxLayout()
        battery_label = BodyLabel("电量")
        battery_label.setFixedWidth(50)
        battery_label.setStyleSheet(f"color: {_c['fg_dim']};")
        battery_progress = QProgressBar()
        battery_progress.setRange(0, 100)
        battery_progress.setValue(0)
        battery_progress.setFixedWidth(100)
        battery_progress.setFixedHeight(6)
        battery_progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(150, 150, 150, 0.2);
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #E57373, stop:1 #F44336);
                border-radius: 3px;
            }
        """)
        self.battery_progress = battery_progress
        battery_val = BodyLabel("----")
        battery_val.setStyleSheet(f"color: {_c['fg']}; font-weight: 500;")
        self.battery_label = battery_val
        battery_row.addWidget(battery_label)
        battery_row.addWidget(battery_progress)
        battery_row.addWidget(battery_val)
        battery_row.addStretch()
        left_dev.addLayout(battery_row)
        row_top.addLayout(left_dev, stretch=1)
        # 网络速率
        right_dev = QVBoxLayout()
        right_dev.setSpacing(8)
        right_dev.addStretch()
        self.net_down_label = BodyLabel("↓ 0 KB/s")
        self.net_down_label.setFixedWidth(100)
        self.net_down_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.net_down_label.setStyleSheet(f"color: {_c['fg']}; font-size: 16px; font-weight: 500;")
        right_dev.addWidget(self.net_down_label, alignment=Qt.AlignmentFlag.AlignCenter)
        self.net_up_label = BodyLabel("↑ 0 KB/s")
        self.net_up_label.setFixedWidth(100)
        self.net_up_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.net_up_label.setStyleSheet(f"color: {_c['fg']}; font-size: 16px; font-weight: 500;")
        right_dev.addWidget(self.net_up_label, alignment=Qt.AlignmentFlag.AlignCenter)
        right_dev.addStretch()
        row_top.addLayout(right_dev, stretch=0)
        layout.addLayout(row_top)

    #待办卡片
    def build_todo_card(self, card):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        layout = card.main_layout
        todo_top = QHBoxLayout()
        todo_top.addWidget(BodyLabel("今日积分统计"))
        todo_top.addStretch()
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_dashboard_data)
        refresh_btn.setStyleSheet(f"background: {_c['bg_alt']}; border-radius: 6px; padding: 4px 12px; color: {_c['fg']}; border: none;")
        todo_top.addWidget(refresh_btn)
        layout.addLayout(todo_top)
        content = QVBoxLayout()
        self.todo_count_label = BodyLabel("今日已录入：0 条")
        self.todo_count_label.setStyleSheet(f"color: {_c['fg']}; font-size: 16px;")
        self.total_count_label = BodyLabel("累计录入总条数：0 条")
        self.total_count_label.setStyleSheet(f"color: {_c['fg']}; font-size: 16px;")
        self.top_student_label = BodyLabel("积分冠军：暂无")
        self.top_student_label.setStyleSheet(f"color: {_c['fg']}; font-size: 16px;")
        content.addWidget(self.todo_count_label)
        content.addWidget(self.total_count_label)
        content.addWidget(self.top_student_label)
        layout.addLayout(content)

    # 生活卡片
    def build_life_card(self, card):
        from app.theme import get_theme_colors
        from app.constants import COPYRIGHT_UI, SYSTEM_VERSION
        _c = get_theme_colors()
        layout = card.main_layout
        row_top = QHBoxLayout()
        row_top.addWidget(BodyLabel("系统状态"))
        row_top.addStretch()
        layout.addLayout(row_top)
        content = QVBoxLayout()
        self.life_time_label = BodyLabel("本次运行时间：0 天 0 小时 0 分 0 秒")
        self.life_time_label.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
        content.addWidget(self.life_time_label)
        self.device_total_time_label = BodyLabel("设备总运行：-- 天 -- 小时 -- 分 -- 秒")
        self.device_total_time_label.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
        content.addWidget(self.device_total_time_label)
        self.version_label = BodyLabel(f"版本：{SYSTEM_VERSION}")
        self.version_label.setStyleSheet(f"color: {_c['fg']}; font-size: 15px;")
        content.addWidget(self.version_label)
        copyright_label = BodyLabel(COPYRIGHT_UI)
        copyright_label.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 16px;")
        content.addWidget(copyright_label)
        layout.addLayout(content)

    #刷新数据
    def refresh_dashboard_data(self):
        from app.config import load_config
        from app.constants import HAS_PSUTIL, psutil
        now = datetime.now()
        self.time_large.setText(now.strftime("%H:%M"))
        week_days = ["一","二","三","四","五","六","日"]
        self.date_sub.setText(
            f"{now.month}月{now.day}日 星期{week_days[now.weekday()]}\n"
            f"四时有序，今日安好"
        )

        # 读取动画开关，消耗动画标记
        self.progress_animation_enabled = load_config().get("enable_progress_animation", True)
        animate = getattr(self, '_progress_needs_animation', False)
        self._progress_needs_animation = False

        if HAS_PSUTIL:
            try:
                cpu = psutil.cpu_percent()
                self.cpu_label.setText(f"{cpu}%")
                self._update_progress(self.cpu_progress, int(cpu), animate=animate)

                mem = psutil.virtual_memory()
                mem_used = mem.used / (1024**3)
                mem_total = mem.total / (1024**3)
                self.mem_label.setText(f"{mem_used:.1f} GB / {mem_total:.1f} GB")
                mem_percent = (mem.used / mem.total) * 100
                self._update_progress(self.mem_progress, int(mem_percent), animate=animate)

                disk = psutil.disk_usage('/')
                disk_free = disk.free / (1024**3)
                disk_total = disk.total / (1024**3)
                self.disk_label.setText(f"{disk_free:.0f} GB 可用")
                disk_percent = (disk.used / disk.total) * 100
                self._update_progress(self.disk_progress, int(disk_percent), animate=animate)

                net = psutil.net_io_counters()
                current_time = time.time()
                time_delta = current_time - self._last_net_time
                if time_delta > 0:
                    down_rate = (net.bytes_recv - self._last_net_recv) / time_delta
                    up_rate = (net.bytes_sent - self._last_net_sent) / time_delta
                    self.net_down_label.setText(f"↓ {down_rate / 1024:.1f} KB/s")
                    self.net_up_label.setText(f"↑ {up_rate / 1024:.1f} KB/s")
                else:
                    self.net_down_label.setText("↓ -- KB/s")
                    self.net_up_label.setText("↑ -- KB/s")
                self._last_net_recv = net.bytes_recv
                self._last_net_sent = net.bytes_sent
                self._last_net_time = current_time

                battery = psutil.sensors_battery()
                if battery:
                    percent = battery.percent
                    plug = "接通" if battery.power_plugged else "电池"
                    self.battery_label.setText(f"{percent}% {plug}")
                    self._update_progress(self.battery_progress, percent, animate=animate)
                else:
                    self.battery_label.setText("电源直供")
                    self._update_progress(self.battery_progress, 0, animate=animate)
            except Exception:
                pass
        else:
            self.cpu_label.setText("N/A")
            self.mem_label.setText("N/A")
            self.disk_label.setText("N/A")
            self.net_up_label.setText("↑ N/A")
            self.net_down_label.setText("↓ N/A")
            self.battery_label.setText("N/A")
            self._update_progress(self.cpu_progress, 0)
            self._update_progress(self.mem_progress, 0)
            self._update_progress(self.disk_progress, 0)
            self._update_progress(self.battery_progress, 0)

        self._update_todo_stats()

        elapsed = time.time() - self.start_time
        days = int(elapsed // 86400)
        hours = int((elapsed % 86400) // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)
        self.life_time_label.setText(f"本次运行：{days} 天 {hours} 小时 {minutes} 分 {seconds} 秒")

        cfg = load_config()
        device_install_ts = cfg.get("install_time", time.time())
        total_device = time.time() - device_install_ts
        d_dev = int(total_device // 86400)
        h_dev = int((total_device % 86400) // 3600)
        m_dev = int((total_device % 3600) // 60)
        s_dev = int(total_device % 60)
        self.device_total_time_label.setText(
            f"设备总运行时间：{d_dev} 天 {h_dev} 小时 {m_dev} 分 {s_dev} 秒"
        )

        hour = now.hour
        minute = now.minute
        time_val = hour + minute / 60.0
        if 0 <= time_val < 5.5:
            greeting = "Late Night\n夜深了，好好休憩，静待朝光。"
        elif 5.5 <= time_val < 8.0:
            greeting = "Early Morning\n早安，迎着晨光，稳步启程。"
        elif 8.0 <= time_val < 11.5:
            greeting = "Morning\n上午好，沉心专注，慢慢来。"
        elif 11.5 <= time_val < 14.0:
            greeting = "Noon\n午安，短暂休整，蓄好力气。"
        elif 14.0 <= time_val < 18.0:
            greeting = "Afternoon\n下午好，稳住节奏，不必焦虑。"
        elif 18.0 <= time_val < 19.5:
            greeting = "Dusk\n傍晚好，落日缓缓，轻卸疲惫。"
        else:
            greeting = "Night\n晚上好，忙碌今日，应当从容。"
        self.greet_label.setText(greeting)

    def showEvent(self, event):
        """切换到首页：恢复刷新计时器并触发一次进度条动画"""
        from app.config import load_config
        super().showEvent(event)
        self.progress_animation_enabled = load_config().get("enable_progress_animation", True)
        self._progress_needs_animation = True
        if hasattr(self, '_animating_bars'):
            self._animating_bars.clear()
        # 恢复定时器
        if not self.refresh_timer.isActive():
            self.refresh_timer.start(1000)
        # 延迟触发刷新进度条动画
        QTimer.singleShot(100, self.refresh_dashboard_data)

    def hideEvent(self, event):
        """离开首页：暂停刷新计时器，避免在后台拖慢其他页面的切换"""
        super().hideEvent(event)
        self.refresh_timer.stop()


    def _update_progress(self, progress_bar, value, animate=False):
        """更新进度条数值，animate=True 时从 0 缓动到目标值"""
        from ui.animation import animate_progress_bar
        if progress_bar is None:
            return
        value = int(value)

        # 若该进度条正在动画中，跳过本次普通更新（避免动画被打断）
        cur = getattr(progress_bar, '_current_anim', None)
        if cur is not None and cur.state() == QPropertyAnimation.State.Running:
            return

        if animate:
            animate_progress_bar(progress_bar, value)
        else:
            # 普通更新：若开关开启但用户刚进首页需要动画，这里不动；
            # 若开关关闭或普通刷新，直接赋值
            progress_bar.setValue(value)

        

    def _get_lunar_str(self):
        try:
            import lunardate
            today = datetime.now()
            lunar = lunardate.LunarDate.from_solar_date(today.year, today.month, today.day)
            month_names = ["正", "二", "三", "四", "五", "六",
                           "七", "八", "九", "十", "冬", "腊"]
            if lunar.leap:
                month_str = f"闰{month_names[lunar.month-1]}"
            else:
                month_str = month_names[lunar.month-1]
            day_strs = ["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
                        "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
                        "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"]
            day_str = day_strs[lunar.day-1] if 1 <= lunar.day <= 30 else str(lunar.day)
            return f"农历{month_str}月{day_str}"
        except Exception as e:
            print("农历转换失败:", e)
            return "农历日期获取失败"

    def _update_todo_stats(self):
        from app.config import load_config, save_config
        from core.scores import calc_total_score
        from app.constants import DATA_CSV
        today_str = datetime.now().strftime("%Y-%m-%d")
        count_today = 0
        total_count = 0

        # 读取配置中的累计总数
        cfg = load_config()
        total_count = cfg.get("total_records_count", 0)

        # 若配置计数为0但CSV有数据，自动初始化
        if total_count == 0 and os.path.exists(DATA_CSV):
            try:
                df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
                if not df.empty:
                    total_count = len(df)
                    cfg["total_records_count"] = total_count
                    save_config(cfg)
            except Exception:
                pass

        #统计今日录入
        try:
            df = pd.read_csv(DATA_CSV, encoding="utf-8-sig")
            if not df.empty:
                df['日期'] = pd.to_datetime(df['日期']).dt.strftime("%Y-%m-%d")
                today_df = df[df['日期'] == today_str]
                count_today = len(today_df)
        except Exception:
            pass

        # 更新界面标签
        self.todo_count_label.setText(f"今日已录入：{count_today} 条")
        self.total_count_label.setText(f"累计录入总条数：{total_count} 条")

        
        #  积分冠军
        now = time.time()
        cache = getattr(self, "_top_student_cache", None)
        if cache and (now - cache["ts"] < 5.0):
            top_student = cache["text"]
        else:
            top_student = "暂无"
            if self.app.stu_df is not None:
                result, _ = calc_total_score(self.app.stu_df, month=None)
                if result is not None and not result.empty:
                    top_row = result.iloc[0]
                    top_student = f"{top_row['姓名']} ({top_row['累计总积分']}分)"
            self._top_student_cache = {"ts": now, "text": top_student}

        self.top_student_label.setText(f"积分冠军：{top_student}")

    def destroyEvent(self, event):
        self.refresh_timer.stop()
        super().destroyEvent(event)

    def do_sign_in(self):
        """执行签到，即使经验已满也可签到，但可能不获得经验"""
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.achievements import check_and_unlock_achievements
        from core.experience import SIGN_IN_DAILY_BONUS, SIGN_IN_REWARDS, add_experience, get_remaining_today_exp, get_today_date
        cfg = load_config()
        today = get_today_date()
        last_sign_date = cfg.get("last_sign_in_date", "")
        streak = cfg.get("sign_in_streak", 0)

        # 检查今天是否已签到
        if last_sign_date == today:
            show_toast(self, "今天已签到，明天再来吧！", "info")
            return

        # 计算连续签到天数
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        if last_sign_date == yesterday:
            streak += 1
        else:
            streak = 1  # 断签重置

        # 计算应得经验
        if streak >= 7:
            exp_gain = SIGN_IN_DAILY_BONUS
        else:
            exp_gain = SIGN_IN_REWARDS.get(streak, 2)

        # 检查今日剩余经验
        remaining = get_remaining_today_exp()
        actual_gain = min(exp_gain, remaining) if remaining > 0 else 0

        # 更新签到状态
        cfg["sign_in_streak"] = streak
        cfg["last_sign_in_date"] = today
        save_config(cfg)

        # 尝试添加经验
        if actual_gain > 0:
            success, actual, is_level_up = add_experience(actual_gain, "签到")
            if success:
                streak_text = f"连续签到 {streak} 天" if streak < 7 else "连续签到 7+ 天（满勤）"
                show_toast(
                    self,
                    f"签到成功！+{actual} 经验\n{streak_text}",
                    "success"
                )
                self.app.update_title_with_level()
                if hasattr(self.app, 'settingsInterface'):
                    self.app.settingsInterface.refresh_level_display()
                check_and_unlock_achievements()
                return
            else:
                show_toast(self, "签到失败，请重试", "error")
                return
        else:
            # 经验已满，但签到成功
            streak_text = f"连续签到 {streak} 天" if streak < 7 else "连续签到 7+ 天（满勤）"
            show_toast(
                self,
                f"签到成功！但今日经验已满，无法获得经验\n{streak_text}",
                "warning"   # 用警告色提示
            )
            # 仍触发成就检查
            check_and_unlock_achievements()
            return
