# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""设置页：主题、动画、密码、更新与关于入口"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QGroupBox, QMessageBox,
    QDialog, QFrame, QVBoxLayout, QHBoxLayout,
    QProgressBar, QInputDialog,
    QSpinBox, QScrollArea,QSizePolicy,
)
from PyQt6.QtGui import (QColor)
from app.theme import get_theme_colors
from PyQt6.QtCore import (Qt, QTimer, pyqtSignal)
from qfluentwidgets import (
    TitleLabel, SwitchButton
)
import json
import os
import shutil
import threading



ACCENT = "#4C8DF6"          
ACCENT_HOVER = "#3B7AE8"
ACCENT_DISABLED = "#9CBDF8"
DANGER = "#E5484D"


def _mix(c1_hex, c2_hex, ratio):
    """按比例混合两个 16 进制色，用于从 bg/fg 派生中性色层级。"""
    c1, c2 = QColor(c1_hex), QColor(c2_hex)
    r = int(c1.red() + (c2.red() - c1.red()) * ratio)
    g = int(c1.green() + (c2.green() - c1.green()) * ratio)
    b = int(c1.blue() + (c2.blue() - c1.blue()) * ratio)
    return "#%02X%02X%02X" % (r, g, b)


def _palette():
    """从当前主题派生一套中性色，深色/浅色/自定义都自适应。"""
    c = get_theme_colors()
    bg, fg = c["bg"], c["fg"]
    dark = QColor(bg).lightnessF() < 0.5
    return {
        "bg": bg,
        "fg": fg,
        "page": bg if dark else _mix(bg, fg, 0.04),
        "card": _mix(bg, fg, 0.06) if dark else bg,
        "row_hover": _mix(bg, fg, 0.10) if dark else _mix(bg, fg, 0.03),
        "border": _mix(bg, fg, 0.16) if dark else _mix(bg, fg, 0.10),
        "sub": _mix(fg, bg, 0.42),
        "chip": _mix(bg, fg, 0.10) if dark else _mix(bg, fg, 0.06),
        "handle": _mix(bg, fg, 0.24) if dark else _mix(bg, fg, 0.18),
        "handle_hover": _mix(bg, fg, 0.36) if dark else _mix(bg, fg, 0.30),
    }


