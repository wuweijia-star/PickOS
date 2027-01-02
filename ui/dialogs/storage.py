# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""存储分析、分组统计与清理对话框"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QMessageBox,
    QDialog, QFrame, QVBoxLayout, QHBoxLayout,
    QSpinBox, QSizePolicy,QScrollArea,
)
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl
from PyQt6.QtCore import (Qt)
import os
import subprocess
import sys

class GroupCountDialog(QDialog):
    """分组保留条数配置对话框：每个类型一行，各配一个 SpinBox"""
    def __init__(self, parent, title, group_names, current_counts):
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle(f"⚙️ {title} · 分组保留条数")
        # 自适应高度
        h = 130 + 46 * max(1, len(group_names))
        self.setFixedSize(440, min(600, h))
        self.setStyleSheet(DIALOG_STYLE)

        self.result_counts = dict(current_counts)
        self.spins = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        info = QLabel("为每种类型分别设置保留条数：\n"
                      "同类文件超出条数时，最旧的文件会被自动删除。")
        info.setStyleSheet("color: #A0A0B0; font-size: 13px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        # 每种类型一行
        for name in group_names:
            row = QHBoxLayout()
            row.setSpacing(10)

            lbl = QLabel(name)
            lbl.setStyleSheet("color: #E0E0E0; font-size: 14px;")
            lbl.setFixedWidth(190)
            row.addWidget(lbl)

            spin = QSpinBox()
            spin.setRange(1, 999)
            spin.setValue(int(current_counts.get(name, 5)))
            spin.setFixedWidth(90)
            row.addWidget(spin)

            row.addWidget(QLabel("条"))
            row.addStretch()
            layout.addLayout(row)
            self.spins[name] = spin

        layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        ok_btn = QPushButton("确定")
        ok_btn.setFixedWidth(110)
        ok_btn.clicked.connect(self._on_ok)
        cancel_btn = QPushButton("取消")
        cancel_btn.setFixedWidth(110)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def _on_ok(self):
        for name, spin in self.spins.items():
            self.result_counts[name] = spin.value()
        self.accept()
class StorageSubDialog(QDialog):
    """某个大类下的子文件列表：双击操作 + 按类型分组保留条数"""
    def __init__(self, category, parent=None):
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.category = category
        self.parent_dialog = parent
        self.key = category.get("key", "")
        # 只有"导出文件"和"备份文件"支持条数管理
        self.manage_count = self.key in ("exports", "backups")
        # 对应的 config 字段名（dict）
        self.counts_field = {
            "exports": "export_keep_counts",
            "backups": "backup_keep_counts",
        }.get(self.key, "")

        self.setWindowTitle(f"{category.get('icon', '📁')}  {category.get('name', '')}")
        self.resize(620, 660)
        self.setStyleSheet(DIALOG_STYLE)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        # 打开时应用一次保留规则
        if self.manage_count and self.counts_field:
            self._apply_keep_count_grouped()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 18)
        layout.setSpacing(12)

        # 标题 分组保留条数按钮
        top_row = QHBoxLayout()
        title = QLabel(f"{category.get('icon', '📁')}  {category.get('name', '')}")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        top_row.addWidget(title)
        top_row.addStretch()

        if self.manage_count:
            count_btn = QPushButton("⚙️ 分组保留条数")
            count_btn.setFixedHeight(36)
            count_btn.clicked.connect(self._open_group_count_dialog)
            top_row.addWidget(count_btn)

        layout.addLayout(top_row)

        # 汇总
        self.summary_label = QLabel("")
        self.summary_label.setStyleSheet("color: #A0A0B0; font-size: 13px;")
        layout.addWidget(self.summary_label)

        # 描述
        if category.get("desc"):
            desc = QLabel(category["desc"])
            desc.setStyleSheet("color: #808090; font-size: 12px;")
            desc.setWordWrap(True)
            layout.addWidget(desc)

        # 提示
        if self.manage_count:
            tip = QLabel("（双击文件可进行操作；各类型超出保留条数后，最旧的文件会自动删除）")
        else:
            tip = QLabel("（只读列表，仅用于查看占用大小）")
        tip.setStyleSheet("color: #808090; font-size: 12px;")
        layout.addWidget(tip)

        # 滚动列表
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                width: 6px; background: transparent; margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #4A4A5A; border-radius: 3px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: #6A6A7A; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)
        self.container = QWidget()
        self.container.setStyleSheet("background: transparent;")
        self.list_layout = QVBoxLayout(self.container)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(6)
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll, stretch=1)

        # 底部按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        open_btn = QPushButton("📂 打开所在目录")
        open_btn.clicked.connect(self._open_dir)
        btn_row.addWidget(open_btn)

        close_btn = QPushButton("关闭")
        close_btn.setFixedWidth(110)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._refresh_list()

    def _all_type_names(self):
        from core.storage import _all_keep_type_names
        return _all_keep_type_names(self.key)

    def _match_file_type(self, filename):
        from core.storage import _match_keep_type
        return _match_keep_type(self.key, filename)

    def _apply_keep_count_grouped(self):
        from core.storage import apply_keep_counts
        return apply_keep_counts(self.key, self.category.get("dir_path", ""))

    def _open_group_count_dialog(self):
        """打开分组保留条数配置对话框"""
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        cfg = load_config()
        counts = dict(cfg.get(self.counts_field, {}))
        # 补齐所有类型
        for name in self._all_type_names():
            counts.setdefault(name, 5)

        dlg = GroupCountDialog(self, self.category.get("name", ""),
                               self._all_type_names(), counts)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        # 保存
        cfg = load_config()
        cfg[self.counts_field] = dlg.result_counts
        save_config(cfg)

        # 立即应用清理
        deleted = self._apply_keep_count_grouped()

        # 刷新父对话框（圆环 / 卡片 / 底部）
        if self.parent_dialog is not None:
            self.parent_dialog._refresh()
        self._refresh_list()

        if deleted > 0:
            show_toast(self, f"分组保留条数已保存，删除 {deleted} 个较旧文件", "success")
        else:
            show_toast(self, "分组保留条数已保存", "success")

    #列表填充 
    def _refresh_list(self):
        # 清空旧行
        from app.config import load_config
        from core.storage import _format_size_split
        from ui.widgets.storage_chart import FileRow
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

        # 从父对话框重新拿最新数据
        items = []
        if self.parent_dialog is not None:
            for c in self.parent_dialog.categories:
                if c.get("key") == self.key:
                    self.category = c
                    items = list(c.get("items", []))
                    break
        if not items:
            items = list(self.category.get("items", []))

        # 按 mtime 从新到旧
        def _mtime(x):
            p = x.get("path", "")
            try:
                return os.path.getmtime(p) if os.path.exists(p) else 0
            except OSError:
                return 0
        items.sort(key=lambda x: -_mtime(x))

        if not items:
            empty = QLabel("暂无文件")
            empty.setStyleSheet("color: #808090; font-size: 13px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.list_layout.addWidget(empty)
        else:
            for it in items:
                self.list_layout.addWidget(FileRow(it, self))
        self.list_layout.addStretch()

        # 更新汇总（含按类型统计）
        total = sum(x.get("size", 0) for x in items)
        num_str, unit_str = _format_size_split(total)
        summary = f"共 {len(items)} 个文件 · 总占用 {num_str} {unit_str}"

        if self.manage_count and items:
            # 按类型计数
            cfg = load_config()
            counts = cfg.get(self.counts_field, {})
            per_type = {}
            for it in items:
                t = self._match_file_type(it["name"])
                per_type[t] = per_type.get(t, 0) + 1
            parts = []
            for name in self._all_type_names():
                if name in per_type:
                    limit = counts.get(name, 5)
                    parts.append(f"{name} {per_type[name]}/{limit}")
            if parts:
                summary += "    |    " + " · ".join(parts)

        self.summary_label.setText(summary)

    #双击操作
    def open_file_menu(self, item):
        from ui.notifications import show_toast
        from core.storage import _format_size
        from ui.styles import DIALOG_STYLE
        path = item.get("path", "")
        if not path or not os.path.exists(path):
            show_toast(self, "文件不存在或已被删除", "warning")
            self._refresh_list()
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("操作文件")
        dlg.setFixedSize(480, 230)
        dlg.setStyleSheet(DIALOG_STYLE)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(25, 22, 25, 22)
        lay.setSpacing(14)

        name = os.path.basename(path)
        info = QLabel(f"文件：{name}\n大小：{_format_size(item.get('size', 0))}")
        info.setStyleSheet("color: #E0E0E0; font-size: 14px;")
        info.setWordWrap(True)
        lay.addWidget(info)

        # 第一行：打开文件所在位置
        row1 = QHBoxLayout()
        open_dir_btn = QPushButton("📂 打开文件所在位置")
        open_dir_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        open_dir_btn.clicked.connect(lambda: (dlg.accept(), self._open_file_location(path)))
        row1.addWidget(open_dir_btn)
        lay.addLayout(row1)

        # 第二行：打开 / 删除 / 取消
        row2 = QHBoxLayout()
        row2.setSpacing(10)

        open_btn = QPushButton("📄 打开")
        open_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        open_btn.clicked.connect(lambda: (dlg.accept(), self._open_file(path)))

        del_btn = QPushButton("🗑️ 删除")
        del_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        del_btn.setStyleSheet("""
            QPushButton {
                border-radius: 10px;
                padding: 8px 20px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #EF5350, stop:1 #D32F2F);
                color: white;
                font-weight: 600;
                border: 1px solid rgba(239, 83, 80, 0.3);
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #D32F2F, stop:1 #B71C1C);
            }
            QPushButton:pressed { background: #B71C1C; }
        """)
        del_btn.clicked.connect(lambda: (dlg.accept(), self._delete_file(path)))

        cancel_btn = QPushButton("取消")
        cancel_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        cancel_btn.clicked.connect(dlg.reject)

        row2.addWidget(open_btn)
        row2.addWidget(del_btn)
        row2.addWidget(cancel_btn)
        lay.addLayout(row2)

        dlg.exec()

    #单文件操作
    def _open_file_location(self, path):
        from ui.notifications import show_toast
        from ui.pages.export import ExportInterface
        try:
            norm = os.path.normpath(path)
            if sys.platform.startswith("win"):
                if not ExportInterface._win_open_and_select(norm):
                    subprocess.Popen(f'explorer /select,"{norm}"')
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", norm])
            else:
                QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(norm)))
        except Exception as e:
            show_toast(self, f"无法打开位置：{e}", "error")

    def _open_file(self, path):
        if os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _delete_file(self, path):
        from ui.notifications import show_toast
        from ui.styles import DIALOG_STYLE
        msg = QMessageBox(self)
        msg.setWindowTitle("确认删除")
        msg.setText(f"确定要删除文件\n“{os.path.basename(path)}” 吗？\n此操作不可恢复！")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        msg.setStyleSheet(DIALOG_STYLE)
        if msg.exec() != QMessageBox.StandardButton.Yes:
            return
        try:
            os.remove(path)
            show_toast(self, "文件已删除", "success")
        except Exception as e:
            show_toast(self, f"删除失败：{e}", "error")
            return
        if self.parent_dialog is not None:
            self.parent_dialog._refresh()
        self._refresh_list()

    def _open_dir(self):
        dir_path = self.category.get("dir_path", "")
        if dir_path and os.path.exists(dir_path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(dir_path))


