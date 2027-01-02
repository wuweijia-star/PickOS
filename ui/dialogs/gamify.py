# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""等级详情、成就与经验日志对话框"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QFormLayout, QMessageBox,
    QDialog, QFrame, QVBoxLayout, QHBoxLayout,
    QProgressBar, QScrollArea,
)
from PyQt6.QtCore import (Qt, QTimer)
import time

class LevelDetailDialog(QDialog):
    """等级详情对话框"""
    def __init__(self, parent=None):
        from app.config import load_config
        from ui.animation import animate_progress_bar
        from core.level import LEVEL_RANGES, LEVEL_TITLES, MAX_LEVEL, calculate_level_by_exp, get_level_progress
        from ui.styles import DIALOG_STYLE
        from core.experience import DAILY_LIMIT_TOTAL
        super().__init__(parent)
        self.setWindowTitle("🎖️ 等级详情")
        self.resize(420, 320)
        self.setStyleSheet(DIALOG_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        # 加载数据
        cfg = load_config()
        total_exp = cfg.get("total_experience", 0)
        total_records = cfg.get("total_records_count", 0)
        today_exp = cfg.get("today_experience", 0)
        level = calculate_level_by_exp(total_exp)
        level_range = LEVEL_RANGES.get(level, "")
        title = LEVEL_TITLES.get(level, "未知")
        combined = f"{level_range}·{title}" if level_range else title
        level_title = QLabel(f"Lv.{level}  「{combined}」")

        # 等级与称号（大号）
        level_title = QLabel(f"Lv.{level}  「{title}」")
        level_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        level_title.setStyleSheet("font-size: 28px; font-weight: bold; color: #64B5F6;")
        layout.addWidget(level_title)

        # 经验进度条
        exp_current, exp_needed, progress = get_level_progress(total_exp)
        if level >= MAX_LEVEL:
            progress_text = "已满级"
        else:
            progress_text = f"{exp_current:.0f} / {exp_current + exp_needed:.0f}"
        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)   # 起点先设为 0，动画从 0 缓动
        progress_bar.setFormat(f"{progress_text}  ({int(progress)}%)")
        progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(255,255,255,0.1);
                border-radius: 6px;
                height: 20px;
                text-align: center;
                color: #FFFFFF;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                border-radius: 6px;
            }
        """)
        layout.addWidget(progress_bar)
        # 延迟触发动画等对话框显示后再启动
        QTimer.singleShot(100, lambda pb=progress_bar, v=int(progress):
                          animate_progress_bar(pb, v))

        # 升级所需经验
        if level < MAX_LEVEL:
            need_label = QLabel(f"升级还需 {exp_needed:.0f} 经验")
            need_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            need_label.setStyleSheet("color: #A0A0B0; font-size: 14px;")
            layout.addWidget(need_label)

        # 分割线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background: #3A3A4A;")
        layout.addWidget(line)

        # 统计信息
        stats_layout = QFormLayout()
        stats_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        stats_layout.setSpacing(10)

        stats_layout.addRow("累计录入：", QLabel(str(total_records)))
        stats_layout.addRow("今日经验：", QLabel(f"{today_exp} / {DAILY_LIMIT_TOTAL}"))
        stats_layout.addRow("总经验：", QLabel(f"{total_exp:.0f}"))

        layout.addLayout(stats_layout)

        # 查看明细按钮
        detail_btn = QPushButton("📋 查看经验明细")
        detail_btn.clicked.connect(self.show_experience_log)
        layout.addWidget(detail_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # 关闭按钮
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # 确保窗口居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

    def show_experience_log(self):
        """弹出经验明细对话框"""
        dialog = ExperienceLogDialog(self)
        dialog.exec()
class AchievementDialog(QDialog):
    """成就总览面板"""
    def __init__(self, parent=None):
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("🏆 成就系统")
        self.resize(700, 500)
        self.setStyleSheet(DIALOG_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("🏆 成就系统")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")   
        scroll_widget.setAutoFillBackground(False)               
        self.grid_layout = QGridLayout(scroll_widget)
        self.grid_layout.setSpacing(8)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.load_achievements()

    def load_achievements(self):
        from app.config import load_config
        from core.level import calculate_level
        from core.achievements import ACHIEVEMENT_LIST
        cfg = load_config()
        unlocked = cfg.get("achievements", {})
        context = {
            "level": calculate_level(),
            "days_since_install": int((time.time() - cfg.get("install_time", time.time())) // 86400),
            "total_records": cfg.get("total_records_count", 0),
            "sign_in_streak": cfg.get("sign_in_streak", 0),
            "import_count": cfg.get("import_count", 0),
            "export_count": cfg.get("export_count", 0),
            "backup_count": cfg.get("backup_count", 0),
        }

        # 分组
        groups = {}
        for ach in ACHIEVEMENT_LIST:
            prefix = ach["aid"].split("_")[0] if "_" in ach["aid"] else "other"
            groups.setdefault(prefix, []).append(ach)

        group_titles = {
            "lv": "🏅 升级成就",
            "walk": "📆 使用历程",
            "import": "📂 导入成绩",
            "record": "📝 录入记录",
            "sign": "📅 签到",
            "export": "📤 导出备份",
            "backup": "💾 备份",
            "first": "🌟 初次启幕"
        }

        row = 0
        for group_name, group_achs in groups.items():
            title_label = QLabel(group_titles.get(group_name, group_name))
            title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #64B5F6; margin-top: 10px;")
            self.grid_layout.addWidget(title_label, row, 0, 1, 2)
            row += 1
            for ach in group_achs:
                aid = ach["aid"]
                unlocked_flag = unlocked.get(aid, False)
                progress = self._get_progress(aid, context)
                if unlocked_flag:
                    status_text = "✅ 已解锁"
                    color = "#4CAF50"
                elif progress is not None:
                    status_text = f"进度: {progress}"
                    color = "#FF9800"
                else:
                    status_text = "🔒 未解锁"
                    color = "#888888"

                card = QFrame()
                card.setStyleSheet("""
                    QFrame {
                        background: rgba(100, 181, 246, 0.1);
                        border-radius: 12px;
                        border: 1px solid #3A3A4A;
                        padding: 8px;
                    }
                """)
                card_layout = QHBoxLayout(card)
                card_layout.setContentsMargins(10, 5, 10, 5)
                name_label = QLabel(ach['name'])
                name_label.setStyleSheet("font-weight: bold; color: {_c['fg']};")
                desc_label = QLabel(f"{ach['desc']} (+{ach['exp']}经验)")
                desc_label.setStyleSheet("color: #A0A0B0; font-size: 12px;")
                status_label = QLabel(status_text)
                status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
                card_layout.addWidget(name_label)
                card_layout.addWidget(desc_label)
                card_layout.addStretch()
                card_layout.addWidget(status_label)
                self.grid_layout.addWidget(card, row, 0, 1, 2)
                row += 1

    def _get_progress(self, aid, context):
        if aid.startswith("lv_"):
            lv = int(aid.split("_")[1])
            return f"{context['level']}/{lv}" if context['level'] < lv else None
        elif aid.startswith("walk_"):
            days = int(aid.split("_")[1].replace("day", ""))
            return f"{context['days_since_install']}/{days}" if context['days_since_install'] < days else None
        elif aid.startswith("import_"):
            count = int(aid.split("_")[1])
            return f"{context['import_count']}/{count}" if context['import_count'] < count else None
        elif aid.startswith("record_"):
            count = 1 if aid == "record_first" else int(aid.split("_")[1])
            return f"{context['total_records']}/{count}" if context['total_records'] < count else None
        elif aid.startswith("sign_"):
            count = int(aid.split("_")[1])
            return f"{context['sign_in_streak']}/{count}" if context['sign_in_streak'] < count else None
        elif aid == "export_first":
            return f"{context['export_count']}/1" if context['export_count'] < 1 else None
        elif aid == "backup_first":
            return f"{context['backup_count']}/1" if context['backup_count'] < 1 else None
        return None
class ExperienceLogDialog(QDialog):
    """今日经验汇总卡片视图"""
    def __init__(self, parent=None):
        from app.theme import get_theme_colors
        from core.experience import DAILY_LIMIT_TOTAL
        super().__init__(parent)
        self.setWindowTitle("📋 今日经验明细")
        self.resize(500, 500)
        _c = get_theme_colors()
        self.setStyleSheet(f"""
            QDialog {{
                background: {_c['bg']};
                border-radius: 18px;
            }}
            QFrame {{
                background: {_c['bg_alt']};
                border-radius: 12px;
                border: 1px solid {_c['border_light']};
            }}
            QLabel {{
                color: {_c['fg']};
            }}
            QProgressBar {{
                border: none;
                background: rgba(150, 150, 150, 0.2);
                border-radius: 9px;
                text-align: center;
                color: {_c['fg_bright']};
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
                border-radius: 9px;
            }}
            QPushButton {{
                border-radius: 10px;
                padding: 8px 20px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: 1px solid rgba(100, 181, 246, 0.3);
                font-size: 15px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
                border-color: #64B5F6;
            }}
            QPushButton:pressed {{
                background: #1E88E5;
            }}
            QScrollArea {{
                border: none;
                background: transparent;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("📋 今日经验明细")
        title.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        self.card_layout = QVBoxLayout(scroll_widget)
        self.card_layout.setSpacing(10)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        self.total_widget = QWidget()
        total_layout = QHBoxLayout(self.total_widget)
        self.total_label = QLabel("今日总经验：")
        self.total_label.setStyleSheet(f"font-weight: bold; font-size: 16px; color: {_c['fg']};")
        total_layout.addWidget(self.total_label)
        self.total_progress = QProgressBar()
        self.total_progress.setRange(0, DAILY_LIMIT_TOTAL)
        self.total_progress.setFixedHeight(18)
        total_layout.addWidget(self.total_progress)
        self.total_value = QLabel("0 / 120")
        self.total_value.setStyleSheet("font-weight: bold; color: #64B5F6;")
        total_layout.addWidget(self.total_value)
        layout.addWidget(self.total_widget)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        clear_btn = QPushButton("🗑️ 清空日志")
        clear_btn.clicked.connect(self.clear_log)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(clear_btn)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        self.load_data()

    def load_data(self):
        from app.config import load_config
        from ui.animation import animate_progress_bar
        from core.experience import DAILY_LIMIT_ONLINE, DAILY_LIMIT_RECORD, DAILY_LIMIT_TOTAL, DEVICE_RUNTIME_DAILY_EXP, RECORD_EXP_PER_ENTRY, SIGN_IN_DAILY_BONUS, SIGN_IN_REWARDS, get_today_date
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cfg = load_config()
        today = get_today_date()
        today_exp = cfg.get("today_experience", 0)
        sources = []

        last_sign = cfg.get("last_sign_in_date", "")
        streak = cfg.get("sign_in_streak", 0)
        if last_sign == today:
            sign_exp = SIGN_IN_DAILY_BONUS if streak >= 7 else SIGN_IN_REWARDS.get(streak, 2)
            sign_progress = f"连续签到 {streak} 天"
            sign_earned = sign_exp
        else:
            sign_progress = "今日未签到"
            sign_earned = 0
        sources.append({"icon": "📅", "name": "签到", "progress": sign_progress, "earned": sign_earned, "max": None, "detail": f"+{sign_exp}" if last_sign == today else "未签到"})

        online_exp = cfg.get("today_online_exp", 0)
        online_sec = cfg.get("online_seconds_today", 0)
        online_min = online_sec // 60
        sources.append({"icon": "⏱️", "name": "在线计时", "progress": f"已在线 {online_min} 分钟", "earned": online_exp, "max": DAILY_LIMIT_ONLINE, "detail": f"{online_exp}/{DAILY_LIMIT_ONLINE}"})

        record_exp = cfg.get("today_record_exp", 0)
        record_count = record_exp // RECORD_EXP_PER_ENTRY
        sources.append({"icon": "📝", "name": "录入记录", "progress": f"已录入 {record_count} 条记录", "earned": record_exp, "max": DAILY_LIMIT_RECORD, "detail": f"{record_exp}/{DAILY_LIMIT_RECORD}"})

        last_device = cfg.get("last_device_day", "")
        device_exp = DEVICE_RUNTIME_DAILY_EXP if last_device == today else 0
        device_progress = "今日已领取" if last_device == today else "今日未领取"
        sources.append({"icon": "📱", "name": "设备运行", "progress": device_progress, "earned": device_exp, "max": None, "detail": f"+{DEVICE_RUNTIME_DAILY_EXP}" if last_device == today else "未领取"})

        for src in sources:
            card = self.create_card(src)
            self.card_layout.addWidget(card)

        QTimer.singleShot(100, lambda pb=self.total_progress, v=int(today_exp): animate_progress_bar(pb, v))
        self.total_value.setText(f"{today_exp} / {DAILY_LIMIT_TOTAL}")
        self.total_label.setText(f"今日总经验：{today_exp}")
        self.card_layout.addStretch()

    def create_card(self, src):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {_c['bg_alt']};
                border-radius: 12px;
                border: 1px solid {_c['border_light']};
                padding: 10px;
            }}
            QLabel {{
                color: {_c['fg']};
            }}
        """)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        icon_label = QLabel(src["icon"])
        icon_label.setStyleSheet("font-size: 28px; background: transparent;")
        layout.addWidget(icon_label)

        middle = QVBoxLayout()
        name_label = QLabel(src["name"])
        name_label.setStyleSheet(f"font-weight: bold; font-size: 15px; color: {_c['fg_bright']}; background: transparent;")
        progress_label = QLabel(src["progress"])
        progress_label.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 13px; background: transparent;")
        middle.addWidget(name_label)
        middle.addWidget(progress_label)
        layout.addLayout(middle, stretch=1)

        earned = src["earned"]
        max_val = src.get("max")
        detail_text = f"{earned}/{max_val}" if max_val is not None else src.get("detail", f"+{earned}")
        color = "#4CAF50" if earned > 0 else _c["fg_dim"]
        exp_label = QLabel(detail_text)
        exp_label.setStyleSheet(f"font-weight: bold; font-size: 15px; color: {color}; background: transparent;")
        layout.addWidget(exp_label)
        return card

    def clear_log(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        reply = QMessageBox.question(self, "确认清空", "确定要清空所有经验记录吗？此操作不可撤销！",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            cfg = load_config()
            cfg["experience_log"] = []
            save_config(cfg)
            show_toast(self, "经验日志已清空", "info")
