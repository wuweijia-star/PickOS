# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""颜色互转、主题预设、主题色读取与 QSS 换色"""
from qfluentwidgets import (
    Theme
)


# 主题系统
def _hex_to_rgb(hex_color):
    h = str(hex_color).strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(ch * 2 for ch in h)
    if len(h) != 6:
        return (22, 22, 30)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return (22, 22, 30)
def _rgb_to_hex(rgb):
    return '#{:02X}{:02X}{:02X}'.format(
        max(0, min(255, int(rgb[0]))),
        max(0, min(255, int(rgb[1]))),
        max(0, min(255, int(rgb[2]))),
    )
def _shift_color(hex_color, delta):
    r, g, b = _hex_to_rgb(hex_color)
    return _rgb_to_hex((r + delta, g + delta, b + delta))
def _is_dark_color(hex_color):
    r, g, b = _hex_to_rgb(hex_color)
    return (r * 0.299 + g * 0.587 + b * 0.114) < 128
THEME_PRESETS = {
    "dark": {
        "bg":          "#16161E",
        "bg_alt":      "#1A1A24",
        "bg_card":     "#1E1E2A",
        "border":      "#2A2A3A",
        "border_light":"#3A3A4A",
        "fg":          "#E0E0E0",
        "fg_bright":   "#F0F0F0",
        "fg_dim":      "#A0A0B0",
    },
    "light": {
        "bg":          "#F0F2F5",
        "bg_alt":      "#FFFFFF",
        "bg_card":     "#E8EAEF",
        "border":      "#C8CAD0",
        "border_light":"#A8AAB0",
        "fg":          "#1A1A24",
        "fg_bright":   "#000000",
        "fg_dim":      "#606070",
    },
}
def get_theme_colors():
    """读取当前主题颜色（含自定义），返回 dict"""
    from app.config import load_config
    try:
        cfg = load_config()
    except Exception:
        return dict(THEME_PRESETS["light"])
    mode = cfg.get("theme_mode", "light")
    if mode == "custom":
        bg = cfg.get("theme_bg", "#16161E") or "#16161E"
        fg = cfg.get("theme_fg", "#E0E0E0") or "#E0E0E0"
        is_dark = _is_dark_color(bg)
        if is_dark:
            bg_alt      = _shift_color(bg, 10)
            bg_card     = _shift_color(bg, 16)
            border      = _shift_color(bg, 25)
            border_light= _shift_color(bg, 40)
            fg_dim      = _shift_color(fg, -60)
            fg_bright   = _shift_color(fg, 20)
        else:
            bg_alt      = _shift_color(bg, -10)
            bg_card     = _shift_color(bg, -18)
            border      = _shift_color(bg, -35)
            border_light= _shift_color(bg, -55)
            fg_dim      = _shift_color(fg, 80)
            fg_bright   = _shift_color(fg, -20)
        return {
            "bg": bg, "bg_alt": bg_alt, "bg_card": bg_card,
            "border": border, "border_light": border_light,
            "fg": fg, "fg_bright": fg_bright, "fg_dim": fg_dim,
        }
    return dict(THEME_PRESETS.get(mode, THEME_PRESETS["light"]))
def get_qfluent_theme():
    """根据当前主题配置返回 qfluentwidgets 的 Theme 枚举"""
    from app.config import load_config
    try:
        cfg = load_config()
    except Exception:
        return Theme.LIGHT
    mode = cfg.get("theme_mode", "light")
    if mode == "light":
        return Theme.LIGHT
    if mode == "custom":
        bg = cfg.get("theme_bg", "#16161E") or "#16161E"
        return Theme.DARK if _is_dark_color(bg) else Theme.LIGHT
    return Theme.DARK
def _replace_theme_colors(template_str):
    """样式表里那些写死的深色，一个个换成当前主题色，看着舒服多了"""
    c = get_theme_colors()
    replacements = [
        ("#16161E", c["bg"]),
        ("#1A1A24", c["bg_alt"]),
        ("#1E1E2A", c["bg_card"]),
        ("#2A2A3A", c["border"]),
        ("#3A3A4A", c["border_light"]),
        ("#5A5A6A", c["border_light"]),
        ("#4A4A5A", c["border_light"]),
        ("#6A6A7A", c["fg_dim"]),
        ("#E0E0E0", c["fg"]),
        ("#F0F0F0", c["fg_bright"]),
        ("#A0A0B0", c["fg_dim"]),
        ("#C0C0D0", c["fg_dim"]),
        ("#D0D0E0", c["fg_dim"]),
        ("#141a2b", c["bg"]),
        ("#0a0d15", c["bg_alt"]),
    ]
    for old, new in replacements:
        template_str = template_str.replace(old, new)
    return template_str
