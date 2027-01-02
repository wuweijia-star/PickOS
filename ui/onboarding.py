# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""首次启动引导各阶段与引导窗"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFileDialog, QMessageBox,
    QDialog, QVBoxLayout, QHBoxLayout,
    QGraphicsOpacityEffect,
)
from PyQt6.QtGui import (QColor, QFont, QPainter)
from PyQt6.QtCore import (Qt, QTimer, QPointF, 
                          QPropertyAnimation, QVariantAnimation,
                          QEasingCurve)


# 新手引导
class _HelloWidget(QWidget):
    """Hello文字动画"""
    COLOR = "#5a6b8c"     
    CHARS = ["H", "e", "l", "l", "o"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background:transparent;")
        self._progresses = [0.0] * 5
        self._anims = []
        self._font = QFont("Segoe UI")
        self._font.setPixelSize(200)
        self._font.setWeight(QFont.Weight.Bold)
        self._finished_callback = None

    def start_animation(self, on_finished=None):
        self._progresses = [0.0] * 5
        self._finished_callback = on_finished
        self._anims.clear()
        self.update()

        for i in range(5):
            anim = QVariantAnimation(self)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setDuration(650)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.valueChanged.connect(lambda v, idx=i: self._set_progress(idx, v))
            QTimer.singleShot(i * 150, anim.start)
            self._anims.append(anim)

        total_ms = 4 * 150 + 650 + 300
        QTimer.singleShot(total_ms, self._on_anim_done)

    def _on_anim_done(self):
        if self._finished_callback:
            self._finished_callback()

    def _set_progress(self, idx, v):
        self._progresses[idx] = float(v)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setFont(self._font)

        fm = painter.fontMetrics()
        char_widths = [fm.horizontalAdvance(c) for c in self.CHARS]
        total_width = sum(char_widths)

        x = (self.width() - total_width) / 2
        baseline_y = (self.height() + fm.ascent() - fm.descent()) / 2

        base_color = QColor(self.COLOR)
        for i, char in enumerate(self.CHARS):
            progress = self._progresses[i]
            if progress <= 0:
                x += char_widths[i]
                continue
            c = QColor(base_color)
            c.setAlpha(int(255 * min(1.0, progress)))
            painter.setPen(c)
            offset_y = (1 - progress) * 45
            painter.drawText(QPointF(x, baseline_y + offset_y), char)
            x += char_widths[i]
def _make_round_neu_button(text, size=180, font_size=28):
    """快速创建一个 180×180 的圆形新拟物按钮"""
    from ui.widgets.neu import _NeuRoundButton
    btn = _NeuRoundButton(text)
  
    btn._blur = 8
    btn._distance = 4
    btn._font.setPointSize(font_size)
    btn.setFixedSize(size, size)  
    btn._cache = None
    return btn
def _animate_stage_enter(card, buttons=None,
                         card_duration=450, btn_duration=350, btn_stagger=80):
    """阶段入场动画"""
    anims = []

    if card is not None:
        
        card.setGraphicsEffect(None)
        eff = QGraphicsOpacityEffect(card)
        eff.setOpacity(0.0)         
        card.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity", card)
        anim.setDuration(card_duration)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(lambda c=card: c.setGraphicsEffect(None))
        anim.start()
        card._enter_anim = anim
        anims.append(anim)

    if buttons:
        for i, btn in enumerate(buttons):
            if btn is None:
                continue
            btn.setGraphicsEffect(None)
            b_eff = QGraphicsOpacityEffect(btn)
            b_eff.setOpacity(0.0)    # ← 同上
            btn.setGraphicsEffect(b_eff)
            b_anim = QPropertyAnimation(b_eff, b"opacity", btn)
            b_anim.setDuration(btn_duration)
            b_anim.setStartValue(0.0)
            b_anim.setEndValue(1.0)
            b_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            b_anim.finished.connect(lambda b=btn: b.setGraphicsEffect(None))
            QTimer.singleShot(btn_stagger * (i + 1), b_anim.start)
            btn._enter_anim = b_anim
            anims.append(b_anim)

    return anims
def _fade_in_widget(widget, duration=600):
    """让 widget 淡入"""
    eff = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(eff)
    eff.setOpacity(0.0)
    anim = QPropertyAnimation(eff, b"opacity")
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setDuration(duration)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    anim.start()
    widget._fade_anim = anim
    return anim
class _HelloStage(QWidget):
    def __init__(self, on_next):
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_next = on_next
        self._btn_anim = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(20)

        #保证Hello垂直居中
        layout.addStretch(1)
        self.hello_widget = _HelloWidget()
        self.hello_widget.setFixedSize(900, 350)
        layout.addWidget(self.hello_widget, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)

        # 按钮放在固定高度容器里
   
        btn_container = QWidget()
        btn_container.setFixedHeight(200)
        btn_container.setStyleSheet("background:transparent;")
        btn_inner = QHBoxLayout(btn_container)
        btn_inner.setContentsMargins(0, 0, 0, 0)
        btn_inner.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.next_btn = _make_round_neu_button("→", 180, 42)
        self.next_btn.clicked.connect(self.on_next)
        self.next_btn.setVisible(False)
        btn_inner.addWidget(self.next_btn)

        layout.addWidget(btn_container)

    def start(self):
        self.next_btn.setVisible(False)
        if self.next_btn.graphicsEffect():
            self.next_btn.setGraphicsEffect(None)
        self.hello_widget.start_animation(on_finished=self._show_button)

    def _show_button(self):
        self.next_btn.setVisible(True)
        self._btn_anim = _fade_in_widget(self.next_btn, 600)
class _AgreementStage(QWidget):
    """用户协议与隐私政策同意阶段"""

    def __init__(self, on_agree, on_decline):
        from ui.widgets.neu import _NeuTipCard
        from app.constants import EULA_DOC_NAMES, PRIVACY_DOC_NAMES
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_agree = on_agree
        self.on_decline = on_decline

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 30, 0, 40)
        layout.setSpacing(20)

        self.tip_card = _NeuTipCard(
            "欢迎使用 PickOS\n"
            "请认真阅读并同意遵守《用户协议》与《隐私政策》\n"
            "点击下方按钮查看具体内容",
            font_size=15,
        )
        self.tip_card.setFixedSize(780, 200)

        layout.addStretch(1)
        layout.addWidget(self.tip_card, alignment=Qt.AlignmentFlag.AlignCenter)

        # 查看文档按钮行
        view_row = QHBoxLayout()
        view_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        view_row.setSpacing(40)

        self.eula_btn = self._make_link_button("查看用户协议")
        self.eula_btn.clicked.connect(
            lambda: self._open_doc("用户协议", EULA_DOC_NAMES)
        )
        view_row.addWidget(self.eula_btn)

        self.privacy_btn = self._make_link_button("查看隐私政策")
        self.privacy_btn.clicked.connect(
            lambda: self._open_doc("隐私政策", PRIVACY_DOC_NAMES)
        )
        view_row.addWidget(self.privacy_btn)

        layout.addLayout(view_row)
        layout.addStretch(1)

        # 同意 / 拒绝
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(60)

        self.agree_btn = _make_round_neu_button("同意", 180, 28)
        self.agree_btn.clicked.connect(self.on_agree)
        btn_row.addWidget(self.agree_btn)

        self.decline_btn = _make_round_neu_button("拒绝", 180, 28)
        self.decline_btn.clicked.connect(self.on_decline)
        btn_row.addWidget(self.decline_btn)

        layout.addLayout(btn_row)

    @staticmethod
    def _make_link_button(text):
        from ui.widgets.neu import _NeuButton
        btn = _NeuButton(text)
        btn.setFixedSize(300, 110)
        btn._radius = 28.0
        btn._blur = 8
        btn._distance = 4
        btn._cache = None
        btn._font.setPointSize(18)
        return btn

    def _open_doc(self, name, file_names):
        from ui.dialogs.legal import LegalDocumentDialog
        try:
            dlg = LegalDocumentDialog(self, name, file_names)
            dlg.exec()
        except Exception as e:
            QMessageBox.warning(self, "错误", f"打开{name}失败：{e}")

    def start(self):
        _animate_stage_enter(
            self.tip_card,
            [self.eula_btn, self.privacy_btn, self.agree_btn, self.decline_btn],
        )
