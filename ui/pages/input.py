# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""积分录入页 v6.6 卡片版"""
from qfluentwidgets import (
    TitleLabel, ComboBox
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QComboBox, QPushButton, QCheckBox, QRadioButton,
    QButtonGroup, QMessageBox, QFrame, QGridLayout,
    QSizePolicy,
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import (Qt, QTimer)
from datetime import datetime

from app.theme import get_theme_colors

ACCENT = '#3B82F6'
ACCENT_HOVER = '#2F6FE0'
DANGER = '#E5534B'


def _mix(c1, c2, ratio):
    a, b = QColor(c1), QColor(c2)
    r = int(a.red() + (b.red() - a.red()) * ratio)
    g = int(a.green() + (b.green() - a.green()) * ratio)
    bl = int(a.blue() + (b.blue() - a.blue()) * ratio)
    return QColor(r, g, bl).name()


def _palette():
    c = get_theme_colors()
    bg = c.get('bg') or '#202124'
    fg = c.get('fg') or '#F2F3F5'
    return {
        'page':   _mix(bg, fg, 0.02),
        'card':   _mix(bg, fg, 0.00),
        'fill':   _mix(bg, fg, 0.07),
        'hover':  _mix(bg, fg, 0.11),
        'border': _mix(bg, fg, 0.16),
        'fg':     _mix(fg, bg, 0.04),
        'sub':    _mix(fg, bg, 0.42),
    }


def input_qss(p):
    return f'''
#inputInterface {{ background: {p['page']}; font-size: 14px; }}
#inputInterface QLabel {{ color: {p['fg']}; font-size: 14px; }}
#inputInterface QCheckBox, #inputInterface QRadioButton {{
    color: {p['fg']}; font-size: 14px; spacing: 8px;
}}

QLabel#InputTitle {{ font-size: 24px; font-weight: 600; color: {p['fg']}; }}
QLabel#InputSub   {{ font-size: 14px; color: {p['sub']}; }}

QFrame#PickCard {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 14px; }}
QLabel#PickCardTitle {{ font-size: 16px; font-weight: 600; color: {p['fg']}; }}
QLabel#PickCardDesc  {{ font-size: 13px; color: {p['sub']}; }}
QLabel#FieldLabel    {{ font-size: 14px; color: {p['fg']}; }}
QLabel#FieldHint     {{ font-size: 13px; color: {p['sub']}; }}
QLabel#PickUnit      {{ font-size: 14px; color: {p['sub']}; background: transparent; border: none; }}

QFrame#SegmentedBox {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
}}
QRadioButton {{ font-size: 14px; color: {p['fg']}; spacing: 6px; }}

/* 所有单行输入框、下拉框、内嵌单位外框统一：高 36、圆角 8、同底色同边框 */
QLineEdit#PickField, QComboBox#PickCombo, QFrame#PickFieldWrap {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 0px 10px; font-size: 14px; color: {p['fg']};
    selection-background-color: {ACCENT};
    min-height: 34px; max-height: 34px;
}}
QLineEdit#PickField:hover, QComboBox#PickCombo:hover, QFrame#PickFieldWrap:hover {{
    border-color: {p['hover']};
}}
QLineEdit#PickField:focus, QComboBox#PickCombo:focus {{
    border-color: {ACCENT}; background: {p['card']};
}}

/* 折扣框内部真正的输入条：去掉自身边框和背景 */
QLineEdit#PickFieldInner {{
    background: transparent; border: none; padding: 0px;
    font-size: 14px; color: {p['fg']};
    selection-background-color: {ACCENT};
}}

/* 组合框内部编辑区 */
QComboBox#PickCombo QLineEdit {{
    background: transparent; border: none; color: {p['fg']};
    font-size: 14px; padding: 0px;
}}
QComboBox#PickCombo::drop-down {{
    border: none; width: 26px;
    subcontrol-origin: padding; subcontrol-position: center right;
}}
QComboBox#PickCombo::down-arrow {{
    image: none; width: 0px; height: 0px;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {p['sub']};
    border-bottom: 0px solid transparent;
    background: transparent; margin-right: 2px;
}}
QComboBox#PickCombo QAbstractItemView {{
    background: {p['card']}; border: 1px solid {p['border']}; border-radius: 8px;
    selection-background-color: {ACCENT}; selection-color: #FFFFFF;
    color: {p['fg']}; outline: none; padding: 4px; font-size: 14px;
}}

/* 姓名徽章：和学号框完全同高、同圆角、同底色边框 */
QLabel#NameBadge {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 0px 12px; font-size: 14px; color: {p['fg']};
    min-height: 34px; max-height: 34px;
}}

QLabel#SerialStatus {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 4px 10px; font-size: 13px; font-weight: 600; color: {ACCENT};
}}

QPushButton#PickPrimary {{
    background: {ACCENT}; border: none; border-radius: 8px;
    padding: 8px 18px; font-size: 14px; font-weight: 600; color: #FFFFFF;
}}
QPushButton#PickPrimary:hover {{ background: {ACCENT_HOVER}; }}
QPushButton#PickGhost {{
    background: transparent; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 7px 14px; font-size: 14px; color: {p['sub']};
}}
QPushButton#PickGhost:hover {{ background: {p['hover']}; color: {p['fg']}; border-color: {p['hover']}; }}
QPushButton#PickDanger {{
    background: transparent; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 7px 14px; font-size: 14px; color: {DANGER};
}}
QPushButton#PickDanger:hover {{ background: rgba(229, 83, 75, 0.12); border-color: {DANGER}; }}

QCheckBox {{ font-size: 14px; color: {p['fg']}; spacing: 8px; }}
'''


class Card(QFrame):
    """统一卡片：标题 + 描述 + 内容区"""

    def __init__(self, title, desc='', parent=None):
        super().__init__(parent)
        self.setObjectName('PickCard')
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 16)
        outer.setSpacing(10)

        head = QVBoxLayout()
        head.setSpacing(4)
        t = QLabel(title)
        t.setObjectName('PickCardTitle')
        head.addWidget(t)
        if desc:
            d = QLabel(desc)
            d.setObjectName('PickCardDesc')
            d.setWordWrap(True)
            head.addWidget(d)
        outer.addLayout(head)

        self.body = QVBoxLayout()
        self.body.setSpacing(10)
        outer.addLayout(self.body)

    def add_row(self, widget):
        self.body.addWidget(widget)
        return widget

    def add_layout(self, layout):
        self.body.addLayout(layout)
        return layout


