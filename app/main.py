# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""程序启动主体（原单文件 __main__ 段）"""
from PyQt6.QtWidgets import (
    QApplication, QMessageBox,
    QDialog,
)
from PyQt6.QtGui import (QColor, QPalette)
from PyQt6.QtCore import (QTimer, QPropertyAnimation, QEasingCurve)
import os
from qfluentwidgets import (
    setTheme, setThemeColor
)
import sys

from app.constants import BACKUP_DIR, DATA_DIR, EXPORT_DIR, USER_DIR
from ui.boot_splash import BootSplash
from ui.styles import DIALOG_STYLE
from ui.main_window import MainWindow
from ui.onboarding import OnboardingWindow
from ui.widgets.particles import ParticleEventFilter, _spawn_close_particles
from ui.dialogs.password import PasswordPromptDialog
from app.single_instance import SingleInstanceManager
from app.theme import _replace_theme_colors, get_qfluent_theme, get_theme_colors
from core.security import find_bound_smart_unlock_device, find_developer_usb, show_smart_unlock_toast
from app.config import load_config, save_config


# 程序入口
if True:                      
    import sys
    from PyQt6.QtWidgets import QApplication

    if getattr(sys, "frozen", False):
        try:
            os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
        except Exception as e:
            print(f"切换工作目录失败（不影响启动）：{e}")

    print(f"PickOS 启动，python {sys.version.split()[0]}, cwd={os.getcwd()}")

    
    if os.environ.get("PACKAGING_MODE") == "1":
        print("PyInstaller 打包环境，直接退出")
        sys.exit(0)

    # 创建必要的用户文件夹
    for folder in [USER_DIR, DATA_DIR, EXPORT_DIR, BACKUP_DIR]:
        os.makedirs(folder, exist_ok=True)
    app = QApplication(sys.argv)
    print("QApplication创建好喽")

    
    single_instance = SingleInstanceManager("PickOS_SingleInstance")
    if single_instance.try_notify_existing():
        print("PickOS已在运行")
        sys.exit(0)

   
    app.single_instance_manager = single_instance

  
    MAIN_READY = {"value": False}
    ACTIVATE_PENDING = {"value": False}

    def _handle_activate_request():
        """另一个实例请求激活本实例"""
        global main_window
        if not MAIN_READY["value"] or main_window is None:
            ACTIVATE_PENDING["value"] = True
            return
        try:
            if main_window.isMinimized():
                main_window.showNormal()
            main_window.show_window()   
        except Exception as e:
            print(f"激活主窗口失败：{e}")

  
    if not single_instance.start_server(_handle_activate_request):
      
        if single_instance.try_notify_existing(timeout_ms=1000):
            print("PickOS已在运行")
            sys.exit(0)
        
        single_instance.stop_server()
        QMessageBox.critical(
            None, "PickOS 启动失败",
            "无法启动单实例服务，可能有另一个 PickOS 正在启动中。\n"
            "请稍后重试；若问题持续，请重启计算机。"
        )
        sys.exit(1)

    # 启动密码验证
    def _check_password_gate():
        cfg = load_config()
        if not cfg.get("password_enabled", False):
            print("密码保护未启用")
            return True
        if not cfg.get("password_hash", ""):
            print("密码未设置，跳过验证")
            return True

      
        try:
            # 开发者 U 盘不受智能解锁开关影响
            dev = find_developer_usb()
            if dev is not None:
                print("开发者智能解锁成功，最高管理员权限")  #爽爽爽
                show_smart_unlock_toast(dev, is_developer=True)
                return True

            # 普通智能解锁要求开关已开启且磁盘已绑定
            bound = find_bound_smart_unlock_device()
            if bound is not None:
                print("智能解锁成功，检测到已绑定的移动磁盘")
                show_smart_unlock_toast(bound, is_developer=False)
                return True
        except Exception as e:
            print(f"智能解锁检测失败：{e}")

        try:
            print("正在弹出密码验证框")
            dlg = PasswordPromptDialog()
            ok = dlg.exec() == QDialog.DialogCode.Accepted
            print(f"密码验证结果：{ok}")
            return ok
        except Exception as e:
            import traceback
            print("密码验证框异常：")
            traceback.print_exc()
            return True


    # 应用主题到全局对话框样式
    import ui.styles as _ui_styles
    _replaced_style = _replace_theme_colors(DIALOG_STYLE)
    _ui_styles.DIALOG_STYLE = _replaced_style      # ← 关键：写回 ui.styles
    globals()["DIALOG_STYLE"] = _replaced_style    # 保留兼容


    # 全局样式
    app.setStyleSheet(_replace_theme_colors("""
        QInputDialog {
            background: #16161E;
            border-radius: 18px;
        }
        QInputDialog QLabel {
            color: #E0E0E0;
            font-size: 15px;
        }
        QInputDialog QLineEdit {
            background: #1A1A24;
            color: #F0F0F0;
            border: 1px solid #3A3A4A;
            border-radius: 8px;
            padding: 8px 12px;
            selection-background-color: #64B5F6;
        }
        QInputDialog QLineEdit:focus {
            border: 2px solid #64B5F6;
            background: #1E1E2A;
        }
        QInputDialog QPushButton {
            border-radius: 10px;
            padding: 8px 20px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #64B5F6, stop:1 #42A5F5);
            color: white;
            font-weight: 600;
            border: 1px solid rgba(100, 181, 246, 0.3);
            font-size: 15px;
            min-width: 80px;
        }
        QInputDialog QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
            border-color: #64B5F6;
        }
        QInputDialog QPushButton:pressed {
            background: #1E88E5;
        }
        QInputDialog QPushButton:default {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #42A5F5, stop:1 #1E88E5);
        }
    """))
   

    from PyQt6.QtGui import QPalette, QColor

    def apply_theme_palette(app):
        c = get_theme_colors()
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window,          QColor(c["bg"]))
        palette.setColor(QPalette.ColorRole.WindowText,      QColor(c["fg"]))
        palette.setColor(QPalette.ColorRole.Base,            QColor(c["bg_alt"]))
        palette.setColor(QPalette.ColorRole.Text,            QColor(c["fg"]))
        palette.setColor(QPalette.ColorRole.Button,          QColor(c["bg_card"]))
        palette.setColor(QPalette.ColorRole.ButtonText,      QColor(c["fg"]))
        palette.setColor(QPalette.ColorRole.Highlight,       QColor(100, 181, 246))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipBase,     QColor(c["bg_card"]))
        palette.setColor(QPalette.ColorRole.ToolTipText,     QColor(c["fg"]))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, QColor(c["fg_dim"]))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text,       QColor(c["fg_dim"]))
        palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, QColor(c["fg_dim"]))
        app.setPalette(palette)

    # 调用函数
    apply_theme_palette(app)

    # 安装弹窗粒子事件过滤器
    particle_filter = ParticleEventFilter(app)
    app.installEventFilter(particle_filter)
    
    setThemeColor("#64B5F6")
    setTheme(get_qfluent_theme())

    cfg = load_config()
    show_boot = cfg.get("show_boot_animation", True)

    # 全局变量用于保存窗口引用，避免被垃圾回收
    main_window = None
    onboarding_window = None  

    def fade_in_main_window(win):
        """让主窗口从透明度 0 平滑淡入到 1，同时触发粒子效果"""
        win.setWindowOpacity(0.0)
        win.show()

        def _center_and_resize():
            try:
               
                scr = win.screen() or QApplication.primaryScreen()
                if scr is None:
                    return
                avail = scr.availableGeometry()

                
                target_w = min(1280, avail.width())
                target_h = min(720, avail.height())
                win.resize(target_w, target_h)

                #用窗口实际尺寸居中
                x = avail.x() + (avail.width() - win.width()) // 2
                y = avail.y() + (avail.height() - win.height()) // 2
                win.move(x, y)
            except Exception as e:
                print(f"主窗口重新定位失败: {e}")

        
        QTimer.singleShot(30, _center_and_resize)
        # 保险起见，稍晚一点再确认一次
        QTimer.singleShot(120, _center_and_resize)

        # 主窗口出现时触发粒子
        QTimer.singleShot(60, lambda: _spawn_close_particles(win))

        anim = QPropertyAnimation(win, b"windowOpacity", win)
        anim.setDuration(700)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        win._fade_in_anim = anim

    def preload_main_window_silently():
        """在开机动画版权页期间静默预加载主窗口（不显示）"""
        global main_window
        if main_window is not None:
            return
        try:
            main_window = MainWindow()
            main_window.hide()      # 确保不会提前显示
        except Exception as e:
            import traceback
            print(f"主窗口预加载失败：{e}")
            traceback.print_exc()
            main_window = None

    
    def on_boot_finished():
        """开机动画结束回调：密码验证到新手引导到显示主窗口"""
        global main_window, onboarding_window

        # 主窗口构造
        if main_window is None:
            try:
                main_window = MainWindow()
                main_window.hide()
            except Exception as e:
                import traceback
                print("=" * 60)
                print("主窗口构造失败，异常堆栈：")
                traceback.print_exc()
                print("=" * 60)
                QApplication.quit()
                return

        # 密码验证
        try:
            if not _check_password_gate():
                QApplication.quit()
                return
        except Exception as e:
            import traceback
            print("=" * 60)
            print("密码验证失败，异常堆栈：")
            traceback.print_exc()
            print("=" * 60)
            print("已跳过密码验证，继续启动")

        # 新手引导 / 直接显示主窗口
        cfg = load_config()
        print(f"启动状态：onboarding_completed = {cfg.get('onboarding_completed', False)}")

        def _safe_post_boot():
            try:
                main_window.start_post_boot_tasks()
            except Exception as e:
                import traceback
                print(f"启动后置任务失败：{e}")
                traceback.print_exc()

        def _launch_main_window():
            """主窗口淡入"""
            fade_in_main_window(main_window)

            QTimer.singleShot(450, _safe_post_boot)

            QTimer.singleShot(800, main_window.check_pending_update_state)

            
            def _mark_ready():
                MAIN_READY["value"] = True
                if ACTIVATE_PENDING["value"]:
                    ACTIVATE_PENDING["value"] = False
                    _handle_activate_request()
            QTimer.singleShot(750, _mark_ready)

        if not cfg.get("onboarding_completed", False):
            def _on_onboarding_finish():
                global onboarding_window
                onboarding_window = None
                try:
                    if hasattr(main_window, "inputInterface"):
                        main_window.inputInterface.update_student_list()
                except Exception:
                    pass
                try:
                    if hasattr(main_window, "refresh_ranking"):
                        main_window.refresh_ranking()
                except Exception:
                    pass
                # 新手引导完成显示主窗口再跑后置任务
                _launch_main_window()

            try:
                print("正在创建新手引导窗口")
                onboarding_window = OnboardingWindow(
                    main_window, on_finish=_on_onboarding_finish
                )
                onboarding_window.show()
                onboarding_window.raise_()
                onboarding_window.activateWindow()
                print(f"新手引导窗口已显示，isVisible={onboarding_window.isVisible()}")
            except Exception as e:
                import traceback
                print("=" * 60)
                print("新手引导窗口失败，异常堆栈：")
                traceback.print_exc()
                print("=" * 60)
                print("直接进入主界面")
                onboarding_window = None
                # 标记引导已完成，避免下次再卡在这
                cfg["onboarding_completed"] = True
                save_config(cfg)
                # 引导失败显示主窗再跑后置任务
                _launch_main_window()
        else:
            print("常规启动，直接显示主窗口")
        
            _launch_main_window()

    #启动流程
    if show_boot:
        print("即将创建BootSplash")
        splash = BootSplash(on_boot_finished, enable_animation=True)
        print(f"BootSplash已创建，isVisible={splash.isVisible()}, geometry={splash.geometry()}")
        QTimer.singleShot(50, preload_main_window_silently)
    else:
        print("无开机动画直接进入 on_boot_finished")
        on_boot_finished()

    sys.exit(app.exec())

#当你看到这一行的时候，说明你已经看到这一行了
#那会有什么奖励呢
#奖励你再看一遍吧
#勤劳的小蜜蜂
#今天也要加油呀
