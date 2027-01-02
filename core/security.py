# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""密码哈希、开发者U盘与智能解锁设备识别"""
import hashlib
import os
import sys

def _hash_password(pwd: str, salt: str = "PickOS_2026_v1") -> str:
    """密码哈希SHA-256，无法逆向，忘记后不可找回，固定盐，防君子不防小人，我不想装新包就用这个了"""
    return hashlib.sha256((salt + pwd).encode("utf-8")).hexdigest()

#我自己U盘，别人拿到没用，除非他能改序列号，嘿嘿嘿

DEVELOPER_USB_SERIALS = {"206DE36F"}
DEVELOPER_USB_MARKER = "PickOS_DEVELOPER.key"
def _drive_has_developer_marker(drive_path):
    """检查磁盘根目录是否有开发者标识文件"""
    try:
        marker = os.path.join(drive_path, DEVELOPER_USB_MARKER)
        return os.path.isfile(marker)
    except Exception:
        return False
def is_developer_usb(drive):
    """判断某个可移动磁盘是否为开发者 U 盘"""
    serial = str(drive.get("serial", "")).strip().upper()
    if serial and serial in DEVELOPER_USB_SERIALS:
        return True
    return _drive_has_developer_marker(drive.get("path", ""))
def find_developer_usb():
    """查找当前插入的开发者 U 盘"""
    try:
        for d in get_removable_drives():
            if is_developer_usb(d):
                return d
    except Exception:
        pass
    return None
def find_bound_smart_unlock_device():
    """查找当前插入的、已绑定的普通智能解锁磁盘（要求智能解锁已开启）"""
    from app.config import load_config
    cfg = load_config()
    if not cfg.get("smart_unlock_enabled", False):
        return None
    devices = cfg.get("smart_unlock_device", [])
    if not isinstance(devices, list):
        return None
    expected = {
        str(d.get("serial", "")).strip().upper()
        for d in devices
        if isinstance(d, dict) and d.get("serial")
    }
    if not expected:
        return None
    try:
        for d in get_removable_drives():
            if str(d.get("serial", "")).strip().upper() in expected:
                return d
    except Exception:
        pass
    return None

def clear_saved_usb_data(cfg=None):
    """清除保存的智能解锁 U 盘绑定数据。
    传入 cfg 时只就地修改字典（调用方负责 save_config）；
    不传 cfg 时自动读取并保存配置。
    返回是否发生了清理。
    """
    from app.config import load_config, save_config
    auto_save = cfg is None
    if auto_save:
        cfg = load_config()

    changed = False
    if cfg.get("smart_unlock_enabled", False):
        cfg["smart_unlock_enabled"] = False
        changed = True
    if cfg.get("smart_unlock_device"):
        cfg["smart_unlock_device"] = []
        changed = True

    if auto_save and changed:
        save_config(cfg)
    return changed

def show_smart_unlock_toast(device, is_developer=False):
    """智能解锁成功的统一弹窗，开发者身份还会说声"最高管理员权限"，爽到了"""
    from ui.widgets.neu import _NeuAutoToast
    label = device.get("label", "已绑定的移动磁盘")
    if is_developer:
        text = (
            "智能解锁成功\n"
            f"检测到开发者设备：{label}\n"
            "最高管理员权限"
        )
    else:
        text = f"智能解锁成功\n检测到设备：{label}"
    try:
        toast = _NeuAutoToast(text, duration=1800)
        toast.exec()
    except Exception as e:
        print(f"智能解锁提示显示失败：{e}")
def get_removable_drives():
    """跨平台获取当前挂载的可移动磁盘列表
    返回 [{"path": "E:\\", "label": "U盘", "serial": "1234ABCD", "fs": "FAT32"}, ...]
    """
    drives = []
    if sys.platform.startswith("win"):
        try:
            import ctypes
            import string
            kernel32 = ctypes.windll.kernel32
            bitmask = kernel32.GetLogicalDrives()
            for i, letter in enumerate(string.ascii_uppercase):
                if not (bitmask & (1 << i)):
                    continue
                root = f"{letter}:\\"
                try:
                    # DRIVE_REMOVABLE = 2
                    if kernel32.GetDriveTypeW(root) != 2:
                        continue
                    volume_name = ctypes.create_unicode_buffer(261)
                    fs_name = ctypes.create_unicode_buffer(261)
                    serial = ctypes.c_ulong(0)
                    max_comp = ctypes.c_ulong(0)
                    flags = ctypes.c_ulong(0)
                    ok = kernel32.GetVolumeInformationW(
                        root, volume_name, len(volume_name),
                        ctypes.byref(serial), ctypes.byref(max_comp),
                        ctypes.byref(flags), fs_name, len(fs_name),
                    )
                    if not ok:
                        continue
                    drives.append({
                        "path": root,
                        "label": volume_name.value or "(无标签)",
                        "serial": f"{serial.value:08X}",
                        "fs": fs_name.value or "",
                    })
                except Exception:
                    continue
        except Exception:
            pass
    else:
        # macOS / Linux
        try:
            import psutil
            candidates = []
            if sys.platform == "darwin":
                if os.path.isdir("/Volumes"):
                    for name in os.listdir("/Volumes"):
                        mp = os.path.join("/Volumes", name)
                        if os.path.isdir(mp):
                            candidates.append((mp, name))
            else:  # Linux
                for p in psutil.disk_partitions(all=False):
                    opts = (p.opts or "").lower()
                    if ("removable" in opts
                            or p.device.startswith("/dev/sd")
                            or p.mountpoint.startswith("/media/")
                            or p.mountpoint.startswith("/run/media/")):
                        candidates.append((p.mountpoint,
                                           os.path.basename(p.mountpoint) or p.device))

            for mp, label in candidates:
                try:
                    usage = psutil.disk_usage(mp)
                    # 用总容量（16 位十六进制）作为稳定标识
                    serial = f"{usage.total:016X}"
                    drives.append({
                        "path": mp,
                        "label": label or "(无标签)",
                        "serial": serial,
                        "fs": "",
                    })
                except Exception:
                    continue
        except Exception:
            pass
    return drives
def is_smart_unlock_available():
    """兼容旧接口：开发者 U 盘或已绑定磁盘任一可用即返回 True"""
    return (find_developer_usb() is not None) or (find_bound_smart_unlock_device() is not None)
