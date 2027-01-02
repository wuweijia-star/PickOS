# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""配置读写：config.json、自定义科目、模板与路径设置"""
import json
import os
import time

def _make_default_config():
    """返回一份全新的默认配置"""
    from app.constants import DEFAULT_STUDENT_EXCEL, DEFAULT_SUBJECTS
    return {
        "student_file": DEFAULT_STUDENT_EXCEL,
        "template_file": "",
        "last_export_month": "",
        "default_discount": 100,
        "default_category": "日常",
        "show_boot_animation": True,
        "install_time": time.time(),
        "backup_dir": "backups",
        "max_backups": 10,
        "last_backup_date": "",
        "custom_reasons": [
            {"name": "迟到", "type": "-", "score": 2},
            {"name": "早退", "type": "-", "score": 2},
            {"name": "卫生", "type": "-", "score": 1},
            {"name": "纪律", "type": "-", "score": 1},
            {"name": "作业", "type": "-", "score": 2},
            {"name": "课堂表现", "type": "+", "score": 2},
        ],
        "last_input_category": "日常",
        "last_input_reason": "",
        "last_input_discount": "100",
        "fix_params_serial": False,
        "enable_reason_number_shortcut": True,
        "countdown_events": [],
        "selected_countdown_index": -1,
        "overview_top_n": 5,
        "overview_rank_by": "赋分班名",
        "total_records_count": 0,
        "total_experience": 0,
        "today_experience": 0,
        "last_experience_date": "",
        "sign_in_streak": 0,
        "last_sign_in_date": "",
        "online_seconds_today": 0,
        "last_online_update": 0.0,
        "last_device_day": "",
        "achievements": {},
        "device_total_days_recorded": 0,
        "import_count": 0,
        "export_count": 0,
        "backup_count": 0,
        "recent_records_limit": 100,
        "auto_check_update": True,
        "last_update_check_date": "",   # 记住自动查更的那天，一天一次就好，别老去麻烦人家服务器
        "enable_progress_animation": True,
        "enable_particle_effect": True,
        "enable_click_particle_effect": True,
        "enable_drag_particle_effect": True,
        "enable_scroll_particle_effect": True,
        "enable_nav_animation": True,
        "theme_mode": "light",
        "theme_bg": "#16161E",
        "theme_fg": "#E0E0E0",
        "export_keep_counts": {
            "班级积分月度汇总": 5,
            "成绩总览对比": 5,
            "其它": 5,
        },
        "backup_keep_counts": {
            "备份-积分记录": 5,
            "名单备份": 5,
            "积分记录": 5,
            "其它": 5,
        },
       
        "custom_subjects": [dict(s) for s in DEFAULT_SUBJECTS],
        "password_enabled": False,
        "password_hash": "",
        "anti_peek_enabled": False,
        "smart_unlock_enabled": False,
        "smart_unlock_device": [],
        "onboarding_completed": False,
    }
#配置文件管理
def load_config():
    from app.constants import CONFIG_JSON
    default = _make_default_config()
    if os.path.exists(CONFIG_JSON):
        try:
            with open(CONFIG_JSON, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            for k, v in default.items():
                if k not in cfg:
                    cfg[k] = v
            if cfg.get("install_time", 0) < 1700000000:
                cfg["install_time"] = time.time()

          
            dev = cfg.get("smart_unlock_device", [])
            if isinstance(dev, dict):
                dev = [dev] if dev and dev.get("serial") else []
            elif not isinstance(dev, list):
                dev = []

            clean = []
            seen = set()
            for d in dev:
                if not isinstance(d, dict) or not d.get("serial"):
                    continue
                s = str(d.get("serial", "")).strip().upper()
                if s and s not in seen:
                    seen.add(s)
                    clean.append(d)
            cfg["smart_unlock_device"] = clean[:3]
            return cfg
        except:
            return default
    return default
def save_config(cfg):
    """原子写，先写 .tmp 再替换，半路断电也不会写出个坏 json，机智如我"""
    from app.constants import CONFIG_JSON
    tmp_path = CONFIG_JSON + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, CONFIG_JSON)   # 原子替换
    except Exception as e:
     
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass
        with open(CONFIG_JSON, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
def get_custom_subjects():
    """每项name是科目名，use_assign是是否使用赋分列"""
    from app.constants import DEFAULT_SUBJECTS
    try:
        cfg = load_config()
    except Exception:
        return [dict(s) for s in DEFAULT_SUBJECTS]

    subjects = cfg.get("custom_subjects", None)
    if not isinstance(subjects, list) or not subjects:
        return [dict(s) for s in DEFAULT_SUBJECTS]

    clean = []
    seen = set()
    for s in subjects:
        if isinstance(s, dict) and s.get("name"):
            name = str(s["name"]).strip()
            if name and name not in seen:
                seen.add(name)
                clean.append({
                    "name": name,
                    "use_assign": bool(s.get("use_assign", False)),
                })
        elif isinstance(s, str) and s.strip():
            name = s.strip()
            if name not in seen:
                seen.add(name)
                clean.append({"name": name, "use_assign": False})
    return clean if clean else [dict(s) for s in DEFAULT_SUBJECTS]
def resolve_subject_column(subject, df_columns):
    """根据科目配置和实际数据列"""
    if not subject:
        return None
    name = subject.get("name", "")
    if not name:
        return None
    if subject.get("use_assign"):
        assign_col = f"{name}赋分"
        if assign_col in df_columns:
            return assign_col
    if name in df_columns:
        return name
    return None
def read_config():
    from app.constants import DEFAULT_STUDENT_EXCEL
    cfg = load_config()
    return cfg.get("student_file", DEFAULT_STUDENT_EXCEL)
def save_config_path(path):
    cfg = load_config()
    cfg["student_file"] = path
    save_config(cfg)
def read_template_config():
    cfg = load_config()
    return cfg.get("template_file", "")
def save_template_config(path):
    cfg = load_config()
    cfg["template_file"] = path
    save_config(cfg)
