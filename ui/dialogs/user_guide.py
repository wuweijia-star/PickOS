# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""使用指南对话框"""
from PyQt6.QtWidgets import (
    QApplication, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QDialog, QVBoxLayout, QHBoxLayout,
    QSpinBox, QTextBrowser,QTextEdit,
)
from PyQt6.QtGui import (QColor, QTextCursor)

class UserGuideDialog(QDialog):
    """使用指南对话框（支持多结果搜索、字号调整）"""

    def __init__(self, parent=None):
        from app.docs import load_user_guide_text
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("📖 使用指南")
        self.resize(1000, 760)
        self.setStyleSheet(DIALOG_STYLE)

        # 搜索状态
        self.search_matches = []      # 所有匹配位置的字符索引
        self.search_index = -1        # 当前高亮的匹配索引
        self.last_keyword = ""        # 上次搜索的关键词
        self.current_font_size = 13   # 当前字号

        # 居中
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # 标题
        title = QLabel("📖 PickOS 班级管理系统使用指南")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        # 工具行
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        toolbar.addWidget(QLabel("搜索："))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入关键字（回车定位，再按回车跳下一个）")
        self.search_edit.setFixedWidth(280)
        self.search_edit.returnPressed.connect(self._do_search)
        toolbar.addWidget(self.search_edit)

        find_btn = QPushButton("🔍 查找")
        find_btn.setMinimumWidth(110)      # 自适应宽度
        find_btn.setMinimumHeight(34)
        find_btn.clicked.connect(self._do_search)
        toolbar.addWidget(find_btn)

        self.next_btn = QPushButton("下一个")
        self.next_btn.setMinimumWidth(100)  
        self.next_btn.setMinimumHeight(34)
        self.next_btn.setEnabled(False)
        self.next_btn.clicked.connect(self._next_match)
        toolbar.addWidget(self.next_btn)

        clear_btn = QPushButton("清除高亮")
        clear_btn.setMinimumWidth(120)      
        clear_btn.setMinimumHeight(34)
        clear_btn.clicked.connect(self._clear_highlight)
        toolbar.addWidget(clear_btn)

        toolbar.addStretch()

        # 状态标签
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #A0A0B0; font-size: 13px;")
        toolbar.addWidget(self.status_label)

        toolbar.addStretch()

        # 字号
        toolbar.addWidget(QLabel("字号："))
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 24)
        self.font_size_spin.setValue(13)
        self.font_size_spin.setFixedWidth(70)
        self.font_size_spin.valueChanged.connect(self._apply_font_size)
        toolbar.addWidget(self.font_size_spin)

        layout.addLayout(toolbar)

        # 指南内容浏览器
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setPlainText(load_user_guide_text())
        layout.addWidget(self.browser)
      
        self._apply_font_size(self.current_font_size)

        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        copy_btn = QPushButton("📋 复制全文")
        copy_btn.setMinimumWidth(130)      
        copy_btn.setMinimumHeight(34)
        copy_btn.clicked.connect(self._copy_all)
        btn_layout.addWidget(copy_btn)

        close_btn = QPushButton("关闭")
        close_btn.setMinimumWidth(90)     
        close_btn.setMinimumHeight(34)
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    # 搜索逻辑
    def _do_search(self):
        """执行搜索：关键词变了就重新搜索全部匹配；否则跳到下一个"""
        from ui.notifications import show_toast
        keyword = self.search_edit.text().strip()
        if not keyword:
            self._clear_highlight()
            return

        #跳到下一个
        if keyword == self.last_keyword and self.search_matches:
            self._next_match()
            return

        #  清空旧结果并重新搜索
        self._clear_highlight(keep_keyword=True)
        self.last_keyword = keyword

        # 找到所有匹配
        text = self.browser.toPlainText()
        matches = []
        start = 0
        while True:
            idx = text.find(keyword, start)
            if idx == -1:
                break
            matches.append(idx)
            start = idx + len(keyword)

        self.search_matches = matches
        self.search_index = -1

        if matches:
            self.status_label.setText(f"找到 {len(matches)} 条匹配")
            self.next_btn.setEnabled(True)
            self._next_match()
        else:
            self.status_label.setText(f"未找到：{keyword}")
            self.next_btn.setEnabled(False)
            show_toast(self, f"未找到：{keyword}", "info")

    def _next_match(self):
        """高亮并跳到下一个匹配"""
        if not self.search_matches:
            return
        self.search_index = (self.search_index + 1) % len(self.search_matches)
        self._highlight_all_matches()

        # 滚动到当前匹配
        idx = self.search_matches[self.search_index]
        cursor = QTextCursor(self.browser.document())
        cursor.setPosition(idx)
        cursor.setPosition(idx + len(self.last_keyword),
                            QTextCursor.MoveMode.KeepAnchor)
        self.browser.setTextCursor(cursor)
        self.browser.ensureCursorVisible()

        # 更新状态
        self.status_label.setText(
            f"第 {self.search_index + 1} / {len(self.search_matches)} 条匹配"
        )

    def _highlight_all_matches(self):
        """高亮全部匹配：当前项金黄，其余蓝色"""
        keyword = self.last_keyword
        if not keyword:
            self.browser.setExtraSelections([])
            return

        selections = []
        for i, idx in enumerate(self.search_matches):
            cursor = QTextCursor(self.browser.document())
            cursor.setPosition(idx)
            cursor.setPosition(idx + len(keyword),
                                QTextCursor.MoveMode.KeepAnchor)
            sel = QTextEdit.ExtraSelection()
            sel.cursor = cursor
            if i == self.search_index:
                # 当前匹配项 —— 金黄
                sel.format.setBackground(QColor("#FFD700"))
                sel.format.setForeground(QColor("#000000"))
            else:
                # 其它匹配项 —— 蓝色
                sel.format.setBackground(QColor("#64B5F6"))
                sel.format.setForeground(QColor("#FFFFFF"))
            selections.append(sel)

        self.browser.setExtraSelections(selections)

    def _clear_highlight(self, keep_keyword=False):
        """清除所有高亮"""
        self.browser.setExtraSelections([])
        self.search_matches = []
        self.search_index = -1
        self.next_btn.setEnabled(False)
        self.status_label.setText("")
        if not keep_keyword:
            self.last_keyword = ""

    #字号调整
    def _apply_font_size(self, size):
        """调整字号：通过 QSS 强制覆盖，100% 生效"""
        from app.theme import get_theme_colors
        self.current_font_size = size
        _c = get_theme_colors()

        # 保存滚动位置
        scrollbar = self.browser.verticalScrollBar()
        saved_scroll = scrollbar.value() if scrollbar else 0

        # 通过 QSS 修改 font-size —— 使用主题色
        self.browser.setStyleSheet(f"""
            QTextBrowser {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border']};
                border-radius: 10px;
                color: {_c['fg']};
                padding: 12px;
                selection-background-color: #64B5F6;
                selection-color: white;
                font-family: "Consolas", "Microsoft YaHei", monospace;
                font-size: {size}pt;
            }}
        """)

        # 恢复滚动位置
        if scrollbar:
            scrollbar.setValue(saved_scroll)

        # 重新应用搜索高亮
        if self.search_matches:
            self._highlight_all_matches()

    #复制
    def _copy_all(self):
        from ui.notifications import show_toast
        from app.docs import load_user_guide_text
        clipboard = QApplication.clipboard()
        clipboard.setText(load_user_guide_text())
        show_toast(self, "使用指南已复制到剪贴板", "success")