def settings_qss(p):
    """设置页作用域样式表。只作用于 #settingsInterface 之下，不污染其它页面。"""
    return """
#settingsInterface {{ background: {page}; }}
QScrollArea#SettingsScroll {{ border: none; background: transparent; }}
QWidget#settingsContentWidget {{ background: transparent; }}
QScrollBar:vertical {{ width: 8px; background: transparent; margin: 0; }}
QScrollBar::handle:vertical {{ background: {handle}; border-radius: 4px; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background: {handle_hover}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}

/* 页头 */
QLabel#PageTitle {{ font-size: 22px; font-weight: 600; color: {fg}; }}
QLabel#PageSub {{ font-size: 13px; color: {sub}; margin-top: 2px; }}

/* 卡片 */
QFrame#PickCard {{ background: {card}; border: 1px solid {border}; border-radius: 14px; }}
QLabel#PickCardTitle {{ font-size: 14px; font-weight: 600; color: {fg}; }}
QLabel#PickCardDesc {{ font-size: 12px; color: {sub}; }}

/* 设置行 */
QWidget#PickRow {{ background: transparent; border: none; }}
QWidget#PickRow:hover {{ background: {row_hover}; border-radius: 10px; }}
QLabel#PickRowTitle {{ font-size: 14px; color: {fg}; border: none; background: transparent; }}
QLabel#PickRowDesc {{ font-size: 12px; color: {sub}; border: none; background: transparent; }}
QFrame#PickRowSep {{ background: {border}; border: none; max-height: 1px; min-height: 1px; }}
QLabel#PickValue {{ font-size: 13px; color: {sub}; border: none; background: transparent; }}

/* 行内按钮：右缘对齐，宽度统一 */
QPushButton#PickBtn {{
    background: {chip}; color: {fg}; border: 1px solid {border};
    border-radius: 8px; padding: 6px 16px; font-size: 13px; min-width: 104px;
}}
QPushButton#PickBtn:hover {{ background: {row_hover}; border-color: {handle}; }}
QPushButton#PickBtn:pressed {{ background: {border}; }}
QPushButton#PickBtnDanger {{
    background: transparent; color: {danger}; border: 1px solid {danger};
    border-radius: 8px; padding: 6px 16px; font-size: 13px; min-width: 104px;
}}
QPushButton#PickBtnDanger:hover {{ background: {danger}; color: #FFFFFF; }}
QPushButton#PickBack {{
    background: transparent; color: {sub}; border: 1px solid {border};
    border-radius: 8px; padding: 7px 20px; font-size: 13px;
}}
QPushButton#PickBack:hover {{ color: {fg}; background: {chip}; }}

/* 下拉与数字框：统一高度与宽度，右缘对齐 */
QComboBox#PickCombo, QSpinBox#PickSpin {{
    background: {chip}; color: {fg}; border: 1px solid {border};
    border-radius: 8px; padding: 5px 10px; font-size: 13px; min-height: 22px;
    selection-background-color: {accent};
}}
QComboBox#PickCombo:hover, QSpinBox#PickSpin:hover {{ border-color: {handle}; }}
QComboBox#PickCombo::drop-down {{ border: none; width: 20px; }}
QComboBox#PickCombo QAbstractItemView {{
    background: {card}; color: {fg}; border: 1px solid {border};
    border-radius: 8px; outline: 0; selection-background-color: {accent};
}}

/* 色块预览 */
QPushButton#PickSwatch {{ border-radius: 8px; font-size: 12px; font-weight: 600; }}

/* 顶部个人横幅 */
QFrame#PickBanner {{ background: {card}; border: 1px solid {border}; border-radius: 14px; }}
QLabel#PickLv {{ font-size: 30px; font-weight: 700; color: {accent}; }}
QLabel#PickBannerTitle {{ font-size: 18px; font-weight: 600; color: {fg}; border: none; background: transparent; }}
QProgressBar#PickExp {{
    border: none; background: {chip}; border-radius: 6px;
    max-height: 20px; text-align: center; color: {fg}; font-size: 12px;
}}
QProgressBar#PickExp::chunk {{ background: {accent}; border-radius: 6px; }}
""".format(danger=DANGER, accent=ACCENT, **p)


class Card(QFrame):
    """统一卡片：标题 + 副标题 + 若干设置行（行间自动分隔线）。"""

    def __init__(self, title, desc="", parent=None):
        super().__init__(parent)
        self.setObjectName("PickCard")
        box = QVBoxLayout(self)
        box.setContentsMargins(18, 16, 18, 8)
        box.setSpacing(10)

        head = QVBoxLayout()
        head.setSpacing(3)
        t = QLabel(title)
        t.setObjectName("PickCardTitle")
        head.addWidget(t)
        if desc:
            d = QLabel(desc)
            d.setObjectName("PickCardDesc")
            d.setWordWrap(True)
            head.addWidget(d)
        box.addLayout(head)

        self._body = QVBoxLayout()
        self._body.setSpacing(0)
        box.addLayout(self._body)
        self._count = 0

    def add_row(self, row):
        if self._count:
            sep = QFrame()
            sep.setObjectName("PickRowSep")
            sep.setFixedHeight(1)
            self._body.addWidget(sep)
        self._body.addWidget(row)
        self._count += 1
        return row