class _ShortcutStage(QWidget):
    def __init__(self, on_yes, on_no):
        from ui.widgets.neu import _NeuTipCard
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_yes = on_yes
        self.on_no = on_no

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 40, 0, 40)
        layout.setSpacing(20)

        # 上方：凸起的新拟物圆角卡片，文字居中
        self.tip_card = _NeuTipCard("是否创建桌面快捷方式？\n""（仅支持Windows）", font_size=18)
        self.tip_card.setFixedSize(620, 160)

        layout.addStretch(1)
        layout.addWidget(self.tip_card, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)

        # 下方：两个按钮水平居中
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(60)

        yes_btn = _make_round_neu_button("创建", 180, 28)
        yes_btn.clicked.connect(self.on_yes)
        btn_row.addWidget(yes_btn)
        self.yes_btn = yes_btn

        no_btn = _make_round_neu_button("稍后", 180, 28)
        no_btn.clicked.connect(self.on_no)
        btn_row.addWidget(no_btn)
        self.no_btn = no_btn

        layout.addLayout(btn_row)

    def start(self):                           
        _animate_stage_enter(self.tip_card, [self.yes_btn, self.no_btn])
class _ClassStage(QWidget):
    """配置名单阶段"""

    def __init__(self, on_pick, on_skip):
        from ui.widgets.neu import _NeuTipCard
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_pick = on_pick
        self.on_skip = on_skip

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 30, 0, 40)
        layout.setSpacing(20)

        # 上方：凸起卡片，两行文字居中
        self.tip_card = _NeuTipCard(
            "请配置班级名单文件\n"
            "Excel 格式，需包含「学号」和「姓名」两列\n"
            "（可在设置-数据里进行配置与更改）",
            font_size=14,
        )
        self.tip_card.setFixedSize(780, 200)

        layout.addStretch(1)
        layout.addWidget(self.tip_card, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)

        # 下方：「配置」+「稍后」两个同尺寸圆形按钮，左右排布
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(60)

        self.pick_btn = _make_round_neu_button("配置", 180, 28)
        self.pick_btn.clicked.connect(self.on_pick)
        btn_row.addWidget(self.pick_btn)

        self.skip_btn = _make_round_neu_button("稍后", 180, 28)
        self.skip_btn.clicked.connect(self.on_skip)
        btn_row.addWidget(self.skip_btn)

        layout.addLayout(btn_row)

    def start(self):
        _animate_stage_enter(self.tip_card, [self.pick_btn, self.skip_btn])
