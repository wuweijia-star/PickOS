
# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""导出 / 导入页面 v6.6 卡片版"""

from PyQt6.QtGui import QDesktopServices, QColor, QDoubleValidator
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QLineEdit,
    QPushButton, QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QDialogButtonBox, QSizePolicy,QGridLayout,
)
from PyQt6.QtCore import QUrl, Qt
from qfluentwidgets import TitleLabel
from datetime import datetime
import os
import pandas as pd
import subprocess
import sys

from app.theme import get_theme_colors

# 主色：如需跟随主题，把这两行改为从 get_theme_colors() 取主色键
ACCENT = '#3B82F6'
ACCENT_HOVER = '#2F6FE0'
DANGER = '#E5534B'


#配色与样式

def _mix(c1, c2, ratio):
    """按 ratio 把 c1 朝 c2 方向插值，得到一套中性色层级"""
    a, b = QColor(c1), QColor(c2)
    r = int(a.red() + (b.red() - a.red()) * ratio)
    g = int(a.green() + (b.green() - a.green()) * ratio)
    bl = int(a.blue() + (b.blue() - a.blue()) * ratio)
    return QColor(r, g, bl).name()


def _palette():
    """从当前主题派生 7 级中性色，深浅色与自定义模式都不会出现"灰字看不见\""""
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


def export_qss(p):
    return f'''
#exportInterface {{ background: {p['page']}; }}
QLabel#ExportTitle {{ font-size: 22px; font-weight: 600; color: {p['fg']}; }}
QLabel#ExportSub  {{ font-size: 13px; color: {p['sub']}; }}

QFrame#PickCard {{ background: {p['card']}; border: 1px solid {p['border']}; border-radius: 14px; }}
QLabel#PickCardTitle {{ font-size: 15px; font-weight: 600; color: {p['fg']}; }}
QLabel#PickCardDesc  {{ font-size: 12px; color: {p['sub']}; }}
QLabel#PickRowTitle  {{ font-size: 14px; color: {p['fg']}; }}
QLabel#PickRowDesc   {{ font-size: 12px; color: {p['sub']}; }}
QLabel#PickUnit      {{ font-size: 13px; color: {p['sub']}; }}
QLabel#PickChip {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 4px 10px; font-size: 12px; color: {p['fg']};
}}
QFrame#PickSep {{ background: {p['border']}; max-height: 1px; border: none; }}

QLineEdit#PickField {{
    background: {p['fill']}; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 6px 10px; font-size: 13px; color: {p['fg']}; selection-background-color: {ACCENT};
}}
QLineEdit#PickField:hover {{ border-color: {p['hover']}; }}
QLineEdit#PickField:focus {{ border-color: {ACCENT}; background: {p['card']}; }}

QPushButton#PickPrimary {{
    background: {ACCENT}; border: none; border-radius: 8px;
    padding: 8px 18px; font-size: 13px; font-weight: 600; color: #FFFFFF;
}}
QPushButton#PickPrimary:hover {{ background: {ACCENT_HOVER}; }}
QPushButton#PickPrimary:pressed {{ background: {ACCENT_HOVER}; }}
QPushButton#PickGhost {{
    background: transparent; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 7px 16px; font-size: 13px; color: {p['sub']};
}}
QPushButton#PickGhost:hover {{ background: {p['hover']}; color: {p['fg']}; border-color: {p['hover']}; }}

QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {p['hover']}; border-radius: 4px; min-height: 40px; }}
QScrollBar::handle:vertical:hover {{ background: {p['border']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QScrollBar:horizontal {{ height: 0; }}
'''


