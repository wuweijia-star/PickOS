# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""法律文档（用户协议/隐私政策/开源许可）对话框"""
from PyQt6.QtWidgets import (
    QApplication, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QDialog, QVBoxLayout, QHBoxLayout,
    QTextBrowser,
)
from PyQt6.QtCore import (pyqtSignal)


# 关于页面

# 用户协议 / 隐私政策 / 开源许可的文件名清单见文件头部的 EULA_DOC_NAMES、PRIVACY_DOC_NAMES、LICENSE_DOC_NAMES
# 用户协议 / 隐私政策 / 开源许可 全部从根目录 system 文件夹读取
# 在线地址、镜像竞速、~/.pickos/legal_cache 缓存这套联网加载逻辑已整体删除

#法律文档对话框
class LegalDocumentDialog(QDialog):
    """展示 system 文件夹里的法律文档（用户协议 / 隐私政策 / 开源许可）"""

    _content_loaded = pyqtSignal(str)

    def __init__(self, parent, title, file_names):
        from app.docs import load_system_doc
        from app.theme import get_theme_colors
        from app.constants import SYSTEM_DIR_NAME
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        _c = get_theme_colors()
        self.setWindowTitle(title)
        self.resize(950, 720)
        self.setStyleSheet(DIALOG_STYLE)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        self._current_content = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {_c['fg']};")
        header.addWidget(title_label)
        header.addStretch()
        layout.addLayout(header)

        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setStyleSheet(f"""
            QTextBrowser {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border']};
                border-radius: 10px;
                color: {_c['fg']};
                padding: 16px;
                font-family: "Microsoft YaHei", "Consolas", monospace;
                font-size: 14px;
                selection-background-color: #64B5F6;
                selection-color: white;
            }}
        """)
        self.browser.setPlainText("正在从 " + SYSTEM_DIR_NAME + " 文件夹加载...")
        layout.addWidget(self.browser)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._content_loaded.connect(self._on_loaded)

        # 只读 system 文件夹，读不到就把应放置的文件名显示出来
        text = load_system_doc(*file_names)
        if not text:
            text = (
                "未在 " + SYSTEM_DIR_NAME + " 文件夹中找到该文档\n\n"
                "请把文档放到程序根目录下的 " + SYSTEM_DIR_NAME + " 文件夹，可用文件名：\n"
                + "、".join(SYSTEM_DIR_NAME + "/" + n for n in file_names)
            )
        self._content_loaded.emit(text)

    def _on_loaded(self, content):
        """主线程槽函数"""
        if content == self._current_content:
            return
        self._current_content = content
        try:
            self.browser.setMarkdown(content)
        except Exception:
            self.browser.setPlainText(content)
        try:
            self.browser.verticalScrollBar().setValue(0)
        except Exception:
            pass