# 主对话框
class StorageAnalyzerDialog(QDialog):
    """存储空间主对话框：大圆环 + 图例 + 大类卡片列表（全部随滚动条滑动）"""
    def __init__(self, parent=None):
        from app.theme import get_theme_colors
        from core.storage import apply_keep_counts
        from ui.widgets.storage_chart import DonutChart, LegendWidget
        from ui.styles import DIALOG_STYLE
        from app.constants import BACKUP_DIR, EXPORT_DIR
        super().__init__(parent)
        _c = get_theme_colors()
        self.setWindowTitle("💾 存储空间")
        self.resize(720, 800)
        self.setStyleSheet(DIALOG_STYLE)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        apply_keep_counts("exports", os.path.abspath(EXPORT_DIR))
        apply_keep_counts("backups", os.path.abspath(BACKUP_DIR))

        self.categories = self._collect_storage_data()
        self.total_size = sum(c["size"] for c in self.categories)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(24, 20, 24, 18)
        outer_layout.setSpacing(14)

        title_row = QHBoxLayout()
        title = QLabel("💾 存储空间")
        title.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {_c['fg']};")
        title_row.addWidget(title)
        title_row.addStretch()

        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setFixedSize(110, 36)
        refresh_btn.clicked.connect(self._refresh)
        title_row.addWidget(refresh_btn)

        open_dir_btn = QPushButton("📂 打开目录")
        open_dir_btn.setFixedSize(140, 36)
        open_dir_btn.clicked.connect(self._open_user_dir)
        title_row.addWidget(open_dir_btn)

        outer_layout.addLayout(title_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                width: 6px; background: transparent; margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #4A4A5A; border-radius: 3px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: #6A6A7A; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)
        self.scroll = scroll

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(14)

        chart_card = QFrame()
        chart_card.setStyleSheet(f"""
            QFrame {{
                background: rgba(100, 181, 246, 0.05);
                border-radius: 16px;
                border: 1px solid {_c['border']};
            }}
        """)
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(20, 16, 20, 16)
        chart_layout.setSpacing(10)

        self.donut_chart = DonutChart()
        self.donut_chart.setFixedHeight(240)
        chart_layout.addWidget(self.donut_chart)

        self.legend = LegendWidget()
        chart_layout.addWidget(self.legend)

        self._update_donut_and_legend(animate=True)
        content_layout.addWidget(chart_card)

        self.card_container = QWidget()
        self.card_container.setStyleSheet("background: transparent;")
        self.card_layout = QVBoxLayout(self.card_container)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        self.card_layout.setSpacing(12)
        self._populate_cards()
        content_layout.addWidget(self.card_container)
        content_layout.addStretch()

        scroll.setWidget(self.content_widget)
        outer_layout.addWidget(scroll, stretch=1)

        self.footer_label = QLabel("")
        self.footer_label.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 12px;")
        self.footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer_label.setWordWrap(True)
        outer_layout.addWidget(self.footer_label)
        self._update_footer()

        close_btn = QPushButton("关闭")
        close_btn.setFixedSize(140, 38)
        close_btn.clicked.connect(self.accept)
        outer_layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

 
    def _collect_category_segments(self):
        from core.storage import _format_size_split
        segments = []
        for c in self.categories:
            if c.get("size", 0) <= 0:
                continue
            segments.append({
                "name": c["name"],
                "size": c["size"],
                "color": c["color"],
            })
        num_str, unit_str = _format_size_split(self.total_size)
        if self.total_size > 0:
            sub = "user 总占用"
        else:
            sub = "暂无数据"
        return segments, num_str, unit_str, sub

    def _update_donut_and_legend(self, animate=True):
        segments, num_str, unit_str, sub = self._collect_category_segments()
        self.donut_chart.set_data(segments, num_str, unit_str, sub, animate=animate)
        self.legend.update_items(segments)

    def _populate_cards(self):
        from app.theme import get_theme_colors
        from ui.widgets.storage_chart import CategoryCard
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

        shown = [c for c in self.categories if c.get("size", 0) > 0]
        if not shown:
            _c = get_theme_colors()
            empty = QLabel("暂无数据")
            empty.setStyleSheet(f"color: {_c['fg_dim']}; font-size: 13px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.card_layout.addWidget(empty)
            return

        for c in shown:
            card = CategoryCard(c, on_open=self._open_category)
            self.card_layout.addWidget(card)

    def _open_category(self, category):
        dlg = StorageSubDialog(category, self)
        dlg.exec()

    def _refresh(self):
        from core.storage import apply_keep_counts
        from app.constants import BACKUP_DIR, EXPORT_DIR
        scrollbar = self.scroll.verticalScrollBar()
        saved_scroll = scrollbar.value() if scrollbar else 0

        apply_keep_counts("exports", os.path.abspath(EXPORT_DIR))
        apply_keep_counts("backups", os.path.abspath(BACKUP_DIR))

        self.categories = self._collect_storage_data()
        self.total_size = sum(c["size"] for c in self.categories)

        self._update_donut_and_legend(animate=True)
        self._populate_cards()
        self._update_footer()

        if scrollbar:
            scrollbar.setValue(saved_scroll)

    def _open_user_dir(self):
        from app.constants import USER_DIR
        path = os.path.abspath(USER_DIR)
        if os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _update_footer(self):
        from core.storage import _format_size
        from app.constants import USER_DIR
        try:
            import psutil
            disk = psutil.disk_usage(os.path.abspath(USER_DIR))
            text = (f"user 目录共占用 {_format_size(self.total_size)}    |    "
                    f"磁盘已用 {_format_size(disk.used)} / {_format_size(disk.total)}"
                    f"（剩余 {_format_size(disk.free)}）")
        except Exception:
            text = f"user 目录共占用 {_format_size(self.total_size)}"
        self.footer_label.setText(text)

    @staticmethod
    def _list_files(path):
        items = []
        if not os.path.exists(path):
            return items
        try:
            for f in os.listdir(path):
                p = os.path.join(path, f)
                if os.path.isfile(p):
                    try:
                        items.append({
                            "name": f,
                            "path": p,
                            "size": os.path.getsize(p)
                        })
                    except OSError:
                        pass
        except OSError:
            pass
        items.sort(key=lambda x: -x["size"])
        return items

    def _collect_storage_data(self):
        from app.constants import BACKUP_DIR, DATA_DIR, EXPORT_DIR
        categories = []
        csv_items = [it for it in self._list_files(DATA_DIR) if it["name"].lower().endswith(".csv")]
        categories.append({
            "key": "csv", "name": "积分数据", "icon": "📊",
            "size": sum(x["size"] for x in csv_items),
            "color": "#64B5F6", "desc": "包含所有班级积分记录、成绩数据的 CSV 文件。",
            "items": csv_items, "dir_path": os.path.abspath(DATA_DIR),
        })
        excel_items = [it for it in self._list_files(DATA_DIR) if it["name"].lower().endswith((".xlsx", ".xls"))]
        categories.append({
            "key": "excel", "name": "名单文件", "icon": "📁",
            "size": sum(x["size"] for x in excel_items),
            "color": "#81C784", "desc": "包含班级名单、导出模板等 Excel 文件。",
            "items": excel_items, "dir_path": os.path.abspath(DATA_DIR),
        })
        exports_items = self._list_files(EXPORT_DIR)
        categories.append({
            "key": "exports", "name": "导出文件", "icon": "📤",
            "size": sum(x["size"] for x in exports_items),
            "color": "#FFB74D", "desc": "所有导出的 Excel 汇总表、成绩总览等文件。",
            "items": exports_items, "dir_path": os.path.abspath(EXPORT_DIR),
            "button_text": "管理",
        })
        backups_items = self._list_files(BACKUP_DIR)
        categories.append({
            "key": "backups", "name": "备份文件", "icon": "💾",
            "size": sum(x["size"] for x in backups_items),
            "color": "#F06292", "desc": "系统自动生成的名单、积分记录等备份文件。",
            "items": backups_items, "dir_path": os.path.abspath(BACKUP_DIR),
            "button_text": "管理",
        })
        json_items = [it for it in self._list_files(DATA_DIR) if it["name"].lower().endswith(".json")]
        categories.append({
            "key": "config", "name": "便签与配置", "icon": "📝",
            "size": sum(x["size"] for x in json_items),
            "color": "#BA68C8", "desc": "包含便签、系统配置、自定义名单等 JSON 文件。",
            "items": json_items, "dir_path": os.path.abspath(DATA_DIR),
        })
        return categories