def dialog_qss(p):
    """导出成功 / 导入预览两个对话框的样式，随主题走，不再固定暗色"""
    return f'''
QDialog {{ background: {p['card']}; }}
QDialog QLabel {{ color: {p['fg']}; }}
QLabel#DialogTitle {{ font-size: 17px; font-weight: 600; color: {ACCENT}; }}
QLabel#DialogSub {{ font-size: 12px; color: {p['sub']}; }}

QPushButton#PickPrimary {{
    background: {ACCENT}; border: none; border-radius: 8px;
    padding: 8px 16px; font-size: 13px; font-weight: 600; color: #FFFFFF;
}}
QPushButton#PickPrimary:hover {{ background: {ACCENT_HOVER}; }}
QPushButton#PickGhost {{
    background: transparent; border: 1px solid {p['border']}; border-radius: 8px;
    padding: 8px 16px; font-size: 13px; color: {p['fg']};
}}
QPushButton#PickGhost:hover {{ background: {p['hover']}; }}

QTableWidget {{
    background: {p['card']}; alternate-background-color: {p['page']};
    border: 1px solid {p['border']}; border-radius: 10px;
    gridline-color: transparent; color: {p['fg']}; font-size: 13px;
}}
QTableWidget::item {{ padding: 6px 8px; border-bottom: 1px solid {p['border']}; }}
QTableWidget::item:selected {{ background: {p['fill']}; color: {p['fg']}; }}
QHeaderView::section {{
    background: {p['fill']}; color: {p['sub']}; border: none;
    padding: 8px; font-size: 12px; font-weight: 600;
}}
QTableCornerButton::section {{ background: {p['fill']}; border: none; }}
'''


#布局构件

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
        self.body.setSpacing(6)
        outer.addLayout(self.body)

    def add_row(self, widget):
        self.body.addWidget(widget)
        return widget

    def add_separator(self):
        sep = QFrame()
        sep.setObjectName('PickSep')
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        self.body.addWidget(sep)

    def add_action(self, text, slot, align='right'):
        btn = QPushButton(text)
        btn.setObjectName('PickPrimary')
        btn.setFixedHeight(34)
        btn.setMinimumWidth(140)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(slot)
        row = QHBoxLayout()
        row.setContentsMargins(0, 8, 0, 0)
        row.setSpacing(10)
        if align == 'right':
            row.addStretch(1)
        row.addWidget(btn)
        if align != 'right':
            row.addStretch(1)
        self.body.addLayout(row)
        return btn


class FieldRow(QWidget):
    """左标题 + 副标题，右控件；右侧对齐保证所有控件落在同一条竖线上"""

    def __init__(self, title, desc='', control=None, parent=None):
        super().__init__(parent)
        self.setObjectName('PickRow')
        self.setMinimumHeight(58)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 4, 0, 4)
        lay.setSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(3)
        t = QLabel(title)
        t.setObjectName('PickRowTitle')
        left.addWidget(t)
        if desc:
            d = QLabel(desc)
            d.setObjectName('PickRowDesc')
            d.setWordWrap(True)
            left.addWidget(d)
        lay.addLayout(left, 1)

        if control is not None:
            control.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            lay.addWidget(control, 0,
                          Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)


def text_field(placeholder='', width=180, align='left'):
    edit = QLineEdit()
    edit.setObjectName('PickField')
    edit.setFixedWidth(width)
    edit.setClearButtonEnabled(True)
    if placeholder:
        edit.setPlaceholderText(placeholder)
    if align == 'right':
        edit.setAlignment(Qt.AlignmentFlag.AlignRight)
    return edit


#导出页

