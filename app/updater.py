# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""自动更新：版本查询、下载、校验、解压与替换"""
from PyQt6.QtWidgets import (
    QApplication,
)
from PyQt6.QtCore import (QTimer)
import certifi
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.request
import zipfile


# 自动更新系统
GITHUB_API_URL = "https://pickos-proxy.2892065430.workers.dev"
class UpdateManager:
    import ssl
    import certifi
    @staticmethod
    def parse_version(v_str):
        """将 va.b.c.xxx 转换为(a, b, c, xxx)方便对比"""
        try:
            return tuple(map(int, re.findall(r'\d+', v_str)))
        except:
            return (0,)

    @staticmethod
    def _pick_download_url(assets):
        """从 release assets 里挑下载链接："""
        exe_strong = exe_weak = zip_strong = zip_weak = None
        for asset in assets or []:
            name = (asset.get("name") or "").lower()
            url = asset.get("browser_download_url")
            if not url:
                continue
            if "uninstall" in name:
                continue
            strong = any(k in name for k in ("setup", "installer", "install"))
            if name.endswith(".exe"):
                if strong and exe_strong is None:
                    exe_strong = url
                elif not strong and exe_weak is None:
                    exe_weak = url
            elif name.endswith(".zip"):
                if strong and zip_strong is None:
                    zip_strong = url
                elif not strong and zip_weak is None:
                    zip_weak = url
        return exe_strong or exe_weak or zip_strong or zip_weak

    @staticmethod
    def check_update():
        """返回 (是否有更新, 最新版本号, 更新日志, 下载链接)"""
        from app.constants import CURRENT_VERSION
        try:
            context = ssl.create_default_context(cafile=certifi.where())
            req = urllib.request.Request(GITHUB_API_URL, headers={'User-Agent': 'PickOS-Updater'})
            with urllib.request.urlopen(req, timeout=10, context=context) as response:
                data = json.loads(response.read().decode('utf-8'))

            latest_version = data.get("tag_name", "v0.0.0")
            changelog = data.get("body", "暂无更新日志")

            if UpdateManager.parse_version(latest_version) > UpdateManager.parse_version(CURRENT_VERSION):
                download_url = UpdateManager._pick_download_url(data.get("assets", []))
                if download_url:
                    if download_url.lower().split("?")[0].endswith(".exe"):
                        print(f"[更新] 找到安装包 exe：{download_url}")
                    else:
                        print(f"[更新] 未找到 exe，使用 zip 安装包：{download_url}")
                    return True, latest_version, changelog, download_url
            return False, latest_version, changelog, None
        except Exception as e:
            print(f"检查更新失败: {e}")
            err_msg = str(e)
            if "SSL" in err_msg or "CERTIFICATE" in err_msg:
                try:
                    print("证书验证失败，尝试忽略 SSL 验证重试...")
                    context = ssl._create_unverified_context()
                    req = urllib.request.Request(GITHUB_API_URL, headers={'User-Agent': 'PickOS-Updater'})
                    with urllib.request.urlopen(req, timeout=10, context=context) as response:
                        data = json.loads(response.read().decode('utf-8'))
                    latest_version = data.get("tag_name", "v0.0.0")
                    changelog = data.get("body", "暂无更新日志")
                    if UpdateManager.parse_version(latest_version) > UpdateManager.parse_version(CURRENT_VERSION):
                        download_url = UpdateManager._pick_download_url(data.get("assets", []))
                        if download_url:
                            return True, latest_version, changelog, download_url
                except Exception as e2:
                    print(f"忽略证书重试依然失败: {e2}")

            if "timeout" in err_msg.lower() or "timed out" in err_msg.lower():
                raise Exception("连接 GitHub 超时，请开启加速器或代理后再试。")
            elif "403" in err_msg:
                raise Exception("GitHub API 次数受限，请稍后再试。")
            else:
                raise Exception(f"网络错误: {err_msg}")

    @staticmethod
    def get_battery_info():
        """复用首页的电量检测逻辑"""
        try:
            import psutil
            batt = psutil.sensors_battery()
            if batt is None:
                return None, None, False
            return batt.percent, bool(batt.power_plugged), True
        except Exception as e:
            print(f"[更新] 电量检测失败：{e}")
            return None, None, False

    @staticmethod
    def _mirror_urls(original_url):
        """
        给 GitHub 原始下载链接生成一组候选：
        先试国内镜像（大概率快），最后才试 GitHub 原站
        """
        if "github.com" not in (original_url or ""):
            return [original_url]

        # 按推荐度排序，越靠前越优先尝试
        prefixes = [
            "https://ghfast.top/",
            "https://gh-proxy.com/",
            "https://ghproxy.net/",
            "https://ghproxy.homeboyc.cn/",
        ]
        urls = [p + original_url for p in prefixes]
        urls.append(original_url)          
        return urls

    @staticmethod
    def download_installer(url, progress_callback=None):
        """下载到 TEMP/PickOS_Update/，返回本地路径，失败返回 None"""
        try:
            #  准备临时目录
            temp_dir = os.path.join(os.environ["TEMP"], "PickOS_Update")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)

            #  从 URL 解析文件名
            filename = url.split("/")[-1].split("?")[0]
            if not filename.lower().endswith(".exe"):
                print(f"[更新] download_installer 收到非 exe 链接，拒绝处理：{url}")
                return None
            installer_path = os.path.join(temp_dir, filename)

            # 多镜像依次尝试
            response = None
            last_err = None
            for try_url in UpdateManager._mirror_urls(url):
                try:
                    print(f"[更新] 尝试下载源：{try_url}")
                    context = ssl.create_default_context(cafile=certifi.where())
                    req = urllib.request.Request(
                        try_url, headers={'User-Agent': 'PickOS-Updater'}
                    )
                    response = urllib.request.urlopen(req, timeout=20, context=context)
                    print(f"[更新] 已连接：{try_url}")
                    break
                except Exception as e:
                    print(f"[更新] 此源失败，换下一个：{e}")
                    last_err = e
                    if "SSL" in str(e) or "CERTIFICATE" in str(e):
                        try:
                            context = ssl._create_unverified_context()
                            req = urllib.request.Request(
                                try_url, headers={'User-Agent': 'PickOS-Updater'}
                            )
                            response = urllib.request.urlopen(
                                req, timeout=20, context=context
                            )
                            print(f"[更新] 忽略证书后连接成功：{try_url}")
                            break
                        except Exception as e2:
                            last_err = e2
                    continue

            if response is None:
                raise last_err if last_err else Exception("所有下载源均不可用")

           
            with response as res, open(installer_path, "wb") as f:
                total_size = int(res.info().get('Content-Length', 0))
                downloaded = 0
                chunk_size = 256 * 1024
                while True:
                    chunk = res.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size > 0:
                        progress_callback(int(downloaded / total_size * 100))

            print(f"[更新] 安装包已保存：{installer_path}")
            return installer_path
        except Exception as e:
            print(f"[更新] 下载安装包失败：{e}")
            return None
    
    @staticmethod
    def download_zip_installer(url, progress_callback=None):
        """下载zip安装包解压返回里面安装程序exe失败返回 None"""
        try:
            temp_dir = os.path.join(os.environ["TEMP"], "PickOS_Update")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)
            zip_path = os.path.join(temp_dir, "installer_pkg.zip")

           
            response = None
            last_err = None
            for try_url in UpdateManager._mirror_urls(url):
                try:
                    print(f"[更新] 尝试下载源：{try_url}")
                    context = ssl.create_default_context(cafile=certifi.where())
                    req = urllib.request.Request(try_url, headers={'User-Agent': 'PickOS-Updater'})
                    response = urllib.request.urlopen(req, timeout=20, context=context)
                    print(f"[更新] 已连接：{try_url}")
                    break
                except Exception as e:
                    print(f"[更新] 此源失败，换下一个：{e}")
                    last_err = e
                    if "SSL" in str(e) or "CERTIFICATE" in str(e):
                        try:
                            context = ssl._create_unverified_context()
                            req = urllib.request.Request(try_url, headers={'User-Agent': 'PickOS-Updater'})
                            response = urllib.request.urlopen(req, timeout=20, context=context)
                            print(f"[更新] 忽略证书后连接成功：{try_url}")
                            break
                        except Exception as e2:
                            last_err = e2
                    continue

            if response is None:
                raise last_err if last_err else Exception("所有下载源均不可用")

          
            with response as res, open(zip_path, "wb") as f:
                total_size = int(res.info().get('Content-Length', 0))
                downloaded = 0
                chunk_size = 1024 * 1024
                while True:
                    chunk = res.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size > 0:
                        progress_callback(int(downloaded / total_size * 100))

           
            extract_dir = os.path.join(temp_dir, "installer_extracted")
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)

           
            candidates = []
            for root, _dirs, files in os.walk(extract_dir):
                for f in files:
                    low = f.lower()
                    if not low.endswith(".exe") or "uninstall" in low:
                        continue
                    full = os.path.join(root, f)
                    if any(k in low for k in ("setup", "installer", "install")):
                        score = 2      
                    elif "pickos" in low or "win64" in low:
                        score = 1      
                    else:
                        score = 0
                    candidates.append((score, len(full), full))

            if not candidates:
                print(f"[更新] zip 内未找到可运行的 exe：{extract_dir}")
                return None

            
            candidates.sort(key=lambda x: (-x[0], x[1]))
            exe_path = candidates[0][2]
            print(f"[更新] zip 解压得到安装程序：{exe_path}")
            return exe_path
        except Exception as e:
            print(f"[更新] 下载/解压 zip 安装包失败：{e}")
            return None

    @staticmethod
    def run_installer_and_exit(installer_path):
        """
        启动安装包，本程序光荣退休
        文件覆盖、用户提示全甩给安装程序
        咱们手搓 bat 那种土办法，还是留给上古时代吧
        """
        try:
            if not installer_path or not os.path.exists(installer_path):
                print(f"[更新] 安装包不存在：{installer_path}")
                return False

            app = QApplication.instance()

            # 隐藏所有托盘图标
            try:
                if app:
                    for w in app.topLevelWidgets():
                        if hasattr(w, 'tray_icon') and w.tray_icon:
                            try:
                                w.tray_icon.hide()
                            except Exception:
                                pass
            except Exception:
                pass

            # 启动安装程序
            print(f"[更新] 启动安装包：{installer_path}")
            try:
                os.startfile(installer_path)   
            except AttributeError:
                
                if sys.platform == "darwin":
                    subprocess.Popen(["open", installer_path])
                else:
                    subprocess.Popen(["xdg-open", installer_path])

            # 延迟 800ms 退出本程序，让安装程序先启动
            #    用户点"安装"时文件锁已经释放
            if app:
                QTimer.singleShot(800, app.quit)
            return True
        except Exception as e:
            print(f"[更新] 启动安装包失败：{e}")
            if QApplication.instance():
                QTimer.singleShot(500, QApplication.instance().quit)
            return False

    #备份/状态/回滚
    BACKUP_DIRNAME = "PickOS_Backup"

    @staticmethod
    def _get_backup_root():
        # 回滚备份挪到程序自己脚边（原位置的 PickOS_Backup 文件夹），
        # 更新失败直接就地还原，不用再翻用户目录里那个藏得贼深的老路径
        app_dir = os.path.dirname(os.path.abspath(
            sys.executable if getattr(sys, 'frozen', False) else __file__
        ))
        local_backup = os.path.join(app_dir, UpdateManager.BACKUP_DIRNAME)
        try:
            os.makedirs(local_backup, exist_ok=True)
            probe = os.path.join(local_backup, ".write_test")
            with open(probe, "w", encoding="utf-8") as _pf:
                _pf.write("ok")
            os.remove(probe)
            return local_backup
        except Exception:
            # 装在 Program Files 之类只读位置写不动，才退回原来的用户目录兜底
            base = os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or os.path.expanduser("~")
            return os.path.join(base, "PickOS", "backup")

    @staticmethod
    def _get_app_dir():
        return os.path.dirname(os.path.abspath(
            sys.executable if getattr(sys, 'frozen', False) else __file__
        ))

    @staticmethod
    def _get_state_file():
        return os.path.join(UpdateManager._get_backup_root(), "update_state.json")

    @staticmethod
    def backup_current_version(progress_callback=None):
        """把当前程序目录（排除 user/）备份到 backup/prev_version/"""
        try:
            app_dir = UpdateManager._get_app_dir()
            backup_root = UpdateManager._get_backup_root()
            prev_dir = os.path.join(backup_root, "prev_version")

            os.makedirs(backup_root, exist_ok=True)
            if os.path.exists(prev_dir):
                shutil.rmtree(prev_dir, ignore_errors=True)
            os.makedirs(prev_dir, exist_ok=True)

      
            all_files = []
            for root, dirs, files in os.walk(app_dir):
                dirs[:] = [d for d in dirs if d not in ("user", UpdateManager.BACKUP_DIRNAME)]
                for f in files:
                    all_files.append(os.path.join(root, f))

            total = len(all_files)
            if total == 0:
                print("[更新] 备份失败：程序目录为空")
                return None

            done = 0
            for src in all_files:
                rel = os.path.relpath(src, app_dir)
                dst = os.path.join(prev_dir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                done += 1
                if progress_callback and total > 0:
                    progress_callback(int(done / total * 100))

            print(f"[更新] 已备份当前版本到：{prev_dir}（{total} 个文件）")
            return prev_dir
        except Exception as e:
            print(f"[更新] 备份失败：{e}")
            return None

    @staticmethod
    def write_update_state(status, from_version=None, target_version=None, backup_dir=None):
        try:
            state_file = UpdateManager._get_state_file()
            os.makedirs(os.path.dirname(state_file), exist_ok=True)
            state = {
                "status": status,
                "from_version": from_version,
                "target_version": target_version,
                "backup_dir": backup_dir,
                "timestamp": time.time(),
            }
            with open(state_file, "w", encoding="utf-8") as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[更新] 写状态失败：{e}")
            return False

    @staticmethod
    def read_update_state():
        state_file = UpdateManager._get_state_file()
        if not os.path.exists(state_file):
            return None
        try:
            with open(state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    @staticmethod
    def clear_update_state():
        try:
            state_file = UpdateManager._get_state_file()
            if os.path.exists(state_file):
                os.remove(state_file)
        except Exception:
            pass

    @staticmethod
    def create_rollback_script():
        """在程序目录生成回滚到上一版本.bat"""
        try:
            app_dir = UpdateManager._get_app_dir()
            prev_dir = os.path.join(UpdateManager._get_backup_root(), "prev_version")
            if not os.path.exists(prev_dir):
                print("[更新] 备份目录不存在，跳过回滚脚本生成")
                return None

            bat_path = os.path.join(app_dir, "回滚到上一版本.bat")
            bak_name = UpdateManager.BACKUP_DIRNAME   # 回滚时就地覆盖，得把备份文件夹本身排除掉，别自己拷自己
            content = f"""@echo off
    chcp 65001 >nul
    echo 正在回滚 PickOS 到上一版本...
    taskkill /f /im PickOS.exe >nul 2>&1
    timeout /t 2 /nobreak >nul
    if not exist "{prev_dir}" (
        echo 备份目录不存在，无法回滚。
        pause
        exit /b 1
    )
    robocopy "{prev_dir}" "{app_dir}" /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /XD "{app_dir}\\{bak_name}" /NFL /NDL /NJH /NJS
    rem robocopy 返回码 0~7 都算成功，8 及以上才是真出了错，别照搬老脚本拿 1 当失败
    if errorlevel 8 (
        echo 回滚过程中出现错误，请检查文件权限。
        pause
        exit /b 1
    )
    echo 回滚完成，正在启动 PickOS...
    start "" "{app_dir}\\PickOS.exe"
    exit
    """
            with open(bat_path, "w", encoding="gbk") as f:
                f.write(content)
            print(f"[更新] 已生成回滚脚本：{bat_path}")
            return bat_path
        except Exception as e:
         
            print(f"[更新] 生成回滚脚本失败：{e}")
            return None

    @staticmethod
    def download_and_apply(url, progress_callback=None):
        """下载、解压并生成覆盖脚本"""
        try:
            temp_dir = os.path.join(os.environ["TEMP"], "PickOS_Update")
            zip_path = os.path.join(temp_dir, "update.zip")
            
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            os.makedirs(temp_dir)

            #多镜像依次尝试
            response = None
            last_err = None
            used_url = None

            for try_url in UpdateManager._mirror_urls(url):
                try:
                    print(f"[更新] 尝试下载源：{try_url}")
                    context = ssl.create_default_context(cafile=certifi.where())
                    req = urllib.request.Request(
                        try_url,
                        headers={'User-Agent': 'PickOS-Updater'}
                    )
                    response = urllib.request.urlopen(
                        req, timeout=20, context=context
                    )
                    used_url = try_url
                    print(f"[更新] 已连接：{try_url}")
                    break
                except Exception as e:
                    print(f"[更新] 此源失败，换下一个：{e}")
                    last_err = e
                    # SSL 证书问题，用不校验的上下文再试一次这个源
                    if "SSL" in str(e) or "CERTIFICATE" in str(e):
                        try:
                            context = ssl._create_unverified_context()
                            req = urllib.request.Request(
                                try_url,
                                headers={'User-Agent': 'PickOS-Updater'}
                            )
                            response = urllib.request.urlopen(
                                req, timeout=20, context=context
                            )
                            used_url = try_url
                            print(f"[更新] 忽略证书后连接成功：{try_url}")
                            break
                        except Exception as e2:
                            print(f"[更新] 忽略证书仍失败：{e2}")
                            last_err = e2
                    continue

            if response is None:
                # 所有源全部失败
                raise last_err if last_err else Exception("所有下载源均不可用")

            with response as res, open(zip_path, 'wb') as out_file:
                total_size = int(res.info().get('Content-Length', 0))
                downloaded = 0
                chunk_size = 1024 * 1024  # 1MB
                while True:
                    chunk = res.read(chunk_size)
                    if not chunk:
                        break
                    out_file.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size > 0:
                        progress_callback(int(downloaded / total_size * 100))
            
            # 解压
            extract_dir = os.path.join(temp_dir, "extracted")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # 找到解压后的实际 exe 目录
            app_dir = extract_dir
            for root, dirs, files in os.walk(extract_dir):
                if "PickOS.exe" in files:
                    app_dir = root
                    break

            # 生成更新脚本
            current_dir = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
            bat_path = os.path.join(temp_dir, "updater.bat")
            
            bat_content = f"""@echo off
chcp 65001 >nul
timeout /t 2 /nobreak >nul
:waitloop
tasklist | find /i "PickOS.exe" >nul
if not errorlevel 1 (
    timeout /t 1 /nobreak >nul
    goto waitloop
)

cd /d "{current_dir}"
for /d %%i in ("*") do (
    if /i not "%%~ni"=="user" if /i not "%%~ni"=="PickOS_Backup" rd /s /q "%%i"
)
for %%i in ("*") do (
    if /i not "%%~nxi"=="PickOS.exe" del /q "%%i"
)

xcopy "{app_dir}\\*" "{current_dir}\\" /E /H /Y /Q
start "" "{current_dir}\\PickOS.exe"
timeout /t 2 /nobreak >nul
rd /s /q "{temp_dir}"
exit
"""
            with open(bat_path, "w", encoding="gbk") as f:
                f.write(bat_content)

            return bat_path
        except Exception as e:
            print(f"下载更新失败: {e}")
            return None

    @staticmethod
    def restart_and_apply(bat_path):
        """执行批处理脚本并退出程序"""
        try:
            subprocess.Popen(["cmd.exe", "/c", bat_path], creationflags=0x08000000) 
            QApplication.quit()
            sys.exit(0)
        except Exception as e:
            print(f"启动更新脚本失败: {e}")