class _SubjectStage(QWidget):
    """配置考试科目"""

    def __init__(self, on_config, on_skip):
        from ui.widgets.neu import _NeuTipCard
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_config = on_config
        self.on_skip = on_skip

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 30, 0, 40)
        layout.setSpacing(20)

        # 上方凸起卡片，说明文字
        self.tip_card = _NeuTipCard(
            "是否配置考试科目？\n"
            "用于成绩单科王、考试加分规则等\n"
            "（可在设置 - 科目里进行配置与更改）",
            font_size=14,
        )
        self.tip_card.setFixedSize(760, 200)

        layout.addStretch(1)
        layout.addWidget(self.tip_card, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)

        # 下方配置 / 稍后 两个同尺寸圆形按钮
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(60)

        self.config_btn = _make_round_neu_button("配置", 180, 28)
        self.config_btn.clicked.connect(self.on_config)
        btn_row.addWidget(self.config_btn)

        self.skip_btn = _make_round_neu_button("稍后", 180, 28)
        self.skip_btn.clicked.connect(self.on_skip)
        btn_row.addWidget(self.skip_btn)

        layout.addLayout(btn_row)

    def start(self):
        _animate_stage_enter(self.tip_card, [self.config_btn, self.skip_btn])
class _PasswordStage(QWidget):
    def __init__(self, on_yes, on_no):
        from ui.widgets.neu import _NeuTipCard
        super().__init__()
        self.setStyleSheet("background:transparent;")
        self.on_yes = on_yes
        self.on_no = on_no

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 40, 0, 40)
        layout.setSpacing(20)

        # 上方：凸起卡片
        self.tip_card = _NeuTipCard(
            "是否设置启动密码？\n（保护您的数据安全）",
            font_size=16,
        )
        self.tip_card.setFixedSize(660, 200)

        layout.addStretch(1)
        layout.addWidget(self.tip_card, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)

        # 下方：两个按钮
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(60)

        yes_btn = _make_round_neu_button("是", 180, 28)
        yes_btn.clicked.connect(self.on_yes)
        btn_row.addWidget(yes_btn)
        self.yes_btn = yes_btn

        no_btn = _make_round_neu_button("否", 180, 28)
        no_btn.clicked.connect(self.on_no)
        btn_row.addWidget(no_btn)
        self.no_btn = no_btn

        layout.addLayout(btn_row)

    def start(self):
        _animate_stage_enter(self.tip_card, [self.yes_btn, self.no_btn])
