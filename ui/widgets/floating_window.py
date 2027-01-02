# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""悬浮窗"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QPushButton, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QVBoxLayout,
)
from PyQt6.QtWidgets import QMenu
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import (Qt, QTimer)

class FloatingWindow(QWidget):
    """可拖动的图标悬浮窗，双击恢复主窗口，右键菜单含排行榜"""
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(48, 48)

        # 获取主窗口图标并缩放
        icon = main_window.windowIcon()
        if not icon.isNull():
            pixmap = icon.pixmap(48, 48)
        else:
            pixmap = QPixmap(48, 48)
            pixmap.fill(Qt.GlobalColor.transparent)

        self.icon_label = QLabel(self)
        self.icon_label.setPixmap(pixmap)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.icon_label)

        self.setToolTip("PickOS 运行中 (双击恢复)")

        # 默认放在屏幕右下角
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - self.width() - 30,
                  screen.height() - self.height() - 50)

        self.drag_pos = None
        self._ranking_dialog = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_pos is not None:
            delta = event.globalPosition().toPoint() - self.drag_pos
            self.move(self.pos() + delta)
            self.drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.drag_pos = None

    def mouseDoubleClickEvent(self, event):
        from ui.widgets.particles import _spawn_close_particles
        if event.button() == Qt.MouseButton.LeftButton:
            try:
                _spawn_close_particles(self)
            except Exception as e:
                print(f"悬浮窗粒子异常: {e}")

            self.hide()
            QTimer.singleShot(0, self.main_window.show_window)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setPalette(QApplication.style().standardPalette())
        show_action = menu.addAction("显示主窗口")
        show_action.triggered.connect(self.main_window.show_window)

        # 查看积分排行榜
        rank_action = menu.addAction("📊 查看积分排行榜")
        rank_action.triggered.connect(self.show_ranking_dialog)

        menu.addSeparator()
        quit_action = menu.addAction("退出")
        quit_action.triggered.connect(self.main_window.quit_app)
        menu.exec(event.globalPos())

    def show_ranking_dialog(self):
        """弹出积分排行榜"""
        from ui.widgets.scrolling_header import install_scrolling_header
        from core.scores import calc_total_score
        from ui.styles import DIALOG_STYLE
       
        self.hide()

        
        old = getattr(self, "_ranking_dialog", None)
        if old is not None:
            try:
                if old.isVisible():
                    old.raise_()
                    old.activateWindow()
                    return
            except RuntimeError:
                pass
            self._ranking_dialog = None

        dialog = None
        try:
            stu_df = self.main_window.stu_df
            if stu_df is None or stu_df.empty:
                QMessageBox.information(None, "提示", "请先加载学生名单")
                return

            result, err = calc_total_score(stu_df, month=None)
            if result is None or result.empty:
                QMessageBox.information(None, "提示", "暂无积分数据" if not err else err)
                return

            df_display = result[["排名", "学号", "姓名"]].copy()

            dialog = QDialog(None)
            dialog.setWindowTitle("📊 积分排行榜")
           
            dialog.setWindowFlags(
                Qt.WindowType.Dialog
                | Qt.WindowType.WindowStaysOnTopHint
                | Qt.WindowType.WindowTitleHint
                | Qt.WindowType.WindowCloseButtonHint
            )
            dialog.setStyleSheet(DIALOG_STYLE)
            dialog.resize(215, 420)

            table = QTableWidget()
            install_scrolling_header(table)
            table.setColumnCount(3)
            table.setHorizontalHeaderLabels(["排名", "学号", "姓名"])
            table.setRowCount(len(df_display))
            for i, row in df_display.iterrows():
                table.setItem(i, 0, QTableWidgetItem(str(row["排名"])))
                table.setItem(i, 1, QTableWidgetItem(str(row["学号"])))
                table.setItem(i, 2, QTableWidgetItem(str(row["姓名"])))
                for j in range(3):
                    table.item(i, j).setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            header = table.horizontalHeader()
            header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            header.setStretchLastSection(False)
            table.setColumnWidth(0, 60)
            table.setColumnWidth(1, 80)
            table.setColumnWidth(2, 120)

            table.verticalHeader().setVisible(False)
            table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            table.setAlternatingRowColors(True)

            layout = QVBoxLayout(dialog)
            layout.setContentsMargins(15, 15, 15, 15)
            layout.addWidget(table)

            close_btn = QPushButton("关闭")
            close_btn.setFixedWidth(100)
            close_btn.clicked.connect(dialog.close)
            layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

            # 居中显示
            screen = QApplication.primaryScreen().availableGeometry()
            dialog.move(screen.center() - dialog.rect().center())

           
            dialog.finished.connect(lambda _=0: self._restore_floating_window_after_dialog())
            dialog.destroyed.connect(lambda _=0: self._restore_floating_window_after_dialog())

          
            self._ranking_dialog = dialog

          
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()
            return   

        except Exception as e:
            print(f"[排行榜] 打开失败：{e}")

        
        if dialog is not None:
            try:
                dialog.deleteLater()
            except Exception:
                pass
        QTimer.singleShot(0, self._restore_floating_window_after_dialog)

    def _restore_floating_window_after_dialog(self):
        """排行榜关闭后恢复悬浮窗"""
        try:
            mw = self.main_window
            if mw is None:
                return
            
            if mw.isVisible() and not mw.isMinimized():
                return
            self.show()
            self.raise_()
            self.activateWindow()
        except Exception as e:
            print(f"恢复悬浮窗失败：{e}")

    def closeEvent(self, event):
       
        self.hide()
        event.ignore()
