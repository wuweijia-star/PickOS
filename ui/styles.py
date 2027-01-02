# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""全局 QSS 样式表"""

DIALOG_STYLE = """
    QDialog {
        background: #16161E;
        border-radius: 18px;
    }
    QWidget {
        font-family: "Inter", "Segoe UI", "Microsoft YaHei", sans-serif;
        font-size: 15px;
        color: #E0E0E0;
    }
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
        border-radius: 8px;
        padding: 8px 12px;
        border: 1px solid #3A3A4A;
        background: #1A1A24;
        color: #F0F0F0;
        selection-background-color: #64B5F6;
    }
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
        border: 2px solid #64B5F6;
        background: #1E1E2A;
    }
    QComboBox::drop-down {
        border: none;
        width: 24px;
    }
    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #A0A0B0;
        margin-right: 6px;
    }
    QComboBox QAbstractItemView {
        border-radius: 8px;
        background: #1E1E2A;
        border: 1px solid #3A3A4A;
        padding: 4px;
    }
    QComboBox QAbstractItemView::item {
        padding: 6px 10px;
        border-radius: 4px;
        color: #E0E0E0;
    }
    QComboBox QAbstractItemView::item:selected {
        background: #64B5F6;
        color: white;
    }
    QPushButton {
        border-radius: 10px;
        padding: 8px 20px;
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
        color: white;
        font-weight: 600;
        border: 1px solid rgba(100, 181, 246, 0.3);
        font-size: 15px;
    }
    QPushButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
        border-color: #64B5F6;
    }
    QPushButton:pressed {
        background: #1E88E5;
    }
    QPushButton:disabled {
        background: #555555;
        color: #888888;
        border-color: #555555;
    }
    QTableWidget {
        background: #16161E;
        alternate-background-color: #1E1E2A;
        gridline-color: #2A2A3A;
        border-radius: 12px;
        border: 1px solid #2A2A3A;
        selection-background-color: #64B5F6;
        selection-color: white;
        font-size: 14px;
    }
    QTableWidget::item {
        padding: 8px;
        color: #E0E0E0;
        border: none;
        background: transparent;  /* 关键：使item背景透明，显示表格背景 */
    }
    QTableWidget::item:selected {
        background: #64B5F6;
        color: white;
    }
    QTableWidget::item:hover {
        background: #2A2A3A;
    }
    QTableCornerButton::section {
        background: #1E1E2A;
        border: none;
    }
    QHeaderView::section {
        background: #1E1E2A;
        padding: 8px;
        border: none;
        font-weight: 600;
        color: #C0C0D0;
        border-bottom: 2px solid #2A2A3A;
        font-size: 14px;
    }
    QLabel {
        color: #E0E0E0;
    }
    QGroupBox {
        border: 1px solid #3A3A4A;
        border-radius: 12px;
        margin-top: 16px;
        padding-top: 12px;
        font-weight: 600;
        color: #D0D0E0;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 12px;
        padding: 0 8px;
        color: #C0C0D0;
        background: transparent;
    }
    QRadioButton, QCheckBox {
        color: #E0E0E0;
        spacing: 8px;
    }
    QRadioButton::indicator, QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 2px solid #5A5A6A;
        background: #1A1A24;
    }
    QRadioButton::indicator:checked, QCheckBox::indicator:checked {
        background: #64B5F6;
        border-color: #64B5F6;
    }
    QScrollBar:vertical {
        width: 6px;
        background: transparent;
        margin: 0px;
    }
    QScrollBar::handle:vertical {
        background: #4A4A5A;
        border-radius: 4px;
        min-height: 30px;
    }
    QScrollBar::handle:vertical:hover {
        background: #6A6A7A;
    }
    QScrollBar::add-line, QScrollBar::sub-line {
        height: 0px;
    }
"""
