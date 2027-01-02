# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""主窗口装配、导航、托盘、快捷键与全局事件"""
from qfluentwidgets import (
    FluentWindow, NavigationItemPosition, FluentIcon,
    setTheme, setThemeColor
)
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QFileDialog, QMessageBox,
    QVBoxLayout, QHBoxLayout,
    QInputDialog,
)
from PyQt6.QtCore import (Qt, QTimer, QPoint, QPropertyAnimation, QVariantAnimation,
                          QEasingCurve, QEventLoop, pyqtSignal)
from PyQt6.QtGui import (QFont, QIcon)
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from datetime import datetime
import math
import os
import pandas as pd
from PyQt6.QtCore import pyqtSlot
import random
import shutil
import subprocess
import sys
import threading
import time


# 主窗口应用全局样式 顶部时钟 
class MainWindow(FluentWindow):
    # 静默更新
    _silent_update_signal = pyqtSignal(str, str, str)

    def __init__(self):
        from core.experience import reset_daily_experience_if_needed
        from app.config import read_template_config
        from core.scores import init_score_file
        from app.theme import _replace_theme_colors, get_qfluent_theme
        from ui.widgets.table_cleaner import TableSelectionCleaner
        from ui.pages.settings import SettingsInterface
        from ui.pages.scores import ScoreInterface
        from ui.pages.ranking import RankingInterface
        from ui.widgets.particles import ParticleEventFilter
        from ui.pages.lists import ListManagerInterface
        from ui.pages.input import InputInterface
        from ui.pages.home import HomeInterface
        from ui.pages.export import ExportInterface
        from core.backup import BackupManager
        from app.constants import BACKUP_DIR, CLASS_LIST_FILE, SYSTEM_NAME
        from ui.pages.about import AboutInterface
        super().__init__()
        # 根据用户主题配置设置主题 
        setTheme(get_qfluent_theme(), save=True)
        setThemeColor("#64B5F6")
    
        self.setWindowTitle(SYSTEM_NAME)
        self.resize(1280, 720)

        

        # 数据成员
        self.stu_df = None
        self.id_to_name = {}
        self.current_file = CLASS_LIST_FILE
        self.template_path = read_template_config()
        self.start_time = time.time()
        self.backup_mgr = BackupManager(backup_dir=BACKUP_DIR)
        self.input_frame = None

        init_score_file()
        if os.path.exists(CLASS_LIST_FILE):
            self.load_student_data(CLASS_LIST_FILE)

        # 创建页面
  
        self.inputInterface = InputInterface(self)
        self.rankingInterface = RankingInterface(self)
        self.exportInterface = ExportInterface(self)
        self.settingsInterface = SettingsInterface(self)
        self.settingsInterface.setObjectName("settingsInterface")
        self.aboutInterface = AboutInterface(self)
        self.listManagerInterface = ListManagerInterface(self)
        self.scoreInterface = ScoreInterface(self)
        # 最后创建首页
        self.homeInterface = HomeInterface(self)

        self.addSubInterface(self.homeInterface, FluentIcon.HOME, "首页", NavigationItemPosition.TOP)
        self.addSubInterface(self.inputInterface, FluentIcon.EDIT, "录入", NavigationItemPosition.TOP)
        self.addSubInterface(self.rankingInterface, FluentIcon.ROBOT, "排行", NavigationItemPosition.TOP)
        self.addSubInterface(self.scoreInterface, FluentIcon.LIBRARY, "成绩", NavigationItemPosition.TOP)
        self.addSubInterface(self.listManagerInterface, FluentIcon.PEOPLE, "名单", NavigationItemPosition.TOP)
        self.addSubInterface(self.exportInterface, FluentIcon.SHARE, "导出", NavigationItemPosition.TOP)
        self.addSubInterface(self.settingsInterface, FluentIcon.SETTING, "设置", NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.aboutInterface, FluentIcon.INFO, "关于", NavigationItemPosition.BOTTOM)

        

        # 应用现代化样式表（增强版）
        self.setStyleSheet(_replace_theme_colors("""
            QWidget {
                font-family: "Inter", "Segoe UI", "Microsoft YaHei", sans-serif;
                font-size: 17px;
            }
            QPushButton, PrimaryPushButton {
                border-radius: 12px;
                padding: 12px 32px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #64B5F6, stop:1 #42A5F5);
                color: white;
                font-weight: 600;
                border: 1px solid rgba(100, 181, 246, 0.3);
                font-size: 19px;
            }
            QPushButton:hover, PrimaryPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #42A5F5, stop:1 #1E88E5);
                border-color: #64B5F6;
            }
            QPushButton:pressed, PrimaryPushButton:pressed {
                background: #1E88E5;
                border-color: #1E88E5;
            }
            QPushButton:disabled, PrimaryPushButton:disabled {
                background: #555555;
                color: #888888;
                border-color: #555555;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                border-radius: 10px;
                padding: 10px 14px;
                border: 1px solid #3A3A4A;
                background: #1A1A24;
                color: #F0F0F0;
                font-size: 17px;
                selection-background-color: #64B5F6;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #64B5F6;
                background: #1E1E2A;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #A0A0B0;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                border-radius: 10px;
                background: #1E1E2A;
                border: 1px solid #3A3A4A;
                padding: 4px;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                color: #E0E0E0;
                font-size: 16px;
            }
            QComboBox QAbstractItemView::item:selected {
                background: #64B5F6;
                color: white;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #3A3A4A;
            }
            QCheckBox {
                spacing: 10px;
                font-size: 17px;
                color: #E0E0E0;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 6px;
                border: 2px solid #5A5A6A;
                background: #1A1A24;
            }
            QCheckBox::indicator:checked {
                background: #64B5F6;
                border-color: #64B5F6;
                image: url(:/qfluentwidgets/images/check_white.svg);
            }
            QCheckBox::indicator:hover {
                border-color: #64B5F6;
            }
            QRadioButton {
                spacing: 10px;
                font-size: 17px;
                color: #E0E0E0;
            }
            QRadioButton::indicator {
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid #5A5A6A;
                background: #1A1A24;
            }
            QRadioButton::indicator:checked {
                background: #64B5F6;
                border-color: #64B5F6;
            }
            QRadioButton::indicator:hover {
                border-color: #64B5F6;
            }
            QTableWidget {
                gridline-color: #2A2A3A;
                background: #16161E;
                alternate-background-color: #1E1E2A;
                border-radius: 14px;
                border: 1px solid #2A2A3A;
                selection-background-color: #64B5F6;
                selection-color: white;
                font-size: 16px;
            }
            QTableWidget::item {
                padding: 10px;
                color: #E0E0E0;
                border: none;
            }
            QTableWidget::item:selected {
                background: #64B5F6;
                color: white;
            }
            QTableWidget::item:hover {
                background: #2A2A3A;
            }

           
            QHeaderView::section {
                background: #1E1E2A;
                padding: 10px;
                border: none;
                font-weight: 600;
                color: #C0C0D0;
                border-bottom: 2px solid #2A2A3A;
                font-size: 16px;
            }
            QHeaderView::section:checked {
                background: #64B5F6;
                color: white;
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
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                height: 6px;
                background: transparent;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background: #4A4A5A;
                border-radius: 4px;
                min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #6A6A7A;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }
            QGroupBox {
                border: 1px solid #3A3A4A;
                border-radius: 14px;
                margin-top: 18px;
                padding-top: 14px;
                font-weight: 600;
                color: #D0D0E0;
                font-size: 17px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 10px;
                color: #C0C0D0;
                background: transparent;
            }
            QLabel {
                color: #E0E0E0;
            }
            QTabWidget::pane {
                border: 1px solid #3A3A4A;
                border-radius: 14px;
                background: #16161E;
            }
            QTabBar::tab {
                background: #1E1E2A;
                padding: 10px 20px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                margin-right: 4px;
                color: #A0A0B0;
                font-weight: 500;
                font-size: 16px;
            }
            QTabBar::tab:selected {
                background: #2A2A3A;
                color: white;
                border-bottom: 3px solid #64B5F6;
            }
            QTabBar::tab:hover {
                background: #2A2A3A;
            }
            CardWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #2A2A3A, stop:1 #1E1E2A);
                border-radius: 18px;
                border: 1px solid #3A3A4A;
            }
            CardWidget:hover {
                border: 2px solid #64B5F6;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #353545, stop:1 #252535);
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QFrame {
                border: none;
            }
        """))

        # 窗口居中
        screen_geo = QApplication.primaryScreen().availableGeometry()
        self.move((screen_geo.width() - self.width()) // 2,
                (screen_geo.height() - self.height()) // 2)

        # 添加顶部实时时钟
        self._init_time_label()
        self._init_level_label()

        self._set_window_icon()
        reset_daily_experience_if_needed()
        self._init_online_timer()

        self.update_title_with_level()
        QApplication.instance().main_window = self
     
        self.create_tray_icon()
        self.floating_window = None   # 悬浮窗实例

        # 点击表格外自动清除
        self.table_selection_cleaner = TableSelectionCleaner(self)
        app_instance = QApplication.instance()
        if app_instance is not None:
            app_instance.installEventFilter(self.table_selection_cleaner)
        self.table_selection_cleaner.register(getattr(self.rankingInterface, "table", None))
        self.table_selection_cleaner.register(getattr(self.scoreInterface, "table", None))
        self.table_selection_cleaner.register(getattr(self.listManagerInterface, "table", None))

        # 主窗口构造完毕就粒子效果
        ParticleEventFilter._app_ready = True

        # 连接静默更新信号到主线程槽
        self._silent_update_signal.connect(self._on_silent_update_found)

    def check_pending_update_state(self):
        """启动时检查上次更新是否完成，未完成则提示回滚"""
        from app.updater import UpdateManager
        from app.constants import CURRENT_VERSION
        state = UpdateManager.read_update_state()
        if not state:
            return

        status = state.get("status")
        from_ver = state.get("from_version")
        target_ver = state.get("target_version")

        if status == "installing":
            if CURRENT_VERSION == target_ver:
    
                print(f"[更新] 升级成功：{from_ver} -> {target_ver}")
                UpdateManager.write_update_state(
                    "success", from_ver, target_ver, state.get("backup_dir")
                )
            elif CURRENT_VERSION == from_ver:
               
                print(f"[更新] 更新未完成，当前仍是旧版本 {from_ver}")
                UpdateManager.write_update_state(
                    "failed", from_ver, target_ver, state.get("backup_dir")
                )
                QTimer.singleShot(1000, lambda: self._show_update_failed_dialog(state))
            else:
               
                UpdateManager.clear_update_state()
        elif status in ("success", "failed", "rolled_back"):
         
            UpdateManager.clear_update_state()

    def _show_update_failed_dialog(self, state):
        from ui.notifications import show_toast
        from app.updater import UpdateManager
        from ui.styles import DIALOG_STYLE
        try:
            msg = QMessageBox(self)
            msg.setWindowTitle("更新未完成")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(
                "检测到上次更新未完成。\n\n"
                "当前运行的是旧版本，可能是安装过程被中断（断电/强制关机）。\n"
                "如果程序运行异常，建议回滚到更新前的版本。"
            )
            msg.setInformativeText("选择“回滚”将用原位置旁边的备份直接覆盖当前文件并重启。")
            rollback_btn = msg.addButton("回滚到上一版本", QMessageBox.ButtonRole.AcceptRole)
            keep_btn = msg.addButton("继续使用当前版本", QMessageBox.ButtonRole.RejectRole)
            msg.setDefaultButton(keep_btn)
            msg.setStyleSheet(DIALOG_STYLE)
            msg.setWindowModality(Qt.WindowModality.ApplicationModal)
            msg.exec()

            if msg.clickedButton() == rollback_btn:
                bat = os.path.join(UpdateManager._get_app_dir(), "回滚到上一版本.bat")
                if os.path.exists(bat):
                    subprocess.Popen(["cmd.exe", "/c", bat], creationflags=0x08000000)
                    QApplication.instance().quit()
                else:
                    show_toast(self, "未找到回滚脚本，请手动从备份目录恢复", "error", duration=6000)
        except Exception as e:
            print(f"[更新] 回滚提示失败：{e}")

        #导航栏切换动画
    def switchTo(self, interface, *args, **kwargs):
        """重写 switchTo：切换后播放导航图标弹动，设置额外齿轮旋转"""
        super().switchTo(interface, *args, **kwargs)
        try:
            route_key = interface.objectName()
        except Exception:
            return
        # 等布局稳定后再取图标的全局位置
        QTimer.singleShot(30, lambda k=route_key: self._animate_nav_icon(k))

    def _animate_nav_icon(self, routeKey):
        from app.config import load_config
        if not routeKey:
            return
        try:
            if not load_config().get("enable_nav_animation", True):
                return
        except Exception:
            pass

        btn = self._find_nav_button(routeKey)
        if btn is None:
            return

        icon_label = getattr(btn, "iconLabel", None)
        if icon_label is None or icon_label.width() <= 0:
            return

        is_settings = (
            hasattr(self, "settingsInterface")
            and routeKey == self.settingsInterface.objectName()
        )
        self._play_nav_icon_animation(icon_label, spin=is_settings)

    def _find_nav_button(self, routeKey):
        """在 qfluentwidgets 的导航面板中按 routeKey 查找按钮，兼容多种版本"""
        try:
            panel = getattr(self.navigationInterface, "panel", None)
            if panel is None:
                return None

      
            items = getattr(panel, "items", None)
            if isinstance(items, dict):
                btn = items.get(routeKey)
                if btn is not None:
                    return btn

   
            inner = None
            try:
                inner = panel.widget()
            except Exception:
                inner = None
            if inner is not None:
                from qfluentwidgets import NavigationWidget  # 延迟导入，兼容不同版本
                for w in inner.findChildren(NavigationWidget):
                    if getattr(w, "objectName", lambda: "")() == routeKey:
                        return w
        
                for w in inner.findChildren(NavigationWidget):
                    if getattr(w, "routeKey", None) == routeKey:
                        return w

      
            try:
                from qfluentwidgets import NavigationWidget
                for w in panel.findChildren(NavigationWidget):
                    if getattr(w, "routeKey", None) == routeKey:
                        return w
            except Exception:
                pass
        except Exception as e:
            print(f"查找导航按钮异常: {e}")
        return None

    def _get_icon_pixmap(self, icon_label):
        """尽量从 IconWidget 中拿到高质量 pixmap"""
        try:
            icon = getattr(icon_label, "icon", None)
            if icon is None:
                return None

            # FluentIcon / FluentIconBase
            if hasattr(icon, "icon") and callable(icon.icon):
                qicon = icon.icon()
                if qicon is not None and not qicon.isNull():
                    return qicon.pixmap(128, 128)

            # 普通 QIcon
            if hasattr(icon, "pixmap"):
                pm = icon.pixmap(128, 128)
                if pm is not None and not pm.isNull():
                    return pm
        except Exception:
            pass
        return None

    def _play_nav_icon_animation(self, icon_label, spin=False):
        """在图标上覆盖一层临时浮层，播放"""
        from ui.widgets.nav_icon_overlay import _NavIconOverlay
        try:
            pixmap = self._get_icon_pixmap(icon_label)
            if pixmap is None or pixmap.isNull():
                return

            global_tl = icon_label.mapToGlobal(QPoint(0, 0))
            center = QPoint(
                global_tl.x() + icon_label.width() // 2,
                global_tl.y() + icon_label.height() // 2,
            )
         
            base_size = max(icon_label.width(), icon_label.height(), 20)

            overlay = _NavIconOverlay(pixmap, center, base_size)
            overlay.show()
            overlay.raise_()

         
            scale_anim = QVariantAnimation(overlay)
            scale_anim.setDuration(420)
            scale_anim.setStartValue(1.0)
            scale_anim.setKeyValueAt(0.35, 1.40)
            scale_anim.setKeyValueAt(0.70, 0.86)
            scale_anim.setKeyValueAt(1.00, 1.0)
            scale_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            scale_anim.valueChanged.connect(
                lambda v: overlay.set_scale(float(v))
            )

          
            angle_anim = None
            if spin:
                angle_anim = QVariantAnimation(overlay)
                angle_anim.setDuration(700)
                angle_anim.setStartValue(0.0)
                angle_anim.setEndValue(720.0)
                angle_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
                angle_anim.valueChanged.connect(
                    lambda v: overlay.set_angle(float(v))
                )

            def _cleanup():
                try:
                    overlay.close()
                except Exception:
                    pass

            scale_anim.finished.connect(_cleanup)

            # 挂在 overlay 上，防止动画被 GC
            overlay._scale_anim = scale_anim
            overlay._angle_anim = angle_anim

            scale_anim.start()
            if angle_anim is not None:
                angle_anim.start()

        except Exception as e:
            print(f"图标动画异常: {e}")

    def start_post_boot_tasks(self):
        """主窗口真正显示后调用：设备运行经验、首次成就检查、在线检查
        只执行一次，供新手引导完成 / 常规启动两条路径共用
        """
        from core.achievements import check_and_unlock_achievements
        from app.constants import POST_BOOT_READY
        if getattr(self, "_post_boot_started", False):
            return
        self._post_boot_started = True

        # 从现在起允许成就/升级通知弹出
        POST_BOOT_READY["value"] = True

        # 设备运行经验
        try:
            self._check_device_runtime()
        except Exception as e:
            print(f"设备运行经验异常：{e}")

        # 首次成就检查（含 first_launch、walk_* 等）
        QTimer.singleShot(600, check_and_unlock_achievements)

        #  在线经验检查一次
        QTimer.singleShot(1000, self._check_online_experience)

        # 每天首次启动后 5 秒静默检查更新（同一天再开就不查了）
        QTimer.singleShot(5000, self._silent_check_update)

    def _silent_check_update(self):
        """每天只在首次启动时静默查一次，其余时候安静干活，手动查不受限制"""
        from app.config import load_config, save_config
       
        try:
            if not load_config().get("auto_check_update", True):
                print("[静默更新] 已在设置中关闭自动检查，跳过")
                return
        except Exception:
            pass

        # 自动检查一天就打扰服务器一次，当天查过了直接歇着
        # 用户自己手点"检查更新"想查几次都行，不受这条限制
        try:
            _cfg = load_config()
            _today = datetime.now().strftime("%Y-%m-%d")
            if _cfg.get("last_update_check_date", "") == _today:
                print("[静默更新] 今天已经自动查过啦，不再重复检查")
                return
            _cfg["last_update_check_date"] = _today
            save_config(_cfg)
        except Exception as e:
            print(f"[静默更新] 日期标记没写进去，本次照常检查：{e}")

        is_frozen = getattr(sys, "frozen", False)

        def check_thread():
            from app.updater import UpdateManager
            try:
                print("[静默更新] 开始检查")
                has_update, latest_ver, changelog, url = UpdateManager.check_update()
                print(f"[静默更新] 检测结果 has_update={has_update}, latest={latest_ver}, url={url}")
                if has_update and url:
                    # 回主线程
                    self._silent_update_signal.emit(
                        latest_ver or "", changelog or "", url or ""
                    )
                elif not has_update:
                    print("[静默更新] 已是最新版本")
            except Exception as e:
                print(f"[静默更新] 检查失败：{e}")

        threading.Thread(target=check_thread, daemon=True).start()


    @pyqtSlot(str, str, str)
    def _on_silent_update_found(self, latest_ver, changelog, url):
        """主线程收到静默更新结果弹窗询问"""
        from ui.dialogs.update import _NeuUpdateWindow
        from ui.styles import DIALOG_STYLE
        print(f"[静默更新] 主线程收到弹窗请求 v={latest_ver}")
        try:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("发现新版本")
            msg_box.setText(f"检测到新版本 {latest_ver}，是否立即查看并更新？")
            msg_box.setStandardButtons(
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            msg_box.setDefaultButton(QMessageBox.StandardButton.Yes)
            msg_box.setStyleSheet(DIALOG_STYLE)
            # 保证弹出窗口位于主窗口之上
            msg_box.setWindowModality(Qt.WindowModality.ApplicationModal)
            msg_box.raise_()
            msg_box.activateWindow()

            if msg_box.exec() == QMessageBox.StandardButton.Yes:
                self._update_window = _NeuUpdateWindow(latest_ver, changelog, url)
                self._update_window.show()
                self._update_window.raise_()
                self._update_window.activateWindow()
        except Exception as e:
            print(f"[静默更新] 弹窗失败：{e}")
            import traceback
            traceback.print_exc()

    def _check_device_runtime(self):
        """检查设备运行时长经验：根据安装以来的总天数，每过一天加50经验（不占用每日上限）"""
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.experience import DEVICE_RUNTIME_DAILY_EXP, add_experience
        cfg = load_config()
        install_time = cfg.get("install_time", time.time())
        current_days = int((time.time() - install_time) // 86400)
        last_recorded_days = cfg.get("device_total_days_recorded", 0)

        if current_days > last_recorded_days:
            delta_days = current_days - last_recorded_days
            exp_gain = delta_days * DEVICE_RUNTIME_DAILY_EXP
            if exp_gain > 0:
                success, actual, is_level_up = add_experience(
                    exp_gain,
                    "设备运行",
                    check_limit=False,      # 不检查每日上限
                    update_daily=False      # 不计入今日经验
                )
                if success:
                    cfg = load_config()
                    cfg["device_total_days_recorded"] = current_days
                    save_config(cfg)
                    self.update_title_with_level()
                    show_toast(
                        self,
                        f"📱 设备运行 +{actual} 经验（累计运行{current_days}天）",
                        "info",
                        duration=2000
                    )

    def _init_level_label(self):
        """标题旁边塞个Lv.X，让人看一眼就：“呵，长大了”"""
        from app.constants import SYSTEM_NAME
        layout = self.titleBar.layout()
        if layout is None:
            return
        # 查找标题标签
        title_label = None
        for i in range(layout.count()):
            widget = layout.itemAt(i).widget()
            if isinstance(widget, QLabel) and widget.text() == SYSTEM_NAME:
                title_label = widget
                break
        if title_label is None:
            return
        # 创建等级标签
        self.level_label = QLabel("Lv.1", self.titleBar)
        self.level_label.setStyleSheet("""
            color: #64B5F6;
            font-size: 20px;
            font-weight: bold;
            background: transparent;
            padding-left: 6px;
        """)
        self.level_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.level_label.setFixedHeight(30)
        self.level_label.adjustSize()
        # 插入到标题标签后面
        layout.insertWidget(layout.indexOf(title_label) + 1, self.level_label)
        # 更新等级
        self.update_title_with_level()

    

    def update_title_with_level(self):
        # 不传参，让 calculate_level 内部读取 total_experience
        from core.level import calculate_level
        from app.constants import SYSTEM_NAME
        level = calculate_level()
        if hasattr(self, 'level_label'):
            self.level_label.setText(f"Lv.{level}")
            self.level_label.adjustSize()
        self.setWindowTitle(SYSTEM_NAME)

    def _init_online_timer(self):
        """初始化在线计时器（每30秒检查一次）"""
        self.online_timer = QTimer(self)
        self.online_timer.timeout.connect(self._check_online_experience)
        self.online_timer.start(30000)  # 30秒检查一次
        

    def _check_online_experience(self):
        """检查在线计时经验"""
        from app.config import load_config, save_config
        from core.experience import DAILY_LIMIT_ONLINE, ONLINE_EXP_PER_INTERVAL, ONLINE_INTERVAL_SECONDS, add_experience, get_today_date, reset_daily_experience_if_needed
        reset_daily_experience_if_needed()
        cfg = load_config()
        today = get_today_date()
        last_date = cfg.get("last_experience_date", "")
        
        # 日期变更时重置在线秒数
        if last_date != today:
            cfg["online_seconds_today"] = 0
            cfg["last_experience_date"] = today
            save_config(cfg)
        
        # 获取上次更新时间
        last_update = cfg.get("last_online_update", time.time())
        now = time.time()
        elapsed = now - last_update
        
        # 累加在线秒数
        online_seconds = cfg.get("online_seconds_today", 0) + elapsed
        cfg["online_seconds_today"] = online_seconds
        cfg["last_online_update"] = now
        save_config(cfg)
        
        # 检查是否达到2分钟（120秒）的整数倍
        intervals = int(online_seconds // ONLINE_INTERVAL_SECONDS)
        if intervals > 0:
            # 计算应得经验
            exp_gain = intervals * ONLINE_EXP_PER_INTERVAL
            # 检查在线每日上限
            today_online_exp = cfg.get("today_online_exp", 0)
            max_gain = min(exp_gain, DAILY_LIMIT_ONLINE - today_online_exp)
            
            if max_gain > 0:
                # 扣除已使用的秒数
                used_seconds = intervals * ONLINE_INTERVAL_SECONDS
                cfg["online_seconds_today"] = online_seconds - used_seconds
                cfg["today_online_exp"] = today_online_exp + max_gain
                save_config(cfg)
                
                # 添加经验
                success, actual, is_level_up = add_experience(max_gain, "在线计时")
                if success and actual > 0:
                    # 更新窗口标题
                    self.update_title_with_level()


    def _set_window_icon(self):
        """从 system 文件夹读取图标文件并设为窗口图标（任务栏也会显示）"""
        from app.docs import load_system_icon_pixmap
        try:
            pixmap = load_system_icon_pixmap()
            if pixmap is None:
                return  # 没放图标就跳过，不影响启动
            self.setWindowIcon(QIcon(pixmap))
        except Exception as e:
            print(f'图标加载异常：{e}')

        

        
        
    
    def _init_time_label(self):
        """字符拆分：Wed与Jun间距调大，Jun与日期间隙调小"""
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        self.time_container = QWidget(self.titleBar)
        self.time_container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(self.time_container)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        font = QFont("Microsoft YaHei", 18, QFont.Weight.Bold)

        self.char_labels = []
        for i in range(19):
            lbl = QLabel()
            lbl.setFont(font)
            lbl.setStyleSheet(f"""
                color: {_c['fg']};
                background: transparent;
            """)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            if i <= 10:
                if i == 3:
                    lbl.setFixedWidth(18)
                elif i == 7:
                    lbl.setFixedWidth(1)
                else:
                    lbl.setFixedWidth(14)
            else:
                lbl.setFixedWidth(14)
            layout.addWidget(lbl)
            self.char_labels.append(lbl)

        self._animations = []
        self._last_sec = -1
        self.update_time_text()
        self.update_time_label_position()

        self.time_timer = QTimer(self)
        self.time_timer.timeout.connect(self.update_time_text)
        self.time_timer.start(1000)
        self.time_container.raise_()

    def update_time_text(self):
        now = datetime.now()
        time_str = now.strftime("%a %b %d %H:%M:%S")
        for i, ch in enumerate(time_str):
            if i < len(self.char_labels):
                self.char_labels[i].setText(ch)

        self.time_container.adjustSize()
        self.update_time_label_position()

        current_sec = now.second
        if self._last_sec != -1 and self._last_sec != current_sec:
            self._start_character_wave()
        self._last_sec = current_sec

    def _start_character_wave(self):
        """仅时间部分（索引11~18）从右向左波浪缓动"""
        for anim in self._animations:
            anim.stop()
        self._animations.clear()

        start_idx = 11
        end_idx = 18
        step = 40
        total = end_idx - start_idx + 1

        for offset in range(total):
            i = end_idx - offset
            lbl = self.char_labels[i]
            orig_pos = lbl.pos()
            anim = QPropertyAnimation(lbl, b"pos")
            anim.setDuration(150)
            anim.setStartValue(QPoint(orig_pos.x(), orig_pos.y() - 4))
            anim.setEndValue(QPoint(orig_pos.x(), orig_pos.y()))
            anim.setEasingCurve(QEasingCurve.Type.OutQuad)

            delay = offset * step
            QTimer.singleShot(delay, lambda a=anim: self._start_anim(a))
            self._animations.append(anim)

    def _start_anim(self, anim):
        def on_finished():
            if anim in self._animations:
                self._animations.remove(anim)
        anim.finished.connect(on_finished)
        anim.start()

    def update_time_label_position(self):
        """将时钟容器置于标题栏水平居中"""
        if not hasattr(self, 'time_container'):
            return
        titleBar = self.titleBar
        x = (titleBar.width() - self.time_container.width()) // 2
        y = (titleBar.height() - self.time_container.height()) // 2
        self.time_container.move(x, y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_time_label_position()


    def after_boot(self):
        self.show()

    def load_student_data(self, file_path):
        from ui.notifications import show_toast
        from core.students import load_student_list
        df, id_map, msg = load_student_list(file_path)
        if df is not None:
            self.stu_df = df
            self.id_to_name = id_map
            self.current_file = file_path
            self.backup_mgr.save_student_backup(df)
            show_toast(self, msg, "success")
            return True

        backups = self.backup_mgr.get_student_backups()
        if not backups:
            show_toast(self, f" 无法加载名单且无备份：{msg}", "error")
            return False

        latest = os.path.basename(backups[-1])
        reply = QMessageBox.question(self, "恢复备份",
                                     f"名单文件加载失败，是否从最新备份恢复？\n{latest}",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            backup_df = self.backup_mgr.load_student_backup(backups[-1])
            if backup_df is not None:
                id_map = dict(zip(backup_df["学号"], backup_df["姓名"]))
                self.stu_df = backup_df
                self.id_to_name = id_map
                self.current_file = file_path
                show_toast(self, f" 已从备份恢复 {len(backup_df)} 名学生", "success")
                return True
            else:
                show_toast(self, f" 备份文件损坏：{os.path.basename(backups[-1])}", "error")
                return False
        else:
            show_toast(self, " 恢复取消，请手动处理名单文件", "warning")
            return False

    def show_toast(self, msg, type_="info", duration=2000):
        from ui.notifications import show_toast
        show_toast(self, msg, type_, duration)

    def set_input_frame(self, frame):
        self.input_frame = frame

    def refresh_input_reasons(self):
        if self.input_frame:
            self.input_frame.refresh_reasons()

    def refresh_input_shortcut(self):
        if self.input_frame:
            self.input_frame.update_shortcut_config()

    def refresh_ranking(self):
        if hasattr(self, 'rankingInterface'):
            self.rankingInterface.refresh()

    def show_change_file(self):
        from app.constants import CLASS_LIST_FILE
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择名单 Excel 文件", "",
            "Excel 文件 (*.xlsx *.xls);;所有文件 (*)"
        )
        if not file_path:
            return
       
        if not self._save_as_class_list(file_path):
            return
        # 统一从标准文件加载
        if self.load_student_data(CLASS_LIST_FILE):
            self.switchTo(self.homeInterface)

    def _save_as_class_list(self, source_path):
        """读取用户选择的名单 Excel，保存为标准班级名单文件
        （路径：user/data/班级名单.xlsx，存在则覆盖）
        返回 True 表示成功；False 表示失败（已弹出提示）"""
        from ui.notifications import show_toast
        from app.constants import CLASS_LIST_FILE
        try:
            df = pd.read_excel(source_path)   
        except Exception as e:
            show_toast(self, f"读取名单失败：{e}", "error")
            return False
        if "学号" not in df.columns or "姓名" not in df.columns:
            show_toast(self, "文件必须包含'学号'和'姓名'两列", "error")
            return False
        try:
            df_copy = df.copy()
            df_copy["学号"] = df_copy["学号"].astype(str)          
            df_copy = df_copy.drop_duplicates(subset=["学号"]).reset_index(drop=True)
            os.makedirs(os.path.dirname(CLASS_LIST_FILE), exist_ok=True)
            df_copy.to_excel(CLASS_LIST_FILE, index=False, engine="openpyxl")
        except Exception as e:
            show_toast(self, f"保存标准名单失败：{e}", "error")
            return False
        return True

    def reset_scores(self):
        
        from ui.notifications import show_toast
        from app.config import load_config, save_config
        from core.export import export_excel_fallback, export_excel_with_template
        from core.achievements import check_and_unlock_achievements
        from ui.styles import DIALOG_STYLE
        from app.constants import BACKUP_DIR, DATA_CSV
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("⚠️ 确认重置")
        msg_box.setText("确定要重置所有积分记录吗？\n重置前会自动备份当前数据。")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)
        msg_box.setStyleSheet(DIALOG_STYLE)
        
        
        reply = msg_box.exec()
        if reply != QMessageBox.StandardButton.Yes:
            return  # 如果点了 No 或者直接关掉，直接结束函数，不再往下走

        #  用 DIALOG_STYLE
        input_dialog = QInputDialog(self)
        input_dialog.setWindowTitle("确认操作")
        input_dialog.setLabelText("请输入“确认重置”以继续：")
        input_dialog.setTextEchoMode(QLineEdit.EchoMode.Normal)
        input_dialog.setStyleSheet(DIALOG_STYLE)
        ok = input_dialog.exec()
        confirm = input_dialog.textValue()
        if not ok or confirm != "确认重置":
            show_toast(self, " 操作取消", "warning")
            return

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_csv = os.path.join(BACKUP_DIR, f"备份_积分记录_{ts}.csv")
        if os.path.exists(DATA_CSV):
            shutil.copy2(DATA_CSV, backup_csv)
            show_toast(self, f" 数据已备份至 {backup_csv}", "success")
            cfg = load_config()
            cfg["backup_count"] = cfg.get("backup_count", 0) + 1
            save_config(cfg)
            check_and_unlock_achievements()

        # 备份 Excel 文件
        if self.template_path and os.path.exists(self.template_path):
            ok, msg = export_excel_with_template(self.stu_df, self.template_path, month=None, output_name=os.path.join(BACKUP_DIR, f"备份_积分记录_{ts}.xlsx"))
            if not ok:
                show_toast(self, f"⚠️ Excel备份导出失败（不影响重置）：{msg}", "warning")
        else:
            ok, msg = export_excel_fallback(self.stu_df, month=None, output_name=os.path.join(BACKUP_DIR, f"备份_积分记录_{ts}.xlsx"))
            if not ok:
                show_toast(self, f"⚠️ Excel备份导出失败（不影响重置）：{msg}", "warning")

        # 清空积分记录
        try:
            cols = ["学号", "姓名", "日期", "变动类型", "类别", "分数", "赋分总分", "备注"]
            pd.DataFrame(columns=cols).to_csv(DATA_CSV, index=False, encoding="utf-8-sig")
            show_toast(self, f"✅ 积分已重置，备份文件：{backup_csv}", "success")
            # 刷新排行榜页面
            self.refresh_ranking()
        except Exception as e:
            show_toast(self, f"❌ 清空记录失败：{e}", "error")

    def generate_heart_points(self, n, screen_w, screen_h):
        """生成爱心形状的坐标点（屏幕居中）"""
        points = []
        for i in range(n):
            t = i / n * 2 * math.pi
            x = 16 * (math.sin(t) ** 3)
            y = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
            sx = int(screen_w / 2 + x * 20 - 50)
            sy = int(screen_h / 2 - y * 20 - 80)
            sx = max(0, min(sx, screen_w - 150))
            sy = max(0, min(sy, screen_h - 80))
            points.append((sx, sy))
        return points

    def _show_hearts(self):
        """统一覆盖层播放爱心便签雨 + 感谢卡，不再创建大量独立窗口"""
        from ui.widgets.heart_popup import HeartEggOverlay
        if getattr(self, "_heart_running", False):
            return
        self._heart_running = True

        tip_list = [
            "多喝水哦~", "好好爱自己", "好好吃饭", "保持好心情", "好好睡觉",
            "我想你了", "别熬夜", "天冷了多穿衣服", "顺顺利利", "爱你",
            "好好休息", "你是最棒的", "未来可期", "坚持就是胜利", "别放弃",
            "加油", "相信你自己", "每天进步一点点", "向前走，别回头", "阳光总在风雨后",
        ]

        def _done():
            self._heart_running = False
            self._egg_overlay = None

        # 关闭可能残留的旧覆盖层
        old_overlay = getattr(self, "_egg_overlay", None)
        if old_overlay is not None:
            try:
                old_overlay.close()
            except Exception:
                pass
            self._egg_overlay = None

        self._egg_overlay = HeartEggOverlay(
            self, tip_list, on_finished=_done
        )
        self._egg_overlay.show()
        self._egg_overlay.raise_()
        self._egg_overlay.activateWindow()

    def _show_thank_you(self):
        """兼容入口：直接展示现代感谢卡（彩蛋流程中已由覆盖层统一呈现）"""
        from ui.widgets.heart_popup import HeartEggOverlay
        if getattr(self, "_heart_running", False):
            return
        self._heart_running = True

        def _done():
            self._heart_running = False
            self._egg_overlay = None

        old_overlay = getattr(self, "_egg_overlay", None)
        if old_overlay is not None:
            try:
                old_overlay.close()
            except Exception:
                pass
            self._egg_overlay = None

        self._egg_overlay = HeartEggOverlay(
            self, [], on_finished=_done, thank_only=True
        )
        self._egg_overlay.show()
        self._egg_overlay.raise_()
        self._egg_overlay.activateWindow()

    def _on_egg_triggered(self):
        """触发卡连点 5 次后进入爱心便签雨"""
        self._egg_trigger = None
        self._show_hearts()

    def show_heart_animation(self):
        """关于页连点 5 次版本后弹出的现代触发卡"""
        from ui.widgets.heart_popup import EggTriggerCard
        if getattr(self, "_egg_trigger", None) is not None:
            try:
                self._egg_trigger.close()
            except Exception:
                pass
            self._egg_trigger = None

        self._egg_trigger = EggTriggerCard(
            self, on_triggered=self._on_egg_triggered
        )
        self._egg_trigger.show()
        self._egg_trigger.raise_()
        self._egg_trigger.activateWindow()

    def create_tray_icon(self):
        from app.constants import SYSTEM_NAME
        icon = self.windowIcon()
        if icon.isNull():
            icon = QIcon.fromTheme("application-exit")
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(icon)
        self.tray_icon.setToolTip(SYSTEM_NAME)
        tray_menu = QMenu()
        show_action = tray_menu.addAction("显示主窗口")
        show_action.triggered.connect(self.show_window)
        tray_menu.addSeparator()
        quit_action = tray_menu.addAction("退出")
        quit_action.triggered.connect(self.quit_app)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()
        # 不再弹出通知

    def on_tray_activated(self, reason):
        """托盘图标被激活（双击）时显示主窗口"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_window()

    def show_window(self):
       
        if self.isMinimized():
            self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
        self.showNormal()
        self.raise_()
        self.activateWindow()

        
        try:
            wh = self.windowHandle()
            if wh is not None:
                wh.requestActivate()
        except Exception:
            pass

        self.hide_floating_window()

       
        QTimer.singleShot(0, self._restore_content_focus)

    def _restore_content_focus(self):
        """恢复主窗口"""
        try:
            fw = QApplication.focusWidget()
            
            if fw is not None and hasattr(self, "titleBar"):
                try:
                    if self.titleBar.isAncestorOf(fw):
                        fw.clearFocus()
                except Exception:
                    pass
        except Exception:
            pass

       
        try:
            page = None
            try:
                page = self.stackedWidget.currentWidget()
            except Exception:
                page = None
            if page is not None and page.isVisible():
                page.setFocus(Qt.FocusReason.OtherFocusReason)
            else:
                cw = self.centralWidget()
                if cw is not None:
                    cw.setFocus(Qt.FocusReason.OtherFocusReason)
        except Exception as e:
            print(f"恢复焦点失败：{e}")

    def changeEvent(self, event):
        from ui.widgets.particles import _spawn_close_particles
        if event.type() == event.Type.WindowStateChange:
            if self.isMinimized():
                if not getattr(self, '_particle_min_emitted', False):
                    self._particle_min_emitted = True
                    try:
                        # 用 normalGeometry 保证拿到的不是最小化后的异常尺寸
                        _spawn_close_particles(self)
                    except Exception as e:
                        print(f"最小化粒子异常: {e}")

                # 最小化显示悬浮窗，隐藏主窗口
                self.show_floating_window()
                self.hide()
            else:
                # 从最小化恢复时重置标记，下次最小化还能再播放
                self._particle_min_emitted = False
                if hasattr(self, 'floating_window') and self.floating_window is not None:
                    self.floating_window.hide()
        super().changeEvent(event)

    def closeEvent(self, event):
        # 已经播放过粒子（第二次进入），直接退出
        from ui.widgets.particles import _spawn_close_particles
        if getattr(self, '_particle_close_done', False):
            if hasattr(self, 'floating_window') and self.floating_window is not None:
                self.floating_window.close()
                self.floating_window.deleteLater()
            if hasattr(self, 'tray_icon'):
                self.tray_icon.hide()
            event.accept()
            QApplication.quit()
            return

        # 第一次：先忽略关闭，播放粒子效果，再延迟退出
        event.ignore()
        self._particle_close_done = True

        # 在窗口当前所在屏幕位置播放粒子
        _spawn_close_particles(self)

        # 隐藏主窗口，让粒子层单独显示
        self.hide()
        if hasattr(self, 'floating_window') and self.floating_window is not None:
            self.floating_window.close()
            self.floating_window.deleteLater()
            self.floating_window = None
        if hasattr(self, 'tray_icon'):
            self.tray_icon.hide()

        # 延迟退出，让粒子播完
        QTimer.singleShot(900, QApplication.quit)

    def quit_app(self):
        if hasattr(self, 'floating_window') and self.floating_window is not None:
            self.floating_window.close()
            self.floating_window.deleteLater()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.hide()
        QApplication.quit()

    def show_floating_window(self):
        from ui.widgets.floating_window import FloatingWindow
        if self.floating_window is None:
            self.floating_window = FloatingWindow(self)
        self.floating_window.show()
        self.floating_window.raise_()

    def hide_floating_window(self):
        if self.floating_window is not None:
            self.floating_window.hide()