# 录入页面
class InputInterface(QWidget):
    def __init__(self, parent):
        from app.config import load_config
        super().__init__(parent)
        self.app = parent
        self.setObjectName("inputInterface")
        self.app.set_input_frame(self)

        self.reasons_data = load_config().get("custom_reasons", [])
        self.last_category = load_config().get("last_input_category", "日常")
        self.last_reason = load_config().get("last_input_reason", "")
        self.last_discount = load_config().get("last_input_discount", "100")
        self.fix_params = load_config().get("fix_params_serial", False)

        # 读取快捷开关配置
        self.enable_shortcut = load_config().get("enable_reason_number_shortcut", True)

        self.serial_mode = False
        self.serial_start = None
        self.serial_end = None
        self.current_serial = None
        self.serial_paused = False
        self.skipped_ids = []
        self.serial_timer = None

        self.build_ui()

    def build_ui(self):
        p = _palette()
        self._pal = p
        self.setStyleSheet(input_qss(p))

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 26, 32, 20)
        main_layout.setSpacing(18)

        # 顶部标题区
        title_row = QHBoxLayout()
        title_row.setSpacing(12)

        header_left = QVBoxLayout()
        header_left.setSpacing(5)
        title = TitleLabel("录入积分", self)
        title.setObjectName("InputTitle")
        header_left.addWidget(title)
        sub = QLabel("支持单条快速录入与连续批量模式，事由可按数字键 1-9 快捷选择")
        sub.setObjectName("InputSub")
        header_left.addWidget(sub)
        title_row.addLayout(header_left)
        title_row.addStretch(1)

        self.records_btn = QPushButton("📋 录入记录")
        self.records_btn.setObjectName("PickGhost")
        self.records_btn.setMinimumWidth(130)
        self.records_btn.setFixedHeight(36)
        self.records_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.records_btn.clicked.connect(self.open_recent_records)
        title_row.addWidget(self.records_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        main_layout.addLayout(title_row)

        # 主网格：左「学生与模式」 右「积分内容」
        main_grid = QGridLayout()
        main_grid.setContentsMargins(0, 0, 0, 0)
        main_grid.setHorizontalSpacing(16)
        main_grid.setVerticalSpacing(16)

        #卡片一：学生与录入模式
        c_student = Card("学生与录入模式", "选择单条录入，或开启连续模式按学号区间批量录入")

        self.serial_check = QCheckBox("连续模式（自动跳到下一个学号）")
        self.serial_check.toggled.connect(self.toggle_serial_mode)
        c_student.add_row(self.serial_check)

        # 单条模式：学号 + 姓名徽章
        self.stu_id_combo = QComboBox()
        self.stu_id_combo.setObjectName("PickCombo")
        self.stu_id_combo.setEditable(True)
        self.stu_id_combo.lineEdit().setPlaceholderText("输入学号或姓名")
        self.stu_id_combo.currentTextChanged.connect(self.on_id_changed)
        self.stu_id_combo.setMinimumWidth(220)
        self.stu_id_combo.setFixedHeight(36)
        self.update_student_list()

        self.name_label = QLabel("")
        self.name_label.setObjectName("NameBadge")
        self.name_label.setFixedHeight(36)
        self.name_label.setMinimumWidth(120)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        self.single_widget = QWidget()
        single_layout = QVBoxLayout(self.single_widget)
        single_layout.setContentsMargins(0, 4, 0, 0)
        single_layout.setSpacing(6)

        lbl_id = QLabel("学号 / 姓名")
        lbl_id.setObjectName("FieldLabel")
        single_layout.addWidget(lbl_id)

        id_layout = QHBoxLayout()
        id_layout.setContentsMargins(0, 0, 0, 0)
        id_layout.setSpacing(10)
        id_layout.addWidget(self.stu_id_combo, 1, Qt.AlignmentFlag.AlignVCenter)
        id_layout.addWidget(self.name_label, 0, Qt.AlignmentFlag.AlignVCenter)
        single_layout.addLayout(id_layout)
        c_student.add_row(self.single_widget)

        # 连续模式区域
        self.serial_widget = QWidget()
        serial_layout = QVBoxLayout(self.serial_widget)
        serial_layout.setContentsMargins(0, 4, 0, 0)
        serial_layout.setSpacing(10)

        # 第一行：起始 / 结束
        range_row = QHBoxLayout()
        range_row.setSpacing(8)
        self.start_serial = QLineEdit()
        self.start_serial.setObjectName("PickField")
        self.start_serial.setPlaceholderText("起始学号")
        self.end_serial = QLineEdit()
        self.end_serial.setObjectName("PickField")
        self.end_serial.setPlaceholderText("结束学号")
        range_row.addWidget(QLabel("起始："))
        range_row.addWidget(self.start_serial, 1)
        range_row.addWidget(QLabel("结束："))
        range_row.addWidget(self.end_serial, 1)
        serial_layout.addLayout(range_row)

        # 第二行：状态 + 固定参数
        status_row = QHBoxLayout()
        status_row.setSpacing(10)
        self.serial_status = QLabel("未开始")
        self.serial_status.setObjectName("SerialStatus")
        self.fix_check = QCheckBox("固定参数")
        self.fix_check.setChecked(self.fix_params)
        self.fix_check.toggled.connect(self.on_fix_toggled)
        status_row.addWidget(self.serial_status)
        status_row.addStretch(1)
        status_row.addWidget(self.fix_check)
        serial_layout.addLayout(status_row)

        # 第三行：暂停 / 跳过 / 停止
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(8)
        self.pause_btn = QPushButton("暂停")
        self.pause_btn.setObjectName("PickGhost")
        self.pause_btn.clicked.connect(self.toggle_pause)
        self.skip_btn = QPushButton("跳过")
        self.skip_btn.setObjectName("PickGhost")
        self.skip_btn.clicked.connect(self.skip_serial)
        self.stop_btn = QPushButton("停止")
        self.stop_btn.setObjectName("PickDanger")
        self.stop_btn.clicked.connect(self.stop_serial)
        for b in (self.pause_btn, self.skip_btn, self.stop_btn):
            b.setFixedHeight(36)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
        ctrl_row.addWidget(self.pause_btn, 1)
        ctrl_row.addWidget(self.skip_btn, 1)
        ctrl_row.addWidget(self.stop_btn, 1)
        serial_layout.addLayout(ctrl_row)

        self.serial_widget.setVisible(False)
        c_student.add_row(self.serial_widget)

        #卡片二：积分内容
        c_content = Card("积分内容", "填写日期、加减类型、分数、赋分总分与折扣比例")

        # 日期 + 类型
        dt_row = QHBoxLayout()
        dt_row.setSpacing(12)

        date_box = QVBoxLayout()
        date_box.setSpacing(6)
        lbl_date = QLabel("日期")
        lbl_date.setObjectName("FieldLabel")
        self.date_edit = QLineEdit()
        self.date_edit.setObjectName("PickField")
        self.date_edit.setText(datetime.now().strftime("%Y-%m-%d"))
        date_box.addWidget(lbl_date)
        date_box.addWidget(self.date_edit)
        dt_row.addLayout(date_box, 1)

        type_box = QVBoxLayout()
        type_box.setSpacing(6)
        lbl_type = QLabel("类型")
        lbl_type.setObjectName("FieldLabel")
        self.op_group = QButtonGroup(self)
        self.op_plus = QRadioButton("加分")
        self.op_minus = QRadioButton("扣分")
        self.op_plus.setChecked(True)
        self.op_group.addButton(self.op_plus, 1)
        self.op_group.addButton(self.op_minus, 2)
        op_widget = QFrame()
        op_widget.setObjectName("SegmentedBox")
        op_layout = QHBoxLayout(op_widget)
        op_layout.setContentsMargins(10, 4, 10, 4)
        op_layout.setSpacing(16)
        op_layout.addWidget(self.op_plus)
        op_layout.addWidget(self.op_minus)
        type_box.addWidget(lbl_type)
        type_box.addWidget(op_widget)
        dt_row.addLayout(type_box, 1)
        c_content.add_layout(dt_row)

        # 类别 + 折扣比例
        cat_disc_row = QHBoxLayout()
        cat_disc_row.setSpacing(12)

        cat_box = QVBoxLayout()
        cat_box.setSpacing(6)
        lbl_cat = QLabel("类别")
        lbl_cat.setObjectName("FieldLabel")
        self.category_combo = ComboBox()
        self.category_combo.addItems(["日常", "听写", "背诵", "班干加分", "考试加分"])
        self.category_combo.setCurrentText(self.last_category)
        self.category_combo.setMinimumWidth(150)
        cat_box.addWidget(lbl_cat)
        cat_box.addWidget(self.category_combo)
        cat_disc_row.addLayout(cat_box, 1)

        disc_box = QVBoxLayout()
        disc_box.setSpacing(6)
        lbl_disc = QLabel("折扣比例（%）")
        lbl_disc.setObjectName("FieldLabel")

        self.discount_wrap = QFrame()
        self.discount_wrap.setObjectName("PickFieldWrap")
        self.discount_wrap.setFixedHeight(36)
        wrap_layout = QHBoxLayout(self.discount_wrap)
        wrap_layout.setContentsMargins(10, 0, 10, 0)
        wrap_layout.setSpacing(4)

        self.discount_edit = QLineEdit()
        self.discount_edit.setObjectName("PickFieldInner")
        self.discount_edit.setText(self.last_discount)

        pct = QLabel("%")
        pct.setObjectName("PickUnit")

        wrap_layout.addWidget(self.discount_edit, 1)
        wrap_layout.addWidget(pct, 0)

        disc_box.addWidget(lbl_disc)
        disc_box.addWidget(self.discount_wrap)
        cat_disc_row.addLayout(disc_box, 1)
        c_content.add_layout(cat_disc_row)

        # 分数 + 赋分总分
        score_row = QHBoxLayout()
        score_row.setSpacing(12)

        score_box = QVBoxLayout()
        score_box.setSpacing(6)
        lbl_score = QLabel("分数")
        lbl_score.setObjectName("FieldLabel")
        self.score_edit = QLineEdit()
        self.score_edit.setObjectName("PickField")
        self.score_edit.setPlaceholderText("输入分数")
        score_box.addWidget(lbl_score)
        score_box.addWidget(self.score_edit)
        score_row.addLayout(score_box, 1)

        assign_box = QVBoxLayout()
        assign_box.setSpacing(6)
        lbl_assign = QLabel("赋分总分")
        lbl_assign.setObjectName("FieldLabel")
        self.assign_edit = QLineEdit()
        self.assign_edit.setObjectName("PickField")
        self.assign_edit.setPlaceholderText("可选")
        assign_box.addWidget(lbl_assign)
        assign_box.addWidget(self.assign_edit)
        score_row.addLayout(assign_box, 1)
        c_content.add_layout(score_row)

        # 事由
        reason_box = QVBoxLayout()
        reason_box.setSpacing(6)
        reason_header = QHBoxLayout()
        lbl_reason = QLabel("事由")
        lbl_reason.setObjectName("FieldLabel")
        hint_reason = QLabel("支持数字键 1-9 快捷选择" if self.enable_shortcut else "输入或选择事由")
        hint_reason.setObjectName("FieldHint")
        reason_header.addWidget(lbl_reason)
        reason_header.addStretch(1)
        reason_header.addWidget(hint_reason)
        reason_box.addLayout(reason_header)

        self.reason_combo = QComboBox()
        self.reason_combo.setObjectName("PickCombo")
        self.reason_combo.setEditable(True)
        self.reason_combo.lineEdit().setPlaceholderText("输入或选择事由")
        self.reason_combo.currentTextChanged.connect(self.on_reason_changed)
        self.refresh_reasons()
        reason_box.addWidget(self.reason_combo)
        c_content.add_layout(reason_box)

        #底部通栏：保留选项 + 操作
        c_action = QFrame()
        c_action.setObjectName("PickCard")
        act_layout = QHBoxLayout(c_action)
        act_layout.setContentsMargins(20, 14, 20, 14)
        act_layout.setSpacing(12)

        self.keep_student = QCheckBox("保留学号")
        self.keep_reason = QCheckBox("保留事由")
        act_layout.addWidget(self.keep_student)
        act_layout.addWidget(self.keep_reason)
        act_layout.addStretch(1)

        self.clear_btn = QPushButton("清空表单")
        self.clear_btn.setObjectName("PickGhost")
        self.clear_btn.setFixedHeight(36)
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_form)

        self.submit_btn = QPushButton("确认提交 (Ctrl+Enter)")
        self.submit_btn.setObjectName("PickPrimary")
        self.submit_btn.setFixedHeight(36)
        self.submit_btn.setMinimumWidth(160)
        self.submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.submit_btn.clicked.connect(self.submit)

        act_layout.addWidget(self.clear_btn)
        act_layout.addWidget(self.submit_btn)

        main_grid.addWidget(c_student, 0, 0)
        main_grid.addWidget(c_content, 0, 1)
        main_grid.addWidget(c_action, 1, 0, 1, 2)
        main_grid.setColumnStretch(0, 1)
        main_grid.setColumnStretch(1, 1)
        main_layout.addLayout(main_grid, 0)
        main_layout.addStretch(1)

        # 底部返回
        foot = QHBoxLayout()
        foot.setContentsMargins(0, 0, 0, 0)
        self.back_btn = QPushButton("返回主菜单")
        self.back_btn.setObjectName("PickGhost")
        self.back_btn.setFixedHeight(36)
        self.back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        foot.addWidget(self.back_btn)
        foot.addStretch(1)
        main_layout.addLayout(foot)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # 初始化 Enter 键绑定
        self._setup_enter_bindings()
        self._setup_tab_order()

        self.reason_combo.installEventFilter(self)
        # 保证进入时表单为默认状态
        self.reset_form()

    # 重置表单
    def reset_form(self):
        """重置录入表单到默认状态（类别=日常，事由=无，清空学号/姓名/分数/赋分，关闭复选框）"""
        self.category_combo.setCurrentText("日常")
        self.reason_combo.setCurrentText("无")
        self.stu_id_combo.setCurrentText("")
        self.name_label.setText("")
        self.score_edit.clear()
        self.assign_edit.clear()

        # 关闭保留选项和固定参数
        self.keep_student.setChecked(False)
        self.keep_reason.setChecked(False)
        self.fix_check.setChecked(False)

        # 如果处于连续模式，同时复位连续状态
        if self.serial_mode:
            self.start_serial.clear()
            self.end_serial.clear()
            self.current_serial = None
            self.serial_status.setText("未开始")
            self.skipped_ids = []
            self.serial_paused = False
            self.pause_btn.setText("暂停")
            if self.serial_timer:
                self.serial_timer.stop()
                self.serial_timer = None

    # 界面显示事件
    def showEvent(self, event):
        super().showEvent(event)
        self.reset_form()
        # 确保过滤器安装到组合框本身
        self.reason_combo.installEventFilter(self)
        if self.serial_mode:
            QTimer.singleShot(50, self.start_serial.setFocus)
        else:
            QTimer.singleShot(50, lambda: self.stu_id_combo.lineEdit().setFocus())

    def open_recent_records(self):
        """打开最近录入记录窗口（条数从配置读取）"""
        from ui.dialogs.recent_records import RecentRecordsDialog
        dialog = RecentRecordsDialog(self, self.app)
        dialog.exec()
        self.app.refresh_ranking()

    # 键盘事件
    def keyPressEvent(self, event):
        # Ctrl+Enter 提交
        if event.key() == Qt.Key.Key_Return and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.submit()
            return
        # Esc 返回首页
        if event.key() == Qt.Key.Key_Escape:
            self.app.switchTo(self.app.homeInterface)
            return
        # 其他按键交给父类处理
        super().keyPressEvent(event)

    # 学号列表更新
    def update_student_list(self):
        from app.theme import get_theme_colors
        ids = list(self.app.id_to_name.keys()) if self.app.id_to_name else []
        # 按学号数字大小排序
        try:
            ids.sort(key=lambda x: int(x))
        except (ValueError, TypeError):
            ids.sort()
        self.stu_id_combo.clear()
        # 构建
        self.name_to_ids = {}
        for sid in ids:
            name = self.app.id_to_name.get(sid, "")
            self.stu_id_combo.addItem(f"{sid}  {name}")
            self.name_to_ids.setdefault(name, []).append(sid)
        # 配置补全器开启包含匹配，输入姓名/学号片段均可弹出候选
        try:
            from PyQt6.QtWidgets import QCompleter
            completer = self.stu_id_combo.completer()
            if completer is not None:
                completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
                completer.setFilterMode(Qt.MatchFlag.MatchContains)
                completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)

                popup = completer.popup()
                if popup is not None:
                    _c = get_theme_colors()
                    popup.setStyleSheet(f"""
                        QListView {{
                            background: {_c['bg_alt']};
                            border: 1px solid {_c['border_light']};
                            border-radius: 10px;
                            padding: 4px;
                            outline: none;
                            color: {_c['fg']};
                            font-size: 16px;
                        }}
                        QListView::item {{
                            padding: 8px 12px;
                            border-radius: 6px;
                            color: {_c['fg']};
                        }}
                        QListView::item:selected {{
                            background: #64B5F6;
                            color: white;
                        }}
                        QListView::item:hover {{
                            background: {_c['bg_card']};
                        }}
                    """)

                # 从补全列表选中后规范化并切换焦点
                try:
                    completer.activated.disconnect()
                except TypeError:
                    pass
                completer.activated.connect(
                    lambda _text: self._on_stu_id_enter()
                )
        except Exception:
            pass

    def _resolve_student_id(self, text):
        """从任意输入文本解析学号，支持：
           1) 纯学号
           2) '学号  姓名'（下拉项格式）
           3) 纯姓名（完整）
           4) '姓名 学号'
           5) 姓名部分匹配（前缀优先，其次子串）
        """
        if not text:
            return ""
        text = text.strip()
        # 整体就是学号
        if text in self.app.id_to_name:
            return text
        parts = text.split()
        # 下拉项格式 '学号  姓名'，取第一段
        if parts and parts[0] in self.app.id_to_name:
            return parts[0]
        # 输入的是完整姓名（含重名取第一个）
        if hasattr(self, 'name_to_ids') and text in self.name_to_ids:
            ids = self.name_to_ids[text]
            if ids:
                return ids[0]
        # '姓名 学号' 形式，最后一段为学号
        if len(parts) >= 2 and parts[-1] in self.app.id_to_name:
            return parts[-1]
        # 部分姓名匹配优先前缀匹配，其次子串匹配
        if hasattr(self, 'name_to_ids'):
            for name, ids in self.name_to_ids.items():
                if name.startswith(text) and ids:
                    return ids[0]
            for name, ids in self.name_to_ids.items():
                if text in name and ids:
                    return ids[0]
        return ""

    def get_current_student_id(self):
        """从学号组合框获取当前学号（支持学号/姓名/混合输入）"""
        return self._resolve_student_id(self.stu_id_combo.currentText())

    def on_id_changed(self, text):
        if hasattr(self, 'name_label') and self.name_label is not None:
            stu_id = self._resolve_student_id(text)
            if stu_id and stu_id in self.app.id_to_name:
                name = self.app.id_to_name[stu_id]
                # 重名提示
                if hasattr(self, 'name_to_ids') and len(self.name_to_ids.get(name, [])) > 1:
                    self.name_label.setText(f"👤{stu_id} {name}（重名）")
                else:
                    self.name_label.setText(f"👤{stu_id} {name}")
            else:
                self.name_label.setText("")

    # 模式切换
    def toggle_serial_mode(self, checked):
        self.serial_mode = checked
        self.single_widget.setVisible(not checked)
        self.serial_widget.setVisible(checked)
        # 切换时重置表单
        self.reset_form()
        if checked:
            QTimer.singleShot(50, self.start_serial.setFocus)
        else:
            QTimer.singleShot(50, lambda: self.stu_id_combo.lineEdit().setFocus())
        # 重新绑定 Enter 键
        self._setup_enter_bindings()
        self._setup_tab_order()

    # 连续模式控制
    def toggle_pause(self):
        if not self.serial_mode or self.current_serial is None:
            return
        self.serial_paused = not self.serial_paused
        self.pause_btn.setText("继续" if self.serial_paused else "暂停")
        if not self.serial_paused:
            self.do_serial_submit()

    def stop_serial(self):
        from ui.notifications import show_toast
        if not self.serial_mode or self.current_serial is None:
            return
        if QMessageBox.question(self, "停止连续录入", "确定要停止连续录入吗？已录入的将保存。",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            if self.serial_timer:
                self.serial_timer.stop()
                self.serial_timer = None
            self.current_serial = None
            self.serial_status.setText("已停止")
            self.pause_btn.setText("暂停")
            self.serial_paused = False
            self.skipped_ids = []
            # 清空起始和结束学号
            self.start_serial.clear()
            self.end_serial.clear()
            show_toast(self, "⏹ 连续录入已停止", "info")

    def _finish_serial(self):
        """连续录入全部完成：弹通知、清空表单与起止学号、复位状态"""
        from ui.notifications import show_toast
        msg = "✅ 连续录入完成"
        if self.skipped_ids:
            msg += f"，跳过学号：{', '.join(self.skipped_ids)}"
        show_toast(self, msg, "success")

        # 清空起始和结束学号
        self.start_serial.clear()
        self.end_serial.clear()

        # 复位内部状态
        self.current_serial = None
        self.serial_status.setText("已完成")
        self.pause_btn.setText("暂停")
        self.serial_paused = False
        self.skipped_ids = []

        # 清空录入内容
        self.score_edit.clear()
        self.assign_edit.clear()
        self.reason_combo.setCurrentText("无")
        self.date_edit.setText(datetime.now().strftime("%Y-%m-%d"))

    def skip_serial(self):
        """这个学号跳过不记账，直接下一个，缺勤的同学没准正在家嗨皮"""
        from ui.notifications import show_toast
        # 未进入连续模式或尚未开始时提示
        if not self.serial_mode or self.current_serial is None:
            show_toast(self, "连续模式未开始，请先输入起止学号并提交", "info")
            return

        # 已完成所有学号
        if self.current_serial > self.serial_end:
            show_toast(self, "已完成所有学号，无需跳过", "info")
            return

        # 记录被跳过的学号
        stu_id = str(self.current_serial)
        self.skipped_ids.append(stu_id)
        show_toast(self, f"⏭ 已跳过学号 {stu_id}", "info")

        # 学号 +1，刷新状态显示
        self.current_serial += 1
        if self.current_serial > self.serial_end:
            # 跳过后已全部完成立即自动结束
            self._finish_serial()
            return

        self.serial_status.setText(f"当前：{self.current_serial}")

        if not self.fix_params:
            if not self.keep_reason.isChecked():
                self.score_edit.clear()
                self.assign_edit.clear()
                self.reason_combo.setCurrentText("无")

        # 处理后续流程
        self._after_submit_serial()

    def on_fix_toggled(self, checked):
        from app.config import load_config, save_config
        self.fix_params = checked
        cfg = load_config()
        cfg["fix_params_serial"] = checked
        save_config(cfg)

    # 事由管理
    def refresh_reasons(self):
        from app.config import load_config
        cfg = load_config()
        self.reasons_data = cfg.get("custom_reasons", [])
        names = [r["name"] for r in self.reasons_data]
        names.insert(0, "无")
        self.reason_combo.clear()
        self.reason_combo.addItems(names)
        self.reason_combo.setCurrentText("无")

        # 安装过滤器到组合框
        self.reason_combo.installEventFilter(self)
        self.enable_shortcut = cfg.get("enable_reason_number_shortcut", True)

    def on_reason_changed(self, text):
        if text == "无" or not text:
            return
        for r in self.reasons_data:
            if r["name"] == text:
                # 设置类型
                if r["type"] == "+":
                    self.op_plus.setChecked(True)
                else:
                    self.op_minus.setChecked(True)
                # 设置分数
                self.score_edit.setText(str(r["score"]))
                # 设置类别
                category = r.get("category", "")
                if category:
                    self.category_combo.setCurrentText(category)
                break

    # 清空表单
    def clear_form(self):
        if not self.serial_mode:
            if not self.keep_student.isChecked():
                self.stu_id_combo.setCurrentText("")
                self.name_label.setText("")
            self.score_edit.clear()
            self.assign_edit.clear()
            if not self.keep_reason.isChecked():
                self.reason_combo.setCurrentText("无")
        else:
            self.score_edit.clear()
            self.assign_edit.clear()
            if not self.keep_reason.isChecked():
                self.reason_combo.setCurrentText("无")

    def submit(self):
        if self.serial_mode:
            self.do_serial_submit()
        else:
            self.do_single_submit()

    def do_single_submit(self):
        from ui.notifications import show_toast
        from core.scores import save_score_record
        from app.config import load_config, save_config
        date_str = self.date_edit.text().strip()
        if not date_str:
            show_toast(self, " 日期不能为空", "error")
            return
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except:
            show_toast(self, " 日期格式应为 YYYY-MM-DD", "error")
            return

        stu_id = self.get_current_student_id()
        if stu_id not in self.app.id_to_name:
            show_toast(self, " 学号不存在", "error")
            return
        name = self.app.id_to_name[stu_id]

        op = "+" if self.op_plus.isChecked() else "-"
        category = self.category_combo.currentText()
        try:
            score_val = float(self.score_edit.text().strip())
        except:
            show_toast(self, " 请输入有效分数", "error")
            return
        score = score_val if op == "+" else -score_val

        try:
            discount = float(self.discount_edit.text().strip())
        except:
            show_toast(self, " 折扣比例必须为数字", "error")
            return
        if discount < 0:
            show_toast(self, " 折扣不能为负数", "error")
            return
        actual_score = round(score * (discount / 100.0), 2)

        assign_str = self.assign_edit.text().strip()
        assign_score = None
        if assign_str:
            try:
                assign_score = float(assign_str)
                assign_score = round(assign_score * (discount / 100.0), 2)
            except:
                show_toast(self, " 赋分总分必须为数字", "error")
                return

        note = self.reason_combo.currentText().strip()
        if note == "无":
            note = ""
        if discount != 100:
            note = f"{note} (折扣{discount}%)" if note else f"折扣{discount}%"

        ok, msg = save_score_record(stu_id, name, date_str, op, category, actual_score, note, assign_score)
        if ok:
            show_toast(self, msg, "success")
            self.app.refresh_ranking()
            cfg = load_config()
            cfg["last_input_category"] = category
            cfg["last_input_reason"] = note
            cfg["last_input_discount"] = str(discount)
            save_config(cfg)

            if not self.keep_student.isChecked():
                self.stu_id_combo.setCurrentText("")
                self.name_label.setText("")
            if not self.keep_reason.isChecked():
                self.score_edit.clear()
                self.assign_edit.clear()
                self.reason_combo.setCurrentText("无")
            self.date_edit.setText(datetime.now().strftime("%Y-%m-%d"))
            # 提交后聚焦学号框（普通模式）
            if self.keep_student.isChecked() and self.reason_combo.currentText() != "无":
                self.score_edit.setFocus()
                self.score_edit.selectAll()
            else:
                self.stu_id_combo.setFocus()
        else:
            show_toast(self, msg, "error")

    def do_serial_submit(self):
        from ui.notifications import show_toast
        from core.scores import save_score_record
        if self.serial_paused:
            show_toast(self, "⏸ 已暂停，请点击「继续」", "info")
            return

        # 初始化连续模式
        if self.current_serial is None:
            start_str = self.start_serial.text().strip()
            end_str = self.end_serial.text().strip()
            if not start_str or not end_str:
                show_toast(self, " 请输入起始和结束学号", "error")
                return
            try:
                self.serial_start = int(start_str)
                self.serial_end = int(end_str)
            except:
                show_toast(self, " 学号必须为整数", "error")
                return
            if self.serial_start > self.serial_end:
                show_toast(self, " 起始学号不能大于结束学号", "error")
                return
            self.current_serial = self.serial_start
            self.skipped_ids = []
            # 直接显示第一个待录学号
            self.serial_status.setText(f"当前：{self.current_serial}")
            self.pause_btn.setText("暂停")

        # 检查是否完成
        if self.current_serial > self.serial_end:
            self._finish_serial()
            return

        stu_id = str(self.current_serial)
        # 学号不在名单中跳过
        if stu_id not in self.app.id_to_name:
            self.skipped_ids.append(stu_id)
            show_toast(self, f"⚠️ 学号 {stu_id} 不在名单中，已跳过", "warning")
            self.current_serial += 1
            if self.current_serial > self.serial_end:
                # 跳过之后已全部完成立即自动结束
                self._finish_serial()
                return
            self.serial_status.setText(f"当前：{self.current_serial}")
            if not self.fix_params:
                if not self.keep_reason.isChecked():
                    self.score_edit.clear()
                    self.assign_edit.clear()
                    self.reason_combo.setCurrentText("无")
            # 跳过学号后，继续下一个
            self._after_submit_serial()
            return

        # 准备提交当前学号
        date_str = self.date_edit.text().strip()
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
            self.date_edit.setText(date_str)
        op = "+" if self.op_plus.isChecked() else "-"
        category = self.category_combo.currentText()
        try:
            score_val = float(self.score_edit.text().strip())
        except:
            show_toast(self, f" 学号 {stu_id} 分数无效，跳过", "error")
            self.current_serial += 1
            if self.current_serial > self.serial_end:
                # 跳过之后已全部完成立即自动结束
                self._finish_serial()
                return
            self.serial_status.setText(f"当前：{self.current_serial}")
            if not self.fix_params and not self.keep_reason.isChecked():
                self.score_edit.clear()
                self.assign_edit.clear()
                self.reason_combo.setCurrentText("无")
            self._after_submit_serial()
            return
        score = score_val if op == "+" else -score_val
        try:
            discount = float(self.discount_edit.text().strip())
        except:
            discount = 100
        actual_score = round(score * (discount / 100.0), 2)

        assign_str = self.assign_edit.text().strip()
        assign_score = None
        if assign_str:
            try:
                assign_score = float(assign_str)
                assign_score = round(assign_score * (discount / 100.0), 2)
            except:
                assign_score = None

        note = self.reason_combo.currentText().strip()
        if note == "无":
            note = ""
        if discount != 100:
            note = f"{note} (折扣{discount}%)" if note else f"折扣{discount}%"

        name = self.app.id_to_name[stu_id]
        ok, msg = save_score_record(stu_id, name, date_str, op, category, actual_score, note, assign_score)
        if ok:
            show_toast(self, f" 学号 {stu_id} {name} 录入成功", "success")
            self.app.refresh_ranking()
        else:
            show_toast(self, f" 学号 {stu_id} 录入失败：{msg}", "error")

        # 提交完成，递增学号
        self.current_serial += 1
        if self.current_serial > self.serial_end:
            # 最后一个学号已录完立即自动结束
            self._finish_serial()
            return

        self.serial_status.setText(f"当前：{self.current_serial}")

        # 处理后续操作
        self._after_submit_serial()

    def _after_submit_serial(self):
        if self.fix_params:
            if not self.serial_paused:
                QTimer.singleShot(100, self.do_serial_submit)
        else:
            if self.keep_reason.isChecked():
                self.score_edit.setFocus()
                self.score_edit.selectAll()
            else:
                self.score_edit.clear()
                self.assign_edit.clear()
                self.reason_combo.setCurrentText("无")
                self.reason_combo.setFocus()
                if not self.enable_shortcut:      # 仅当快捷模式关闭时自动弹出
                    self._open_reason_dropdown()

    # 焦点跳转逻辑
    def _setup_enter_bindings(self):
        # 清除旧的 returnPressed 连接
        for widget in [self.stu_id_combo.lineEdit(), self.reason_combo.lineEdit(),
                       self.score_edit, self.start_serial, self.end_serial]:
            try:
                widget.returnPressed.disconnect()
            except TypeError:
                pass

        if self.serial_mode:
            self.start_serial.returnPressed.connect(self._on_start_serial_enter)
            self.end_serial.returnPressed.connect(self._on_end_serial_enter)
            self.reason_combo.lineEdit().returnPressed.connect(self._select_reason_and_focus_score)
            self.score_edit.returnPressed.connect(self.submit)
        else:
            self.stu_id_combo.lineEdit().returnPressed.connect(self._on_stu_id_enter)
            self.reason_combo.lineEdit().returnPressed.connect(self._select_reason_and_focus_score)
            self.score_edit.returnPressed.connect(self.submit)

        # 下拉列表选择后自动跳转到分数框
        try:
            self.reason_combo.activated.disconnect()
        except TypeError:
            pass
        self.reason_combo.activated.connect(self._focus_score)

    def _setup_tab_order(self):
        """设置 Tab 键顺序（按添加顺序已合理，无需额外设置）"""
        pass

    # 辅助焦点方法
    def _on_stu_id_enter(self):
        if self.serial_mode:
            return

        stu_id = self._resolve_student_id(self.stu_id_combo.currentText())
        if stu_id and stu_id in self.app.id_to_name:
            name = self.app.id_to_name[stu_id]
            normalized = f"{stu_id}  {name}"
            if self.stu_id_combo.currentText() != normalized:
                self.stu_id_combo.setCurrentText(normalized)

        # 切换焦点若事由已填则跳分数
        reason = self.reason_combo.currentText().strip()
        if reason and reason != "无":
            self.score_edit.setFocus()
            self.score_edit.selectAll()
        else:
            self.reason_combo.setFocus()
            if not self.enable_shortcut:
                self._open_reason_dropdown()

    def _select_reason_and_focus_score(self):
        """事由按 Enter：选中事由并跳转到分数（优化为一次 Enter 生效）"""
        choice = self.reason_combo.currentText().strip()
        if choice and choice != "无":
            self.on_reason_changed(choice)
        # 延迟聚焦，确保下拉菜单已完全关闭
        QTimer.singleShot(0, self._focus_score)

    def _focus_score(self):
        self.score_edit.setFocus()
        self.score_edit.selectAll()

    def _on_start_serial_enter(self):
        """连续模式：起始学号按 Enter 跳转到结束学号"""
        self.end_serial.setFocus()
        self.end_serial.selectAll()

    def _on_end_serial_enter(self):
        self.reason_combo.setFocus()
        if not self.enable_shortcut:      # 仅当快捷模式关闭时自动弹出
            self._open_reason_dropdown()

    def _open_reason_dropdown(self):
        """展开事由下拉列表"""
        if self.reason_combo:
            self.reason_combo.showPopup()

    def eventFilter(self, obj, event):
        from PyQt6.QtCore import QEvent

        # 只处理组合框或其编辑框的事件
        if obj == self.reason_combo or obj == self.reason_combo.lineEdit():
            if event.type() == QEvent.Type.KeyPress:
                if self.enable_shortcut:
                    key = event.key()
                    # 主键盘数字 1~9 的键码范围：49~57
                    if 49 <= key <= 57:
                        idx = key - 49 + 1   # 49 -> 1, 50 -> 2, ..., 57 -> 9
                    # 小键盘数字 1~9 的键码范围：97~105
                    elif 97 <= key <= 105:
                        idx = key - 97 + 1   # 97 -> 1, 98 -> 2, ..., 105 -> 9
                    else:
                        idx = None

                    if idx is not None:
                        count = self.reason_combo.count()
                        if idx < count:
                            self.reason_combo.setCurrentIndex(idx)
                            self.on_reason_changed(self.reason_combo.currentText())
                            QTimer.singleShot(0, self._focus_score)
                        return True  # 阻止数字输入
                return False  # 其他按键放行
        return super().eventFilter(obj, event)

    def update_shortcut_config(self):
        """由外部调用，重新读取快捷开关配置"""
        from app.config import load_config
        self.enable_shortcut = load_config().get("enable_reason_number_shortcut", True)