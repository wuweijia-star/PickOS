# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""关于页：版本、作者、法律信息与检查更新"""
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QDialog, QFrame, QVBoxLayout, QHBoxLayout,
    QScrollArea,QTextBrowser,
)
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import (Qt, QTimer, pyqtSignal)
from PyQt6.QtCore import QUrl
import threading
import time

class AboutInterface(QWidget):

    _check_update_result = pyqtSignal(bool, str, str, str, str)  
    _changelog_result    = pyqtSignal(str, str, str)            

    def __init__(self, parent):
        super().__init__(parent)
        self.app = parent
        self.setObjectName("aboutInterface")

        self.click_count = 0
        self.last_click_time = time.time()
        self._restore_timer = None

        self.version_label = None
        self.default_text_color = None
        self.device_time_label = None

        # 先连信号
        self._check_update_result.connect(self._apply_check_update_result)
        self._changelog_result.connect(self._apply_changelog_result)

        self._build_ui()

        self.update_time()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.destroyed.connect(self.on_destroy)

              
        # 法律文档全部本地读取，无需启动后预取

    #通用按钮样式
    @staticmethod
    def _themed_button_style():
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        return f"""
            QPushButton {{
                background: rgba(100, 181, 246, 0.20);
                color: {_c['fg_bright']};
                border: 1px solid rgba(100, 181, 246, 0.35);
                border-radius: 10px;
                padding: 10px 24px;
                font-size: 15px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: rgba(100, 181, 246, 0.34);
                color: {_c['fg_bright']};
            }}
            QPushButton:pressed {{
                background: rgba(100, 181, 246, 0.48);
            }}
        """

    #界面构建
    def _build_ui(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"""
            QScrollArea {{ border: none; background: transparent; }}
            QScrollBar:vertical {{ width: 8px; background: transparent; margin: 0px; }}
            QScrollBar::handle:vertical {{
                background: {_c['border_light']}; border-radius: 4px; min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{ background: {_c['fg_dim']}; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
        """)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(34, 28, 34, 28)
        layout.setSpacing(22)

        layout.addWidget(self._build_header())

        grid = QGridLayout()
        grid.setSpacing(20)
        grid.addWidget(self._build_version_card(), 0, 0)
        grid.addWidget(self._build_contact_card(), 0, 1)
        grid.addWidget(self._build_device_card(), 1, 0)
        grid.addWidget(self._build_legal_card(), 1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addLayout(grid)

        layout.addStretch()

        back_btn = QPushButton("🔙 返回主菜单")
        back_btn.setMinimumWidth(160)
        back_btn.setFixedHeight(46)
        back_btn.setStyleSheet(self._themed_button_style())
        back_btn.clicked.connect(lambda: self.app.switchTo(self.app.homeInterface))
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        scroll.setWidget(content)
        outer.addWidget(scroll)

    def _make_card(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {_c['bg_alt']};
                border-radius: 16px;
                border: none;
            }}
        """)
        return card

    def _card_title(self, text):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"font-size: 19px; font-weight: 600; color: {_c['fg_bright']};"
        )
        return lbl

    def _build_header(self):
        from app.theme import get_theme_colors
        from app.constants import _get_major_version
        _c = get_theme_colors()
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: rgba(100, 181, 246, 0.1);
                border-radius: 14px;
                border: none;
            }
        """)
        h = QVBoxLayout(header)
        h.setContentsMargins(28, 26, 28, 26)
        h.setSpacing(18)

        major = _get_major_version()
        title = QLabel()
        title.setTextFormat(Qt.TextFormat.RichText)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setText(
            f'<span style="color:{_c["fg_bright"]}; font-size:64px; '
            f'font-weight:900; letter-spacing:2px;">Pick</span>'
            f'<span style="color:#2196F3; font-size:64px; '
            f'font-weight:900; letter-spacing:2px;">OS</span>'
            f'<span style="color:{_c["fg_bright"]}; font-size:64px; '
            f'font-weight:900; margin-left:22px;">&nbsp;{major}</span>'
        )
        h.addWidget(title)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(14)
        btn_row.addStretch()

        check_btn = QPushButton("🔄 检查更新")
        check_btn.setFixedHeight(44)
        check_btn.setMinimumWidth(150)
        check_btn.setStyleSheet(self._themed_button_style())
        check_btn.clicked.connect(self._on_check_update)
        btn_row.addWidget(check_btn)

        log_btn = QPushButton("📜 更新日志")
        log_btn.setFixedHeight(44)
        log_btn.setMinimumWidth(150)
        log_btn.setStyleSheet(self._themed_button_style())
        log_btn.clicked.connect(self._on_view_changelog)
        btn_row.addWidget(log_btn)

        btn_row.addStretch()
        h.addLayout(btn_row)

        return header

    def _build_version_card(self):
        from app.theme import get_theme_colors
        from app.constants import SYSTEM_NAME, SYSTEM_VERSION
        _c = get_theme_colors()
        card = self._make_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        layout.addWidget(self._card_title("📦 软件版本"))

        self.default_text_color = _c["fg"]
        self.version_label = QLabel(f"当前版本：{SYSTEM_VERSION}")
        self.version_label.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
        self.version_label.setCursor(Qt.CursorShape.PointingHandCursor)
        self.version_label.mousePressEvent = self.on_version_click
        layout.addWidget(self.version_label)

        for line in [f"系统名称：{SYSTEM_NAME}", "系统状态：运行中"]:
            lbl = QLabel(line)
            lbl.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
            layout.addWidget(lbl)

        layout.addStretch()
        return card

    def _build_contact_card(self):
        from app.theme import get_theme_colors
        from app.constants import SYSTEM_CONTACT, SYSTEM_WEBSITE
        _c = get_theme_colors()
        card = self._make_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        layout.addWidget(self._card_title("📬 联系方式"))

        email_lbl = QLabel(f"📧 邮箱：{SYSTEM_CONTACT}")
        email_lbl.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
        email_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(email_lbl)

        gh_lbl = QLabel(
            f'🐙 GitHub：<a href="https://github.com/wuweijia-star/PickOS" '
            f'style="color:#64B5F6; text-decoration:none;">'
            f'github.com/wuweijia-star/PickOS</a>'
        )
        gh_lbl.setTextFormat(Qt.TextFormat.RichText)
        gh_lbl.setOpenExternalLinks(True)
        gh_lbl.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
        layout.addWidget(gh_lbl)

        # 官网也一并贴上，点开就是我捣鼓好久的那个页面
        site_lbl = QLabel(
            f'🌐 官网：<a href="{SYSTEM_WEBSITE}" '
            f'style="color:#64B5F6; text-decoration:none;">'
            f'wuweijia-star.github.io/PickOS</a>'
        )
        site_lbl.setTextFormat(Qt.TextFormat.RichText)
        site_lbl.setOpenExternalLinks(True)
        site_lbl.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
        layout.addWidget(site_lbl)

        made_lbl = QLabel("中国制造 · MADE IN CHINA")
        made_lbl.setStyleSheet(f"font-size: 15px; color: {_c['fg_dim']};")
        layout.addWidget(made_lbl)

        layout.addStretch()
        return card

    def _build_device_card(self):
        from app.theme import get_theme_colors
        from app.constants import COPYRIGHT_UI
        _c = get_theme_colors()
        card = self._make_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        layout.addWidget(self._card_title("🖥️ 设备信息"))

        self.device_time_label = QLabel("加载中...")
        self.device_time_label.setTextFormat(Qt.TextFormat.RichText)
        self.device_time_label.setStyleSheet(f"font-size: 16px; color: {_c['fg']};")
        self.device_time_label.setWordWrap(True)
        self.device_time_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.device_time_label)

        layout.addSpacing(6)

        copyright_lbl = QLabel(COPYRIGHT_UI)
        copyright_lbl.setStyleSheet(f"font-size: 16px; color: {_c['fg_dim']};")
        copyright_lbl.setWordWrap(True)
        layout.addWidget(copyright_lbl)

        layout.addStretch()
        return card

    def _build_legal_card(self):
        from app.theme import get_theme_colors
        from app.constants import EULA_DOC_NAMES, LICENSE_DOC_NAMES, PRIVACY_DOC_NAMES
        _c = get_theme_colors()
        card = self._make_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        layout.addWidget(self._card_title("⚖️ 法律信息"))

        # 用户协议、隐私政策、开源许可都从根目录 system 文件夹读取
        for name, names, icon in [
            ("用户协议", EULA_DOC_NAMES, "📄"),
            ("隐私政策", PRIVACY_DOC_NAMES, "🔒"),
            ("开源许可（GPLv3）", LICENSE_DOC_NAMES, "⚖️"),
        ]:
            btn = QPushButton(f"{icon}  {name}")
            btn.setFixedHeight(42)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {_c['fg']};
                    border: none;
                    border-radius: 8px;
                    font-size: 16px;
                    font-weight: 500;
                    padding-left: 8px;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background: rgba(100, 181, 246, 0.16);
                    color: {_c['fg_bright']};
                }}
                QPushButton:pressed {{
                    background: rgba(100, 181, 246, 0.3);
                }}
            """)
            btn.clicked.connect(lambda _, n=name, f=names: self._open_legal(n, f))
            layout.addWidget(btn)

        layout.addStretch()
        return card

    #事件处理

    def _open_legal(self, name, file_names):
        from ui.notifications import show_toast
        from ui.dialogs.legal import LegalDocumentDialog
        print(f"[关于] 打开法律文档：{name}")
        try:
            dlg = LegalDocumentDialog(self, name, file_names)
            dlg.exec()
        except Exception as e:
            import traceback
            print(f"[关于] 打开法律文档失败：{e}")
            traceback.print_exc()
            show_toast(self, f"打开法律文档失败：{e}", "error", duration=4000)

    def _on_check_update(self):
        """关于页里的手动检查，同样随时能点，不用等到明天"""
        from ui.notifications import show_toast
        print("[关于] 点击检查更新")
        show_toast(self, "正在检查更新，请稍候...", "info", duration=2000)

        def thread():
            from app.updater import UpdateManager
            try:
                hu, ver, log, url = UpdateManager.check_update()
                print(f"[关于] 检查更新完成 has={hu} ver={ver}")
                self._check_update_result.emit(
                    bool(hu), ver or "", log or "", url or "", ""
                )
            except Exception as ex:
                print(f"[关于] 检查更新异常：{ex}")
                self._check_update_result.emit(False, "", "", "", str(ex))

        threading.Thread(target=thread, daemon=True).start()

    def _apply_check_update_result(self, has_update, ver, log, url, err):
        from ui.notifications import show_toast
        from ui.dialogs.update import _NeuUpdateWindow
        from app.constants import CURRENT_VERSION
        print(f"[关于] 应用检查结果 has={has_update} ver={ver} err={err}")
        if err:
            show_toast(self, err, "error", duration=5000)
            return
        if has_update and url:
            self._update_window = _NeuUpdateWindow(ver, log, url)
            self._update_window.show()
            self._update_window.raise_()
            self._update_window.activateWindow()
        elif has_update:
            show_toast(self, f"发现新版本 {ver}，但该版本未提供可自动下载的安装包，请到 GitHub 手动更新",
                    "error", duration=6000)
        elif ver:
            show_toast(self, f"当前已是最新版本 ({CURRENT_VERSION})", "success")
        else:
            show_toast(self, "获取版本信息失败，请稍后再试", "error")

    def _on_view_changelog(self):
        from ui.notifications import show_toast
        print("[关于] 点击更新日志")
        show_toast(self, "正在获取最新更新日志...", "info", duration=2000)

        def thread():
            from app.updater import UpdateManager
            try:
                _, ver, log, _ = UpdateManager.check_update()
                print(f"[关于] 获取日志完成 ver={ver}")
                self._changelog_result.emit(ver or "未知", log or "暂无更新日志", "")
            except Exception as ex:
                print(f"[关于] 获取日志异常：{ex}")
                self._changelog_result.emit("", "", str(ex))

        threading.Thread(target=thread, daemon=True).start()

    #之前不小心把这段删了，难怪运行不起来，蠢到我自己了
    def _apply_changelog_result(self, ver, log, err):
        from ui.notifications import show_toast
        print(f"[关于] 应用更新日志 ver={ver} err={err}")
        if err:
            show_toast(self, f"获取更新日志失败：{err}", "error", duration=5000)
            return
        self._show_changelog(ver, log)

    def _show_changelog(self, version, changelog):
        from app.theme import get_theme_colors
        from ui.styles import DIALOG_STYLE
        _c = get_theme_colors()
        dlg = QDialog(self)
        dlg.setWindowTitle(f"📜 更新日志 - {version}")
        dlg.resize(860, 640)
        dlg.setStyleSheet(DIALOG_STYLE)

        screen = QApplication.primaryScreen().availableGeometry()
        dlg.move(screen.center() - dlg.rect().center())

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel(f"最新版本：{version}")
        title.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {_c['fg']};")
        layout.addWidget(title)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        try:
            browser.setMarkdown(changelog or "暂无更新日志")
        except Exception:
            browser.setPlainText(changelog or "暂无更新日志")
        browser.setStyleSheet(f"""
            QTextBrowser {{
                background: {_c['bg_alt']};
                border: 1px solid {_c['border']};
                border-radius: 10px;
                color: {_c['fg']};
                padding: 18px;
                font-family: "Microsoft YaHei", sans-serif;
                font-size: 15px;
            }}
        """)
        layout.addWidget(browser)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        open_btn = QPushButton("🌐 在 GitHub 查看完整发布")
        open_btn.setStyleSheet(self._themed_button_style())
        open_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(
                QUrl("https://github.com/wuweijia-star/PickOS/releases")
            )
        )
        btn_row.addWidget(open_btn)

        close_btn = QPushButton("关闭")
        close_btn.setStyleSheet(self._themed_button_style())
        close_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)
        dlg.exec()

    def on_version_click(self, event):
        now = time.time()
        if now - self.last_click_time > 1.0:
            self.click_count = 0
        self.click_count += 1
        self.last_click_time = now

        if self.version_label is not None:
            self.version_label.setStyleSheet(
                "font-size: 16px; color: #00BFFF; font-weight: bold;"
            )

        if self._restore_timer is not None:
            self._restore_timer.stop()
        self._restore_timer = QTimer(self)
        self._restore_timer.setSingleShot(True)
        self._restore_timer.timeout.connect(self.restore_version_color)
        self._restore_timer.start(200)

        if self.click_count >= 5:
            self.click_count = 0
            self.app.show_heart_animation()

    def restore_version_color(self):
        from app.theme import get_theme_colors
        _c = get_theme_colors()
        if self.version_label is not None:
            self.version_label.setStyleSheet(
                f"font-size: 16px; color: {_c['fg']};"
            )
        self._restore_timer = None

    def update_time(self):
        from app.config import load_config
        from app.constants import INSTALL_TIMESTAMP
        if self.device_time_label is None:
            return
        cfg = load_config()
        device_install_ts = cfg.get("install_time", time.time())

        elapsed = time.time() - self.app.start_time
        h1 = int(elapsed // 3600)
        m1 = int((elapsed % 3600) // 60)
        s1 = int(elapsed % 60)

        total_system = time.time() - INSTALL_TIMESTAMP
        d_sys = int(total_system // 86400)
        h_sys = int((total_system % 86400) // 3600)
        m_sys = int((total_system % 3600) // 60)
        s_sys = int(total_system % 60)

        total_device = time.time() - device_install_ts
        d_dev = int(total_device // 86400)
        h_dev = int((total_device % 86400) // 3600)
        m_dev = int((total_device % 3600) // 60)
        s_dev = int(total_device % 60)

        self.device_time_label.setText(
            f"本次运行时间：{h1} 小时 {m1} 分 {s1} 秒<br><br>"
            f"本设备运行总时间：{d_dev} 天 {h_dev} 小时 {m_dev} 分 {s_dev} 秒<br><br>"
            f"PickOS 创立时间：{d_sys} 天 {h_sys} 小时 {m_sys} 分 {s_sys} 秒"
        )

    def on_destroy(self):
        if self._restore_timer is not None:
            self._restore_timer.stop()
            self._restore_timer = None
        if self.timer is not None:
            self.timer.stop()