class Row(QWidget):
    """左侧「标题 + 副标题」，右侧控件；固定行高让所有控件右缘成一条直线。

    wide=True 用于控件较宽的行（如自定义配色），此时行高自适应。
    """

    def __init__(self, title, desc="", control=None, wide=False, danger=False, parent=None):
        super().__init__(parent)
        self.setObjectName("PickRow")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 10, 6, 10)
        lay.setSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(2)
        t = QLabel(title)
        t.setObjectName("PickRowTitle")
        t.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        left.addWidget(t)
        if desc:
            d = QLabel(desc)
            d.setObjectName("PickRowDesc")
            d.setWordWrap(True)
            left.addWidget(d)
        lay.addLayout(left, 1)

        if control is not None:
            if hasattr(control, "setSizePolicy"):
                control.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            lay.addWidget(control, 0, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        lay.addStretch(0)

        if wide:
            self.setMinimumHeight(64)
        else:
            self.setFixedHeight(66 if desc else 52)
        if danger:
            t.setStyleSheet("color: %s;" % DANGER)

def banner(self):
    """顶部个人横幅（原 level_frame）。返回 (frame, ) 并把 lv_label/title_label/progress_bar 挂到 self。"""
    frame = QFrame()
    frame.setObjectName("PickBanner")
    lay = QHBoxLayout(frame)
    lay.setContentsMargins(20, 16, 20, 16)
    lay.setSpacing(18)

    self.lv_label = QLabel("Lv.6")
    self.lv_label.setObjectName("PickLv")
    self.lv_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    self.lv_label.setFixedWidth(92)
    lay.addWidget(self.lv_label)

    mid = QWidget()
    midlay = QVBoxLayout(mid)
    midlay.setContentsMargins(0, 0, 0, 0)
    midlay.setSpacing(6)
    self.title_label = QLabel("")
    self.title_label.setObjectName("PickBannerTitle")
    midlay.addWidget(self.title_label)

    self.progress_bar = QProgressBar()
    self.progress_bar.setObjectName("PickExp")
    self.progress_bar.setRange(0, 100)
    self.progress_bar.setValue(0)
    self.progress_bar.setFormat("0 / 0 (0%)")
    self.progress_bar.setTextVisible(True)
    midlay.addWidget(self.progress_bar)
    lay.addWidget(mid, 1)

    detail = QPushButton("等级详情")
    detail.setObjectName("PickBtn")
    detail.clicked.connect(self.open_level_detail)
    lay.addWidget(detail, 0, Qt.AlignmentFlag.AlignVCenter)

    ach = QPushButton("成就")
    ach.setObjectName("PickBtn")
    ach.clicked.connect(self.open_achievement)
    lay.addWidget(ach, 0, Qt.AlignmentFlag.AlignVCenter)
    return frame



class SettingsInterface(QWidget):
    # 跨线程回传：has_update, latest_ver, changelog, url, error_msg
    _update_result_signal = pyqtSignal(bool, str, str, str, str)

    def __init__(self, parent):
        super().__init__(parent)
        self.app = parent
        self.setObjectName("settingsInterface")
        self._update_result_signal.connect(self._handle_update_result)
        self.build_ui()

    def build_ui(self):
        """补丁"""
        from app.config import load_config
        from app.constants import CURRENT_VERSION

        cfg = load_config()          # 只读一次，替代原来散落的 6 次 load_config()
        p = _palette()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea(self)
        scroll.setObjectName("SettingsScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        content.setObjectName("settingsContentWidget")
        main = QVBoxLayout(content)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(16)

        # ---- 页头 ----
        head = QVBoxLayout()
        head.setSpacing(2)
        title = QLabel("系统设置")
        title.setObjectName("PageTitle")
        sub = QLabel("界面外观、录入规则、数据与更新")
        sub.setObjectName("PageSub")
        head.addWidget(title)
        head.addWidget(sub)
        main.addLayout(head)

        main.addWidget(banner(self))

        # ---- 两列卡片 ----
        grid = QGridLayout()
        grid.setContentsMargins(0, 4, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(16)
        right = QVBoxLayout()
        right.setSpacing(16)

        # 外观与主题
        c = Card("外观与主题", "主题色切换后需重启程序生效")
        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("PickCombo")
        self.theme_combo.setFixedWidth(140)
        self.theme_combo.addItems(["深色", "浅色（默认）", "自定义"])
        _mode_map = {"dark": "深色", "light": "浅色（默认）", "custom": "自定义"}
        _cur_mode = cfg.get("theme_mode", "light")
        self.theme_combo.setCurrentText(_mode_map.get(_cur_mode, "浅色（默认）"))
        self.theme_combo.currentTextChanged.connect(self.on_theme_changed)
        c.add_row(Row("主题模式", "", self.theme_combo))

        self.theme_custom_widget = QWidget()
        crow = QHBoxLayout(self.theme_custom_widget)
        crow.setContentsMargins(0, 0, 0, 0)
        crow.setSpacing(8)
        self.theme_bg_btn = QPushButton()
        self.theme_bg_btn.setObjectName("PickSwatch")
        self.theme_bg_btn.setFixedSize(96, 30)
        self.theme_bg_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_bg_btn.clicked.connect(self.pick_theme_bg)
        self.theme_fg_btn = QPushButton()
        self.theme_fg_btn.setObjectName("PickSwatch")
        self.theme_fg_btn.setFixedSize(96, 30)
        self.theme_fg_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_fg_btn.clicked.connect(self.pick_theme_fg)
        crow.addWidget(QLabel("窗口"))
        crow.addWidget(self.theme_bg_btn)
        crow.addWidget(QLabel("文字"))
        crow.addWidget(self.theme_fg_btn)
        c.add_row(Row("自定义配色", "仅在「自定义」模式下可用", self.theme_custom_widget, wide=True))
        left.addWidget(c)
        self._refresh_theme_color_preview()
        self.theme_custom_widget.setVisible(_cur_mode == "custom")

        # 动效
        c = Card("动效", "以下选项在各自对话框内保存")
        b = QPushButton("动画设置")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_animation_settings)
        c.add_row(Row("开机与进度条动画", "启动画面、进度缓动等", b))
        b = QPushButton("粒子效果")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_particle_settings)
        c.add_row(Row("窗口与鼠标粒子", "背景粒子、点击与拖拽粒子", b))
        left.addWidget(c)

        # 录入与事由
        c = Card("录入与事由")
        b = QPushButton("管理事由")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_reason_manager)
        c.add_row(Row("事由管理", "维护加分与扣分的事由列表", b))

        self.shortcut_switch = SwitchButton(self)
        self.shortcut_switch.setChecked(cfg.get("enable_reason_number_shortcut", True))
        self.shortcut_switch.checkedChanged.connect(self.toggle_shortcut)
        c.add_row(Row("数字快捷选择", "焦点在事由框时按数字键选中事由", self.shortcut_switch))

        self.record_limit_spin = QSpinBox()
        self.record_limit_spin.setObjectName("PickSpin")
        self.record_limit_spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.record_limit_spin.setFixedWidth(140)
        self.record_limit_spin.setRange(10, 1000)
        self.record_limit_spin.setSingleStep(10)
        self.record_limit_spin.setValue(cfg.get("recent_records_limit", 100))
        self.record_limit_spin.valueChanged.connect(self.on_record_limit_changed)
        c.add_row(Row("最近记录条数", "录入页「录入记录」窗口中生效", self.record_limit_spin))
        left.addWidget(c)

        # 成绩与总览
        c = Card("成绩与总览")
        b = QPushButton("管理科目")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_subject_manager)
        c.add_row(Row("科目管理", "单科王与考试加分规则，可设置是否使用赋分列", b))

        self.overview_spin = QSpinBox()
        self.overview_spin.setObjectName("PickSpin")
        self.overview_spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.overview_spin.setFixedWidth(140)
        self.overview_spin.setRange(1, 30)
        self.overview_spin.setValue(cfg.get("overview_top_n", 5))
        self.overview_spin.valueChanged.connect(self.on_overview_n_changed)
        c.add_row(Row("进步/退步显示人数", "总览页前后各显示的条目数", self.overview_spin))

        self.rank_combo = QComboBox()
        self.rank_combo.setObjectName("PickCombo")
        self.rank_combo.setFixedWidth(140)
        self.rank_combo.addItems(["赋分总分", "赋分校名", "赋分班名"])
        self.rank_combo.setCurrentText(cfg.get("overview_rank_by", "赋分总分"))
        self.rank_combo.currentTextChanged.connect(self.on_rank_by_changed)
        c.add_row(Row("进退步依据", "总览排名所采用的成绩口径", self.rank_combo))
        left.addWidget(c)

            # 安全
        c = Card("安全")
        b = QPushButton("密码设置")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_password_settings)
        c.add_row(Row("启动密码", "开启后每次启动需验证密码", b))

        # 生物识别解锁
        self.biometric_switch = SwitchButton(self)
        self.biometric_switch.setChecked(False)
        self.biometric_switch.checkedChanged.connect(self.toggle_biometric_unlock)
        c.add_row(Row("生物识别解锁", "支持指纹 / 人脸识别快速验证（开发中）", self.biometric_switch))
        right.addWidget(c)

        # 数据管理
        c = Card("数据管理", "涉及删除的操作均有二次确认")
        b = QPushButton("切换名单")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.app.show_change_file)
        c.add_row(Row("名单管理", "更换当前使用的学生名单文件", b))

        b = QPushButton("存储空间")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_storage_analyzer)
        c.add_row(Row("存储占用", "查看数据目录分组统计并清理", b))

        b = QPushButton("重置积分")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.app.reset_scores)
        c.add_row(Row("积分管理", "清空全部积分记录", b))

        b = QPushButton("格式化数据")
        b.setObjectName("PickBtnDanger")
        b.clicked.connect(self.format_data)
        c.add_row(Row("危险操作", "删除 user 目录内全部数据并重启", b, danger=True))
        right.addWidget(c)

        # 更新与帮助
        c = Card("更新与帮助")
        self.auto_update_switch = SwitchButton(self)
        self.auto_update_switch.setChecked(cfg.get("auto_check_update", True))
        self.auto_update_switch.checkedChanged.connect(self.toggle_auto_update)
        c.add_row(Row("自动检查更新", "每天首次启动时静默检查一次", self.auto_update_switch))

        ver = QLabel("当前 %s" % CURRENT_VERSION)
        ver.setObjectName("PickValue")
        c.add_row(Row("版本更新", "检查是否有可用新版本", ver))

        b = QPushButton("检查更新")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.check_for_updates)
        c.add_row(Row("立即检查", "手动触发一次版本检查", b))

        b = QPushButton("使用指南")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_user_guide)
        c.add_row(Row("使用指南", "功能说明、快捷键与常见问题", b))

        b = QPushButton("新手引导")
        b.setObjectName("PickBtn")
        b.clicked.connect(self.open_onboarding)
        c.add_row(Row("新手引导", "重新播放首次启动引导", b))
        right.addWidget(c)

        grid.addLayout(left, 0, 0)
        grid.addLayout(right, 0, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        main.addLayout(grid)

        # ---- 底部：返回左下，不再居中孤立 ----
        foot = QHBoxLayout()
        foot.setContentsMargins(0, 8, 0, 0)
        back = QPushButton("返回主菜单")
        back.setObjectName("PickBack")
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        foot.addWidget(back)
        foot.addStretch(1)
        main.addLayout(foot)
        main.addStretch(1)

        scroll.setWidget(content)
        outer.addWidget(scroll)

        self.setStyleSheet(settings_qss(p))

    # 成就按钮回调
    def open_achievement(self):
        from ui.dialogs.gamify import AchievementDialog
        dialog = AchievementDialog(self)
        dialog.exec()

    def check_for_updates(self):
        """手动版的检查：想查几次查几次，跟每天一次的自动检查互不干涉"""
        from ui.notifications import show_toast
        show_toast(self, "正在检查更新，请稍候...", "info")

        def check_thread():
            from app.updater import UpdateManager
            try:
                has_update, latest_ver, changelog, url = UpdateManager.check_update()
                self._update_result_signal.emit(
                    bool(has_update), latest_ver or "", changelog or "", url or "", ""
                )
            except Exception as e:
                self._update_result_signal.emit(False, "", "", "", str(e))

        threading.Thread(target=check_thread, daemon=True).start()

    def _handle_update_result(self, has_update, latest_ver, changelog, url, error_msg):
        """在主线程里收到信号后处理 UI"""
        from ui.notifications import show_toast
        from ui.dialogs.update import _NeuUpdateWindow
        from app.constants import CURRENT_VERSION
        if error_msg:
            show_toast(self, error_msg, "error", duration=5000)
            return
        if has_update:
            self._update_window = _NeuUpdateWindow(latest_ver, changelog, url)
            self._update_window.show()
        else:
            if latest_ver:
                show_toast(self, f"当前已是最新版本 ({CURRENT_VERSION})", "success")
            else:
                show_toast(self, "获取版本信息失败，请查看控制台日志", "error")

    def open_user_guide(self):
        """打开使用指南对话框"""
        from ui.dialogs.user_guide import UserGuideDialog
        dialog = UserGuideDialog(self)
        dialog.exec()

    def open_onboarding(self):
        """重新打开新手引导（引导完成后不隐藏主窗口）"""
        from ui.onboarding import OnboardingWindow
        main_win = self.app  # SettingsInterface.app 就是 MainWindow

        # 如果已经打开着引导窗口，先关掉旧的，避免重复叠加
        old = getattr(self, "_onboarding", None)
        if old is not None:
            try:
                old.close()
            except Exception:
                pass
            self._onboarding = None

        def _on_finish():
            # 引导关闭（无论完成还是 Alt+F4）都走这里
            self._onboarding = None
         
            try:
                if hasattr(main_win, "inputInterface"):
                    main_win.inputInterface.update_student_list()
            except Exception:
                pass
            try:
                if hasattr(main_win, "refresh_ranking"):
                    main_win.refresh_ranking()
            except Exception:
                pass
            # 把焦点还给主窗口
            try:
                main_win.raise_()
                main_win.activateWindow()
            except Exception:
                pass

        try:
            self._onboarding = OnboardingWindow(main_win, on_finish=_on_finish)
            self._onboarding.show()
            self._onboarding.raise_()
            self._onboarding.activateWindow()
        except Exception as e:
            import traceback
            print("❌ 打开新手引导失败：")
            traceback.print_exc()
            QMessageBox.warning(self, "错误", f"打开新手引导失败：{e}")

    def open_storage_analyzer(self):
        """打开存储空间分析对话框"""
        from ui.dialogs.storage import StorageAnalyzerDialog
        dialog = StorageAnalyzerDialog(self)
        dialog.exec()

    def on_theme_changed(self, text):
        from app.config import load_config, save_config
        mode_map = {"深色": "dark", "浅色（默认）": "light", "自定义": "custom"}
        mode = mode_map.get(text, "light")
        cfg = load_config()
        cfg["theme_mode"] = mode
        save_config(cfg)
        self.theme_custom_widget.setVisible(mode == "custom")
        if mode == "custom":
            self._refresh_theme_color_preview()
        # 颜色切换后都询问是否重启
        self._ask_restart_for_theme()
            

    def _refresh_theme_color_preview(self):
        from app.config import load_config
        cfg = load_config()
        bg = cfg.get("theme_bg", "#16161E")
        fg = cfg.get("theme_fg", "#E0E0E0")
        self.theme_bg_btn.setText(bg)
        self.theme_bg_btn.setStyleSheet(
            f"background: {bg}; color: {fg}; "
            f"border: 1px solid #888; border-radius: 6px; font-size: 12px;"
        )
        self.theme_fg_btn.setText(fg)
        self.theme_fg_btn.setStyleSheet(
            f"background: {fg}; color: {bg}; "
            f"border: 1px solid #888; border-radius: 6px; font-size: 12px;"
        )

    def pick_theme_bg(self):
        from app.config import load_config, save_config
        from PyQt6.QtWidgets import QColorDialog
        cfg = load_config()
        current = QColor(cfg.get("theme_bg", "#16161E"))
        color = QColorDialog.getColor(current, self, "选择窗口颜色")
        if color.isValid():
            cfg["theme_bg"] = color.name()
            save_config(cfg)
            self._refresh_theme_color_preview()
            self._ask_restart_for_theme()

    def pick_theme_fg(self):
        from app.config import load_config, save_config
        from PyQt6.QtWidgets import QColorDialog
        cfg = load_config()
        current = QColor(cfg.get("theme_fg", "#E0E0E0"))
        color = QColorDialog.getColor(current, self, "选择文字颜色")
        if color.isValid():
            cfg["theme_fg"] = color.name()
            save_config(cfg)
            self._refresh_theme_color_preview()
            self._ask_restart_for_theme()


    

    def open_reason_manager(self):
        from ui.dialogs.lists import ReasonManagerDialog
        dialog = ReasonManagerDialog(self, self.app)
        dialog.exec()

    def toggle_shortcut(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        checked = self.shortcut_switch.isChecked()
        cfg = load_config()
        cfg["enable_reason_number_shortcut"] = checked
        save_config(cfg)
        show_toast(self, "设置已保存", "info")
        # 通知录入页面更新配置
        self.app.refresh_input_shortcut()

    def toggle_auto_update(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        checked = self.auto_update_switch.isChecked()
        cfg = load_config()
        cfg["auto_check_update"] = checked
        save_config(cfg)
        show_toast(
            self,
            "已开启自动检查，每天首次启动时查一次" if checked else "已关闭自动检查更新，可在需要时手动检查",
            "success",
        )

    def on_record_limit_changed(self, value):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["recent_records_limit"] = value
        save_config(cfg)
        show_toast(self, f"最近记录显示条数已设为 {value}", "info")

    def on_overview_n_changed(self, value):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["overview_top_n"] = value
        save_config(cfg)
        show_toast(self, f"总览显示人数已设为 {value}", "info")
        if self.app.scoreInterface and getattr(self.app.scoreInterface, 'current_exam', None) == "总览":
            self.app.scoreInterface.display_overview()

    def on_rank_by_changed(self, value):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        cfg["overview_rank_by"] = value
        save_config(cfg)
        show_toast(self, f"排行榜依据已切换至：{value}", "info")
        # 若当前在总览视图，立即刷新
        if self.app.scoreInterface and getattr(self.app.scoreInterface, 'current_exam', None) == "总览":
            self.app.scoreInterface.display_overview()

    def format_data(self):
        """格式化所有数据（三次确认后删除 user 文件夹并重启）"""
        from ui.notifications import show_toast
        from app.config import _make_default_config
        from ui.styles import DIALOG_STYLE
        from app.constants import BACKUP_DIR, CONFIG_JSON, DATA_DIR, EXPORT_DIR, USER_DIR
        #  第一次确认
        msg_box1 = QMessageBox(self)
        msg_box1.setWindowTitle("确认格式化")
        msg_box1.setText("⚠️ 是否确定要格式化所有数据？\n此操作将 **永久删除** 所有用户数据（包括名单、积分、配置、便签等），并重启程序。")
        msg_box1.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box1.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box1.setStyleSheet(DIALOG_STYLE)   # 跟随主题
        if msg_box1.exec() != QMessageBox.StandardButton.Yes:
            return

        # 第二次确认
        msg_box2 = QMessageBox(self)
        msg_box2.setWindowTitle("二次确认")
        msg_box2.setText("格式化将删除全部数据，确认继续？")
        msg_box2.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box2.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box2.setStyleSheet(DIALOG_STYLE)   # 直接复用，不需要再引用 msg_box1
        if msg_box2.exec() != QMessageBox.StandardButton.Yes:
            return

        # 输入验证
        text, ok = QInputDialog.getText(
            self,
            "输入验证",
            "请输入“确认格式化”以继续：",
            QLineEdit.EchoMode.Normal
        )
        if not ok or text.strip() != "确认格式化":
            show_toast(self, "输入错误，操作取消", "warning")
            return

        #执行删除
        try:
            if os.path.exists(USER_DIR):
                shutil.rmtree(USER_DIR)
                show_toast(self, "✅ 数据已格式化，程序即将重启", "success")
            else:
                show_toast(self, "user 文件夹不存在，无需格式化", "info")
                return
        except Exception as e:
            show_toast(self, f"格式化失败：{e}", "error")
            return

        # 立即重建目录和默认配置文件 
        os.makedirs(USER_DIR, exist_ok=True)
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(EXPORT_DIR, exist_ok=True)
        os.makedirs(BACKUP_DIR, exist_ok=True)

        # 生成默认配置
        default_cfg = _make_default_config()
        with open(CONFIG_JSON, "w", encoding="utf-8") as f:
            json.dump(default_cfg, f, ensure_ascii=False, indent=2)

    
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("操作完成")
        msg_box.setText("✅ 数据已删除，程序将自动重启。")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg_box.setDefaultButton(QMessageBox.StandardButton.Ok)
        msg_box.setStyleSheet(DIALOG_STYLE)   
        msg_box.exec()

        # 延迟重启
        QTimer.singleShot(1000, self._restart_app)

    def _restart_app(self):
        """重启当前应用程序"""
        import subprocess
        import sys
       
        try:
            app = QApplication.instance()
            if app is not None and hasattr(app, "single_instance_manager"):
                app.single_instance_manager.stop_server()
        except Exception as e:
            print(f"停止单实例服务失败：{e}")
        if getattr(sys, "frozen", False):
            subprocess.Popen([sys.executable] + sys.argv[1:])
        else:
            subprocess.Popen([sys.executable] + sys.argv)
        QApplication.quit()

    def _ask_restart_for_theme(self):
        """主题修改后弹出确认框"""
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        dialog = QDialog(self)
        dialog.setWindowTitle("主题已保存")
        dialog.setFixedSize(460, 180)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {_c['bg']};
                border-radius: 18px;
            }}
            QLabel {{
                color: {_c['fg']};
                font-size: 15px;
            }}
            QPushButton {{
                border-radius: 10px;
                padding: 8px 24px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: 1px solid rgba(100, 181, 246, 0.3);
                min-width: 100px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #42A5F5, stop:1 #1E88E5);
                border-color: #64B5F6;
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
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        label = QLabel("主题颜色已保存，是否立即重启程序以应用新主题？")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        layout.addWidget(label)

        # 按钮行：左「重启」、右「取消」
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        btn_layout.addStretch()

        restart_btn = QPushButton("🔄 重启")
        restart_btn.setFixedWidth(120)
        restart_btn.clicked.connect(dialog.accept)

        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.setFixedWidth(120)
        cancel_btn.clicked.connect(dialog.reject)

        btn_layout.addWidget(restart_btn)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        dialog.move(screen.center() - dialog.rect().center())

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._restart_app()

    

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_level_display()

    def refresh_level_display(self):
        from app.config import load_config
        from ui.animation import animate_progress_bar
        from core.level import LEVEL_RANGES, LEVEL_TITLES, MAX_LEVEL, calculate_level, get_level_progress
        if not hasattr(self, 'lv_label') or not hasattr(self, 'title_label') or not hasattr(self, 'progress_bar'):
            return
        cfg = load_config()
        total_exp = cfg.get("total_experience", 0)
        total_records = cfg.get("total_records_count", 0)
        level = calculate_level()
        title = LEVEL_TITLES.get(level, "未知")
        level_range = LEVEL_RANGES.get(level, "")
        combined = f"{level_range}·{title}" if level_range else title

        # 更新左侧等级数字
        self.lv_label.setText(f"Lv.{level}")

        # 更新称号
        self.title_label.setText(combined)

        # 更新进度条（带缓动动画）
        exp_current, exp_needed, progress = get_level_progress(total_exp)
        if level >= MAX_LEVEL:
            animate_progress_bar(self.progress_bar, 100)
            self.progress_bar.setFormat("已满级")
        else:
            animate_progress_bar(self.progress_bar, int(progress))
            self.progress_bar.setFormat(f"{exp_current:.0f} / {exp_current + exp_needed:.0f}  ({int(progress)}%)")

    def open_level_detail(self):
        """打开等级详情对话框"""
        from ui.dialogs.gamify import LevelDetailDialog
        dialog = LevelDetailDialog(self)
        dialog.exec()

    def open_animation_settings(self):
        """打开动画设置对话框"""
        from ui.dialogs.animation_settings import AnimationSettingsDialog
        dialog = AnimationSettingsDialog(self)
        dialog.exec()

    def open_particle_settings(self):
        """打开粒子效果设置对话框"""
        from ui.dialogs.animation_settings import ParticleSettingsDialog
        dialog = ParticleSettingsDialog(self)
        dialog.exec()

    def open_subject_manager(self):
        from ui.dialogs.subjects import SubjectManagerDialog
        dialog = SubjectManagerDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                if hasattr(self.app, 'scoreInterface') and self.app.scoreInterface is not None:
                    self.app.scoreInterface.load_saved_data()
            except Exception as e:
                print(f"刷新成绩页失败：{e}")

    def open_password_settings(self):
        """打开密码设置对话框（新拟物风格）"""
        from app.config import load_config
        from ui.dialogs.password import PasswordPromptDialog, PasswordSettingsDialog
        cfg = load_config()
        if cfg.get("password_hash", ""):
            # 如果已有密码，必须先通过身份验证
            dlg = PasswordPromptDialog(self)
            if dlg.exec() != QDialog.DialogCode.Accepted:
                return
        dialog = PasswordSettingsDialog(self)
        dialog.exec()

    def toggle_biometric_unlock(self, checked=False):
        """生物识别解锁"""
        from ui.notifications import show_toast
        if checked:
            show_toast(self, "生物识别解锁正在开发中，敬请期待", "info")
            # 先还原为关闭状态，避免误以为已开启
            self.biometric_switch.blockSignals(True)
            self.biometric_switch.setChecked(False)
            self.biometric_switch.blockSignals(False)