class ExportInterface(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.app = parent
        self.setObjectName('exportInterface')
        self.build_ui()

    def build_ui(self):

        p = _palette()
        self._pal = p
        self.setStyleSheet(export_qss(p))

        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 26, 32, 20)
        outer.setSpacing(18)

        # 顶部标题区
        header = QVBoxLayout()
        header.setSpacing(5)
        title = TitleLabel('导出 / 导入', self)
        title.setObjectName('ExportTitle')
        header.addWidget(title)
        sub = QLabel('导出积分汇总与成绩总览，或导入外部赋分总分')
        sub.setObjectName('ExportSub')
        header.addWidget(sub)
        outer.addLayout(header)

        # 卡片一：导出积分汇总
        c1 = Card('导出积分汇总', '按月导出积分汇总表，留空表示导出全部数据')
        self.month_edit = text_field('留空 = 全部', width=200)
        c1.add_row(FieldRow('统计月份', '格式 YYYY-MM，例如 2026-08', self.month_edit))
        c1.add_separator()
        c1.add_action('开始导出', self.do_export)

        # 卡片二：导出成绩总览
        c2 = Card('导出成绩总览', '导出本次与上次考试的对比总览表，内容与成绩页「总览」一致')
        scope = QLabel('本次 vs 上次 · 全部学生')
        scope.setObjectName('PickChip')
        c2.add_row(FieldRow('导出范围', '对比口径由成绩页决定，此处不单独设置', scope))
        c2.add_separator()
        c2.add_action('导出成绩总览', self.do_export_score_overview)

        # 卡片三：导入赋分总分
        c3 = Card('导入赋分总分',
                  '读取含「学号」与「赋分总分」两列的 Excel，按折扣比例换算后写入成绩')
        unit_box = QWidget()
        ub = QHBoxLayout(unit_box)
        ub.setContentsMargins(0, 0, 0, 0)
        ub.setSpacing(6)
        self.import_discount = text_field('100', width=90, align='right')
        self.import_discount.setText('100')
        self.import_discount.setValidator(QDoubleValidator(0.0, 1000.0, 2))
        ub.addWidget(self.import_discount)
        pct = QLabel('%')
        pct.setObjectName('PickUnit')
        ub.addWidget(pct)
        c3.add_row(FieldRow('折扣比例', '100 为不折扣，85 表示按 85% 计入', unit_box))
        c3.add_separator()
        c3.add_action('选择 Excel 并导入', self.import_assign)

        # 卡片四：导出记录（新增）
        c4 = Card('导出记录', '累计导出次数与最近导出文件，可快速定位')
        self.export_count_chip = QLabel('0 次')
        self.export_count_chip.setObjectName('PickChip')
        c4.add_row(FieldRow('累计导出次数', '每次成功导出都会累加', self.export_count_chip))

        self.last_export_chip = QLabel('暂无记录')
        self.last_export_chip.setObjectName('PickChip')
        self.last_export_chip.setMaximumWidth(220)
        c4.add_row(FieldRow('最近导出文件', '最近一次成功导出的文件名', self.last_export_chip))

        c4.add_separator()

        # 按钮行：打开文件夹 + 定位最近导出
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 8, 0, 0)
        btn_row.setSpacing(10)
        btn_row.addStretch(1)

        self.open_dir_btn = QPushButton('打开导出文件夹')
        self.open_dir_btn.setObjectName('PickGhost')
        self.open_dir_btn.setFixedHeight(34)
        self.open_dir_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_dir_btn.clicked.connect(self._open_export_dir)
        btn_row.addWidget(self.open_dir_btn)

        self.open_last_btn = QPushButton('打开最近导出位置')
        self.open_last_btn.setObjectName('PickPrimary')
        self.open_last_btn.setFixedHeight(34)
        self.open_last_btn.setMinimumWidth(150)
        self.open_last_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_last_btn.clicked.connect(self._open_last_export)
        btn_row.addWidget(self.open_last_btn)

        c4.body.addLayout(btn_row)

        # 网格布局：2×2
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        grid.addWidget(c1, 0, 0)          # 导出积分汇总
        grid.addWidget(c2, 0, 1)          # 导出成绩总览
        grid.addWidget(c3, 1, 0)          # 导入赋分总分
        grid.addWidget(c4, 1, 1)          # 导出记录
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        outer.addLayout(grid, 0)
        outer.addStretch(1)

        # 底部返回按钮
        foot = QHBoxLayout()
        foot.setContentsMargins(0, 0, 0, 0)
        back_btn = QPushButton('返回主菜单')
        back_btn.setObjectName('PickGhost')
        back_btn.setFixedHeight(34)
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        foot.addWidget(back_btn)
        foot.addStretch(1)
        outer.addLayout(foot)

        # 初始化统计显示
        self._refresh_export_stats()

    #导出：积分汇总

    def do_export(self):
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.export import export_excel_fallback
        from core.achievements import check_and_unlock_achievements

        month = self.month_edit.text().strip()
        if month:
            try:
                datetime.strptime(month, "%Y-%m")
            except:
                show_toast(self, " 月份格式应为 YYYY-MM", "error")
                return

        if self.app.stu_df is None:
            show_toast(self, " 请先加载学生名单", "error")
            return

        ok, msg = export_excel_fallback(self.app.stu_df, month if month else None)
        if not ok:
            show_toast(self, msg, "error")
            return

        # 从 msg 中提取文件路径
        filepath = None
        if "：" in msg:
            filepath = msg.split("：", 1)[-1].strip()
            if not os.path.exists(filepath):
                parts = filepath.split()
                for pp in parts:
                    if os.path.exists(pp):
                        filepath = pp
                        break

        # 更新计数与最近导出路径
        cfg = load_config()
        cfg["export_count"] = cfg.get("export_count", 0) + 1
        if filepath and os.path.exists(filepath):
            cfg["last_export_path"] = filepath
        save_config(cfg)
        check_and_unlock_achievements()
        self._refresh_export_stats()

        if filepath and os.path.exists(filepath):
            self.show_export_success_dialog(filepath)
        else:
            show_toast(self, msg, "success")

    #导出：成绩总览

    def do_export_score_overview(self):
        """导出成绩总览对比表"""
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.export import export_score_overview
        from core.achievements import check_and_unlock_achievements

        ok, msg = export_score_overview()
        if not ok:
            show_toast(self, msg, "error")
            return

        # 从 msg 中提取文件路径
        filepath = None
        if "：" in msg:
            filepath = msg.split("：", 1)[-1].strip()
            if not os.path.exists(filepath):
                parts = filepath.split()
                for pp in parts:
                    if os.path.exists(pp):
                        filepath = pp
                        break

        # 更新计数与最近导出路径
        cfg = load_config()
        cfg["export_count"] = cfg.get("export_count", 0) + 1
        if filepath and os.path.exists(filepath):
            cfg["last_export_path"] = filepath
        save_config(cfg)
        check_and_unlock_achievements()
        self._refresh_export_stats()

        if filepath and os.path.exists(filepath):
            self.show_export_success_dialog(filepath)
        else:
            show_toast(self, msg, "success")
    def show_export_success_dialog(self, filepath):
        """导出成功后的自定义对话框，包含三个按钮"""
        p = getattr(self, '_pal', None) or _palette()
        dialog = QDialog(self)
        dialog.setWindowTitle("导出成功")
        dialog.setFixedWidth(480)
        dialog.setStyleSheet(dialog_qss(p))

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(14)

        label = QLabel("导出成功")
        label.setObjectName("DialogTitle")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        # 文件名单独一行，路径过长时省略号截断而不是换行
        name = QLabel(os.path.basename(filepath))
        name.setObjectName("DialogSub")
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(name)

        layout.addSpacing(4)

        # 第一行：打开文件所在位置
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        open_dir_btn = QPushButton("打开文件所在位置")
        open_dir_btn.setObjectName("PickGhost")
        open_dir_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        open_dir_btn.setFixedHeight(36)
        open_dir_btn.clicked.connect(lambda: self._open_file_location(filepath))
        row1.addWidget(open_dir_btn)
        layout.addLayout(row1)

        # 第二行：打开 + 确认
        row2 = QHBoxLayout()
        row2.setSpacing(10)

        open_btn = QPushButton("打开文件")
        open_btn.setObjectName("PickGhost")
        open_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        open_btn.setFixedHeight(36)
        open_btn.clicked.connect(lambda: self._open_file(filepath))

        confirm_btn = QPushButton("完成")
        confirm_btn.setObjectName("PickPrimary")
        confirm_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        confirm_btn.setFixedHeight(36)
        confirm_btn.clicked.connect(dialog.accept)

        row2.addWidget(open_btn)
        row2.addWidget(confirm_btn)
        layout.addLayout(row2)

        dialog.exec()

    def _open_file_location(self, filepath):
        """打开文件夹并点亮目标文件，Windows走Shell API复用资源管理器，比重新起explorer快多了"""
        from ui.notifications import show_toast
        if not os.path.exists(filepath):
            show_toast(self, "文件不存在或已被移动", "warning")
            return

        try:
            if sys.platform.startswith("win"):
                filepath = os.path.normpath(filepath)
                if not self._win_open_and_select(filepath):
                    # 极端情况下的退化方案
                    subprocess.Popen(f'explorer /select,"{filepath}"')
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", filepath])
            else:
                # Linux 没有统一的高亮接口，退化为打开所在目录
                dir_path = os.path.dirname(filepath)
                QDesktopServices.openUrl(QUrl.fromLocalFile(dir_path))
        except Exception as e:
            dir_path = os.path.dirname(filepath)
            if os.path.exists(dir_path):
                QDesktopServices.openUrl(QUrl.fromLocalFile(dir_path))
            else:
                show_toast(self, f"无法打开文件夹：{e}", "error")

    @staticmethod
    def _win_open_and_select(filepath):
        """
        Windows: 调用 Shell API SHOpenFolderAndSelectItems
        - 复用已运行的资源管理器快
        - 系统会主动将窗口带到前台自动聚焦
        返回 True 表示成功，False 表示需要退化处理
        """
        try:
            import ctypes
            from ctypes import wintypes

            shell32 = ctypes.windll.shell32
            ole32 = ctypes.windll.ole32

            # 声明参数类型，避免 64 位下指针截断
            shell32.SHParseDisplayName.argtypes = [
                wintypes.LPCWSTR,                    # pszName
                ctypes.c_void_p,                     # pbc
                ctypes.POINTER(ctypes.c_void_p),     # ppidl
                wintypes.DWORD,                      # sfGAOIn
                ctypes.POINTER(wintypes.DWORD),      # psfGAOOut
            ]
            shell32.SHParseDisplayName.restype = ctypes.c_long

            shell32.SHOpenFolderAndSelectItems.argtypes = [
                ctypes.c_void_p,   # pidlFolder
                ctypes.c_uint,     # cidl
                ctypes.c_void_p,   # apidl
                wintypes.DWORD,    # dwFlags
            ]
            shell32.SHOpenFolderAndSelectItems.restype = ctypes.c_long

            ole32.CoInitialize(None)
            try:
                pidl = ctypes.c_void_p()
                hr = shell32.SHParseDisplayName(
                    filepath, None, ctypes.byref(pidl), 0, None
                )
                if hr != 0 or not pidl:
                    return False
                try:
                    shell32.SHOpenFolderAndSelectItems(pidl, 0, None, 0)
                finally:
                    ole32.CoTaskMemFree(pidl)
                return True
            finally:
                ole32.CoUninitialize()
        except Exception:
            return False

    def _open_file(self, filepath):
        """用系统默认程序打开文件"""
        if os.path.exists(filepath):
            QDesktopServices.openUrl(QUrl.fromLocalFile(filepath))

    #导入赋分

    def import_assign(self):
        from ui.notifications import show_toast
        from ui.widgets.scrolling_header import install_scrolling_header
        file_path, _ = QFileDialog.getOpenFileName(self, "选择包含赋分总分的Excel文件", "", "Excel 文件 (*.xlsx);;所有文件 (*)")
        if not file_path:
            return
        try:
            discount = float(self.import_discount.text().strip())
        except:
            show_toast(self, " 请输入有效折扣比例", "error")
            return
        if self.app.stu_df is None:
            show_toast(self, " 请先加载学生名单", "error")
            return
        try:
            df_import = pd.read_excel(file_path, engine="openpyxl")
        except Exception as e:
            show_toast(self, f" 读取文件失败：{e}", "error")
            return
        if "学号" not in df_import.columns:
            show_toast(self, " Excel中没有'学号'列", "error")
            return
        score_col = None
        for col in df_import.columns:
            if str(col).strip() == "赋分总分":
                score_col = col
                break
        if score_col is None:
            show_toast(self, " 没有找到'赋分总分'列", "error")
            return

        preview_data = []
        valid_ids = set(self.app.stu_df["学号"].values)
        for _, row in df_import.iterrows():
            stu_id = str(row["学号"])
            name = self.app.id_to_name.get(stu_id, "（不在名单）")
            raw = pd.to_numeric(row[score_col], errors='coerce')
            if pd.isna(raw):
                raw = 0
            discounted = round(raw * (discount/100.0), 2)
            preview_data.append((stu_id, name, raw, discounted, stu_id in valid_ids))

        p = getattr(self, '_pal', None) or _palette()
        dialog = QDialog(self)
        dialog.setStyleSheet(dialog_qss(p))
        dialog.setWindowTitle("导入赋分预览")
        dialog.resize(720, 460)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)

        head = QLabel(os.path.basename(file_path))
        head.setObjectName("DialogSub")
        layout.addWidget(head)

        table = QTableWidget()
        install_scrolling_header(table)
        table.setAutoFillBackground(True)  # 强制填充背景
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["学号", "姓名", "原始分数", "折扣后分数", "状态"])
        table.setRowCount(len(preview_data))
        table.verticalHeader().setVisible(False)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        green = QColor('#2E9E5B' if QColor(p['fg']).lightnessF() < 0.5 else '#4CC77F')
        red = QColor(DANGER)
        for i, (sid, name, raw, disc, matched) in enumerate(preview_data):
            table.setItem(i, 0, QTableWidgetItem(sid))
            table.setItem(i, 1, QTableWidgetItem(name))
            table.setItem(i, 2, QTableWidgetItem(str(raw)))
            table.setItem(i, 3, QTableWidgetItem(str(disc)))
            state = QTableWidgetItem("匹配" if matched else "不在名单")
            state.setForeground(green if matched else red)
            table.setItem(i, 4, state)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setHighlightSections(False)
        table.setMinimumHeight(280)
        layout.addWidget(table)

        info = QLabel(f"共 {len(preview_data)} 条记录，匹配 {sum(1 for *_x, m in preview_data if m)} 人")
        info.setObjectName("DialogSub")
        layout.addWidget(info)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        ok_btn = btn_box.button(QDialogButtonBox.StandardButton.Ok)
        if ok_btn is not None:
            ok_btn.setText("确认导入")
            ok_btn.setObjectName("PickPrimary")
        cancel_btn = btn_box.button(QDialogButtonBox.StandardButton.Cancel)
        if cancel_btn is not None:
            cancel_btn.setText("取消")
            cancel_btn.setObjectName("PickGhost")
        btn_box.accepted.connect(lambda: self.confirm_import(file_path, discount, dialog))
        btn_box.rejected.connect(dialog.reject)
        layout.addWidget(btn_box)
        dialog.exec()

    def confirm_import(self, file_path, discount, dialog):
        from ui.notifications import show_toast
        from core.import_assign import import_assign_scores
        dialog.accept()
        success, fail = import_assign_scores(self.app.stu_df, file_path, discount)
        if success > 0:
            show_toast(self, f" 成功导入 {success} 条赋分总分记录，失败 {len(fail)} 个", "success")
            self.app.refresh_ranking()
        else:
            show_toast(self, f" 导入失败：{', '.join(fail[:5])}", "error")

    # 导出记录统计相关
    def _refresh_export_stats(self):
        """刷新导出次数与最近导出文件显示"""
        from app.config import load_config
        try:
            cfg = load_config()
            count = cfg.get("export_count", 0)
            self.export_count_chip.setText(f"{count} 次")

            last = cfg.get("last_export_path")
            if last and os.path.exists(last):
                name = os.path.basename(last)
                # 太长时中间省略，避免撑爆 chip
                if len(name) > 22:
                    name = name[:10] + "…" + name[-10:]
                self.last_export_chip.setText(name)
                self.last_export_chip.setToolTip(last)
                self.open_last_btn.setEnabled(True)
            else:
                self.last_export_chip.setText("暂无记录")
                self.last_export_chip.setToolTip("")
                self.open_last_btn.setEnabled(False)
        except Exception:
            pass

    def _get_export_dir(self):
        """解析导出目录：优先从最近导出路径推导，否则尝试常见路径函数"""
        from app.config import load_config
        try:
            cfg = load_config()
            last = cfg.get("last_export_path")
            if last and os.path.exists(last):
                d = os.path.dirname(last)
                if os.path.isdir(d):
                    return d
        except Exception:
            pass

        # 尝试 app.paths 里可能存在的导出目录函数
        try:
            import app.paths as paths_mod
            for name in ("get_exports_dir", "get_export_dir", "exports_dir"):
                fn = getattr(paths_mod, name, None)
                if callable(fn):
                    d = fn()
                    if d and os.path.isdir(d):
                        return d
        except Exception:
            pass

        # 兜底：基于 user 目录拼接
        try:
            import app.paths as paths_mod
            for name in ("get_user_dir", "user_dir"):
                fn = getattr(paths_mod, name, None)
                if callable(fn):
                    base = fn()
                    if base:
                        d = os.path.join(base, "exports")
                        if os.path.isdir(d):
                            return d
        except Exception:
            pass

        return None

    def _open_export_dir(self):
        """打开导出文件夹本身（不选中文件）"""
        from ui.notifications import show_toast
        d = self._get_export_dir()
        if d and os.path.isdir(d):
            QDesktopServices.openUrl(QUrl.fromLocalFile(d))
        else:
            show_toast(self, "尚未找到导出文件夹，请先执行一次导出", "warning")

    def _open_last_export(self):
        """在资源管理器中定位最近导出的文件"""
        from ui.notifications import show_toast
        from app.config import load_config
        try:
            cfg = load_config()
            last = cfg.get("last_export_path")
        except Exception:
            last = None

        if last and os.path.exists(last):
            self._open_file_location(last)
        else:
            show_toast(self, "最近导出文件不存在或已被移动", "warning")