class OnboardingWindow(QWidget):
    """新手引导窗口"""

    def __init__(self, main_window, on_finish=None):
        super().__init__(None)
        self.main_window = main_window
        self._on_finish_callback = on_finish
        self._closing = False
        self._committed = False
        self._agreed = False
        self._active_anims = []
        self._current_index = -1

        self.setWindowTitle("欢迎使用 PickOS")
        self.setFixedSize(1280, 720)
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
        )
        self.setObjectName("onboardingWindow")
        self.setStyleSheet("#onboardingWindow{background-color:#e0e5ec;}")

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        self.container = QWidget(self)
        self.container.setGeometry(0, 0, 1280, 720)
        self.container.setStyleSheet("background-color:#e0e5ec;")

        self.hello_stage = _HelloStage(self._on_hello_next)
        self.agreement_stage = _AgreementStage(   
            self._on_agreement_agree, self._on_agreement_decline
        )
        self.shortcut_stage = _ShortcutStage(self._on_shortcut_yes, self._on_shortcut_no)
        self.class_stage = _ClassStage(self._on_class_pick, self._on_class_skip)
        self.subject_stage = _SubjectStage(self._on_subject_config, self._on_subject_skip)
        self.password_stage = _PasswordStage(self._on_password_yes, self._on_password_no)

        self.stages = [
            self.hello_stage,
            self.agreement_stage,                 
            self.shortcut_stage,
            self.class_stage,
            self.subject_stage,
            self.password_stage,
        ]

        for w in self.stages:
            w.setParent(self.container)
            w.setGeometry(0, 0, 1280, 720)
            w.setVisible(False)

        QTimer.singleShot(100, lambda: self._switch_to(0, animate=False))

    # 阶段切换
    def _switch_to(self, index, animate=True):
        if index == self._current_index:
            return

        old_index = self._current_index
        self._current_index = index
        new_widget = self.stages[index]

        if old_index >= 0 and animate:
            old_widget = self.stages[old_index]
            old_eff = QGraphicsOpacityEffect(old_widget)
            old_widget.setGraphicsEffect(old_eff)
            old_eff.setOpacity(1.0)
            out_anim = QPropertyAnimation(old_eff, b"opacity")
            out_anim.setStartValue(1.0)
            out_anim.setEndValue(0.0)
            out_anim.setDuration(450)
            out_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

            def _on_fade_out_done(w=old_widget):
                try:
                    w.setVisible(False)
                    w.setGraphicsEffect(None)
                except Exception:
                    pass
                self._fade_in_new(new_widget, index)

            out_anim.finished.connect(_on_fade_out_done)
            out_anim.start()
            self._active_anims.append(out_anim)
            return
            

        
        if old_index >= 0:
            old_widget = self.stages[old_index]
            old_widget.setVisible(False)
            old_widget.setGraphicsEffect(None)

        
        self._fade_in_new(new_widget, index, animate)

    def _fade_in_new(self, new_widget, index, animate=True):
        """新阶段入场"""
        
        new_widget.setGraphicsEffect(None)
        new_widget.setVisible(True)
        new_widget.raise_()
        self._start_stage(index)

    def _start_stage(self, index):
        stage = self.stages[index]
        if hasattr(stage, "start"):
            stage.start()

    # 各阶段回调
    def _on_hello_next(self):
        self._switch_to(1)

    def _on_agreement_agree(self):
        self._agreed = True
        self._switch_to(2)                         

    def _on_agreement_decline(self):
        ret = QMessageBox.question(
            self, "提示",
            "必须同意《用户协议》与《隐私政策》才能使用 PickOS。\n\n"
            "是否退出？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ret == QMessageBox.StandardButton.Yes:
            self.close()

    def _on_shortcut_yes(self):
        self._create_desktop_shortcut()
        self._switch_to(3)

    def _on_shortcut_no(self):
        self._switch_to(3)

    def _on_class_pick(self):
        """选择班级名单"""
        from app.constants import CLASS_LIST_FILE
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择班级名单 Excel 文件", "",
            "Excel 文件 (*.xlsx *.xls);;所有文件 (*)"
        )
        if not file_path:
            # 用户主动取消留在当前阶段
            return

        try:
            if not self.main_window._save_as_class_list(file_path):
             
                QMessageBox.warning(
                    self, "名单文件不符合要求",
                    "请确认 Excel 中包含「学号」和「姓名」两列。\n\n"
                    "请重新选择正确文件，或点击下方「稍后配置」跳过。"
                )
                return
            if not self.main_window.load_student_data(CLASS_LIST_FILE):
                QMessageBox.warning(
                    self, "名单加载失败",
                    "名单加载失败，请重新选择。\n\n"
                    "或点击下方「稍后配置」跳过。"
                )
                return
        except Exception as e:
            QMessageBox.warning(
                self, "处理名单失败",
                f"{e}\n\n请重新选择，或点击下方「稍后配置」跳过。"
            )
            return

       
        self._switch_to(4)

    def _on_class_skip(self):
        """用户点击稍后配置直接进入科目设置"""
        self._switch_to(4)

    def _on_subject_config(self):
        """打开科目管理弹窗，关闭后进入密码阶段"""
        from ui.dialogs.subjects import SubjectManagerDialog
        try:
            dlg = SubjectManagerDialog(self)
            dlg.exec()
        except Exception as e:
            QMessageBox.warning(self, "错误", f"打开科目设置失败：{e}")
        self._switch_to(5)

    def _on_subject_skip(self):
        """跳过后直接进入密码阶段"""
        self._switch_to(5)

    def _on_password_yes(self):
        self._open_password_settings()
        self._finish()

    def _on_password_no(self):
        self._finish()

    #密码设置
    def _open_password_settings(self):
        from app.config import load_config, save_config
        from ui.dialogs.security import _ChangePasswordDialog
        try:
            dlg = _ChangePasswordDialog(self)
            dlg.exec()
            cfg = load_config()
            if cfg.get("password_hash"):
                cfg["password_enabled"] = True
                save_config(cfg)
        except Exception as e:
            QMessageBox.warning(self, "错误", f"设置密码失败：{e}")

    # 桌面快捷方式
    def _create_desktop_shortcut(self):
        from ui.notifications import show_toast
        from app.constants import SYSTEM_NAME
        import sys
        import os
        import traceback

        if not sys.platform.startswith("win"):
            QMessageBox.information(self, "提示", "当前平台暂不支持自动创建桌面快捷方式，\n请手动创建。")
            return

        try:
            # 获取桌面路径
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            if not os.path.exists(desktop):
                desktop = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
            if not os.path.exists(desktop):
                QMessageBox.warning(self, "提示", "未找到桌面目录")
                return

            target_path = os.path.join(desktop, "PickOS.lnk")

            # 检查是否已经存在快捷方式
            if os.path.exists(target_path):
                show_toast(self, "桌面上已存在 PickOS 快捷方式，无需重复创建", "info")
                return  

            # 区分打包与源码环境
            if getattr(sys, "frozen", False):
                exe_path = sys.executable
                work_dir = os.path.dirname(exe_path)
                arguments = ""
            else:
                exe_path = sys.executable
                work_dir = os.path.dirname(os.path.abspath(__file__))
                script_path = os.path.abspath(__file__)
                arguments = f'"{script_path}"'

           
            try:
                import win32com.client
            except ImportError:
                QMessageBox.warning(self, "提示", "缺少依赖库 pywin32，请先执行 pip install pywin32\n或手动创建快捷方式。")
                return

            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortCut(target_path)
            shortcut.TargetPath = exe_path
            shortcut.Arguments = arguments
            shortcut.WorkingDirectory = work_dir
            shortcut.IconLocation = f"{exe_path},0"
            shortcut.Description = SYSTEM_NAME
            shortcut.Save()

            self._show_shortcut_success_tip()

        except Exception as e:
            traceback.print_exc()
            QMessageBox.warning(
                self,
                "提示",
                f"创建快捷方式失败：{e}\n请手动创建。"
            )

    def _show_shortcut_success_tip(self):
        """创建快捷方式成功后的新拟物风格提示框"""
        from ui.widgets.neu import _NeuButton
        dlg = QDialog(self)
        dlg.setWindowTitle("创建成功")
        dlg.setFixedSize(460, 260)
        dlg.setObjectName("shortcutSuccDlg")
        dlg.setStyleSheet("#shortcutSuccDlg{background-color:#e0e5ec;}")

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(30, 30, 30, 25)
        lay.setSpacing(20)

        lbl = QLabel("✅ 桌面快捷方式已创建")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            "color:#4CAF50;font-size:20pt;font-weight:700;background:transparent;"
        )
        lay.addWidget(lbl)

        lay.addStretch()
      
        ok_btn = _NeuButton("确定")
        ok_btn.setFixedSize(220, 100)
        ok_btn._radius = 24.0
        ok_btn._blur = 10
        ok_btn._distance = 4
        ok_btn._cache = None
        ok_btn._font.setPointSize(18)
        ok_btn.clicked.connect(dlg.accept)
        lay.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        dlg.exec()


    # 结束引导
    def _finish(self):
        if self._closing:
            return
        self._closing = True

        eff = QGraphicsOpacityEffect(self.container)
        self.container.setGraphicsEffect(eff)
        eff.setOpacity(1.0)
        anim = QPropertyAnimation(eff, b"opacity")
        anim.setStartValue(1.0)
        anim.setEndValue(0.0)
        anim.setDuration(800)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(self._do_close)
        anim.start()
        self._close_anim = anim

    def _do_close(self):
        
        self.close()

    def _commit_finish(self):
        """窗口完全关闭后才写配置"""
        from app.config import load_config, save_config
        if self._committed:
            return
        self._committed = True

        if not self._agreed:
            QApplication.quit()
            return

        cfg = load_config()
        cfg["onboarding_completed"] = True
        save_config(cfg)

        if self._on_finish_callback:
            self._on_finish_callback()

    def closeEvent(self, event):
        super().closeEvent(event)
        QTimer.singleShot(0, self._commit_finish)
