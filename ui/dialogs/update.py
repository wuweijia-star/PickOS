# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""更新详情与更新进度对话框"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QMessageBox,
    QDialog, QVBoxLayout, QHBoxLayout,
    QProgressBar, QTextBrowser,
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget,QMessageBox,
    QDialog, QProgressBar
)
from PyQt6.QtCore import (Qt, QTimer, pyqtSignal)
import threading

class _NeuUpdateWindow(QWidget):
    """1280x720 新拟物全屏更新窗口"""
    progress_sig = pyqtSignal(int)
    status_sig   = pyqtSignal(str)
    title_sig    = pyqtSignal(str)
    ready_sig    = pyqtSignal()   
    failed_sig   = pyqtSignal()   

    def __init__(self, version, changelog, download_url):
        super().__init__(None)
        self.setFixedSize(1280, 720)
        self.setWindowTitle("PickOS 更新程序")
        self.setObjectName("neuUpdateWindow")
        self.setStyleSheet("#neuUpdateWindow{background-color:#e0e5ec;}")

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.center() - self.rect().center())

        self.version = version
        self.changelog = changelog
        self.download_url = download_url
        self.installer_path = None

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(100, 60, 100, 60)
        self.main_layout.setSpacing(40)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.build_ui()

    def build_ui(self):
        # 标题
        from ui.widgets.neu import _NeuButton
        self.title_label = QLabel(f"发现新版本：{self.version}")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(
            "color:#5a6b8c;font-size:36pt;font-weight:700;background:transparent;"
        )
        self.main_layout.addWidget(self.title_label)

        # 内容堆叠
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background:transparent;")

        #  日志视图
        self.log_view = QWidget()
        log_layout = QVBoxLayout(self.log_view)
        log_layout.setContentsMargins(0, 0, 0, 0)

        self.log_browser = QTextBrowser()
        self.log_browser.setMarkdown(
            f"### 更新日志\n\n{self.changelog}\n\n---\n"
            f"**提示**：更新将保留您所有的数据 (`user` 文件夹)，请放心下载。"
        )
        self.log_browser.setStyleSheet("""
            QTextBrowser {
                background-color: #e0e5ec;
                border-top: 4px solid #ffffff;
                border-left: 4px solid #ffffff;
                border-bottom: 4px solid #a3b1c6;
                border-right: 4px solid #a3b1c6;
                border-radius: 16px;
                color: #5a6b8c;
                font-family: "Microsoft YaHei";
                font-size: 15px;
                padding: 20px;
                selection-background-color: #b7c4d8;
            }
            QScrollBar:vertical { width: 10px; background: transparent; margin: 0; }
            QScrollBar::handle:vertical { background: #a3b1c6; border-radius: 5px; min-height: 30px; }
            QScrollBar::handle:vertical:hover { background: #8a9bb5; }
            QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
        """)
        self.log_browser.setFixedSize(960, 300)
        log_layout.addWidget(self.log_browser, alignment=Qt.AlignmentFlag.AlignCenter)
        self.content_stack.addWidget(self.log_view)

        # 进度视图
        self.progress_view = QWidget()
        prog_layout = QVBoxLayout(self.progress_view)
        prog_layout.setContentsMargins(0, 0, 0, 0)
        prog_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prog_layout.setSpacing(30)

        self.percent_label = QLabel("0%")
        self.percent_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.percent_label.setStyleSheet(
            "color:#5a6b8c;font-size:96pt;font-weight:900;background:transparent;"
        )

        self.status_label = QLabel("正在准备下载...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet(
            "color:#8a9bb5;font-size:22pt;font-weight:500;background:transparent;"
        )

        prog_layout.addWidget(self.percent_label)
        prog_layout.addWidget(self.status_label)
        self.content_stack.addWidget(self.progress_view)

        self.main_layout.addWidget(self.content_stack)

        # 按钮区
        self.btn_container = QWidget()
        self.btn_layout = QHBoxLayout(self.btn_container)
        self.btn_layout.setSpacing(60)
        self.btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.update_btn = _NeuButton("立即更新")
        self.update_btn.setFixedSize(240, 120)
        self.update_btn._radius = 24.0
        self.update_btn._blur = 10
        self.update_btn._distance = 4
        self.update_btn._cache = None
        self.update_btn._font.setPointSize(20)
        self.update_btn.clicked.connect(self.start_update)

        self.cancel_btn = _NeuButton("暂不更新")
        self.cancel_btn.setFixedSize(240, 120)
        self.cancel_btn._radius = 24.0
        self.cancel_btn._blur = 10
        self.cancel_btn._distance = 4
        self.cancel_btn._cache = None
        self.cancel_btn._font.setPointSize(20)
        self.cancel_btn.clicked.connect(self.close)

        self.btn_layout.addWidget(self.update_btn)
        self.btn_layout.addWidget(self.cancel_btn)

        self.main_layout.addWidget(self.btn_container)

        #信号在主线程接收
        self.progress_sig.connect(self._set_percent)
        self.status_sig.connect(self.status_label.setText)
        self.title_sig.connect(self.title_label.setText)
        self.ready_sig.connect(self._on_download_ready)
        self.failed_sig.connect(self._on_download_failed)

    # 主线程槽
    def _set_percent(self, p):
        self.percent_label.setText(f"{p}%")

    def _on_download_ready(self):
        """下载完成（主线程）：0.8 秒后启动安装程序"""
        QTimer.singleShot(800, self._apply_update)

    def _on_download_failed(self):
        """下载失败（主线程）：3 秒后关闭"""
        QTimer.singleShot(3000, self.close)

    # 子线程
    def start_update(self):
        from app.updater import UpdateManager
        from ui.styles import DIALOG_STYLE
        percent, plugged, has_batt = UpdateManager.get_battery_info()
        if has_batt and not plugged and percent is not None and percent < 30:
            msg = QMessageBox(self)
            msg.setWindowTitle("电量不足")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(
                f"当前电量仅 {percent}%，且未连接电源。\n\n"
                f"更新过程中若电量耗尽，可能导致更新中断或系统异常。\n"
                f"建议接通电源后再更新。"
            )
            msg.setInformativeText("是否仍要继续更新？")
            msg.setStandardButtons(
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            msg.setDefaultButton(QMessageBox.StandardButton.No)
            msg.setStyleSheet(DIALOG_STYLE)
            msg.setWindowModality(Qt.WindowModality.ApplicationModal)
            msg.raise_()
            msg.activateWindow()
            if msg.exec() != QMessageBox.StandardButton.Yes:
                print("[更新] 用户因电量不足取消更新")
                return

        
        self.btn_container.setVisible(False)
        self.content_stack.setCurrentWidget(self.progress_view)
        self.title_label.setText("正在更新 PickOS")
        threading.Thread(target=self._download_thread, daemon=True).start()

    def _download_thread(self):
        from app.updater import UpdateManager
        from app.constants import CURRENT_VERSION
        is_zip = self.download_url.lower().split("?")[0].endswith(".zip")
        self.status_sig.emit("正在下载更新压缩包..." if is_zip else "正在下载安装包...")

        def cb(p):
            self.progress_sig.emit(p)

        if is_zip:
            self.installer_path = UpdateManager.download_zip_installer(self.download_url, cb)
        else:
            self.installer_path = UpdateManager.download_installer(self.download_url, cb)

        if not self.installer_path:
            self.status_sig.emit("下载失败，请检查网络连接或稍后重试。")
            self.failed_sig.emit()
            return

        self.status_sig.emit("下载完成，正在备份当前版本...")
        self.progress_sig.emit(0)   

        backup_dir = UpdateManager.backup_current_version(
            lambda p: self.progress_sig.emit(p)
        )
        if not backup_dir:
            self.status_sig.emit("备份失败，为安全起见已取消更新。")
            self.failed_sig.emit()
            return

        #
        if not UpdateManager.write_update_state(
            "installing",
            from_version=CURRENT_VERSION,
            target_version=self.version,
            backup_dir=backup_dir,
        ):
            self.status_sig.emit("状态写入失败，已取消更新。")
            self.failed_sig.emit()
            return

        #生成回滚脚本
        UpdateManager.create_rollback_script()

        self.progress_sig.emit(100)
        self.status_sig.emit("备份完成，即将启动安装程序...")
        self.title_sig.emit("更新准备就绪")
        self.ready_sig.emit()

    def _apply_update(self):
        from app.updater import UpdateManager
        if self.installer_path:
            UpdateManager.run_installer_and_exit(self.installer_path)
class UpdateDialog(QDialog):
    def __init__(self, parent, version, changelog, url):
        from ui.styles import DIALOG_STYLE
        super().__init__(parent)
        self.setWindowTitle("发现新版本")
        self.resize(500, 450)
        self.setStyleSheet(DIALOG_STYLE)
        self.url = url
        self.bat_path = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel(f"✨ 发现新版本：{version}")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #64B5F6;")
        layout.addWidget(title)

        layout.addWidget(QLabel("更新日志："))
        log_browser = QTextBrowser()
        log_browser.setMarkdown(changelog)
        log_browser.setStyleSheet("background: #1A1A24; border: 1px solid #3A3A4A; border-radius: 8px; padding: 10px;")
        layout.addWidget(log_browser)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #A0A0B0;")
        layout.addWidget(self.status_label)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.update_btn = QPushButton("🚀 立即更新")
        self.update_btn.clicked.connect(self.start_download)
        self.cancel_btn = QPushButton("暂不更新")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def start_download(self):
        self.update_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.status_label.setText("正在下载更新包...")

        def download_thread():
            from app.updater import UpdateManager
            def update_progress(p):
                self.progress_bar.setValue(p)

            self.bat_path = UpdateManager.download_and_apply(self.url, update_progress)
            
            if self.bat_path:
                self.status_label.setText("下载完成，准备安装...")
                QTimer.singleShot(500, self.apply_update)
            else:
                QMessageBox.critical(self, "错误", "下载或解压失败，请检查网络。")
                self.reject()

        threading.Thread(target=download_thread, daemon=True).start()

    def apply_update(self):
        from app.updater import UpdateManager
        if self.bat_path:
            UpdateManager.restart_and_apply(self.bat_path)
