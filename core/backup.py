# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
# 本文件由原单文件源码按功能模块拆分而来，业务逻辑与原文件一致
"""数据备份管理"""
from datetime import datetime
import glob
import os
import pandas as pd
import shutil


# 备份管理器
class BackupManager:
    def __init__(self, backup_dir="backups", max_backups=10):
        self.backup_dir = backup_dir
        self.max_backups = max_backups
        os.makedirs(self.backup_dir, exist_ok=True)

    def _cleanup_old_backups(self, pattern):
        files = sorted(glob.glob(os.path.join(self.backup_dir, pattern)))
        for old in files[:-self.max_backups]:
            try:
                os.remove(old)
            except Exception:
                pass

    def save_student_backup(self, stu_df):
        try:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"名单备份_{ts}.csv"
            filepath = os.path.join(self.backup_dir, filename)
            backup = stu_df[["学号", "姓名"]].copy()
            backup.to_csv(filepath, index=False, encoding="utf-8-sig")
            self._cleanup_old_backups("名单备份_*.csv")
            return True
        except Exception as e:
            print(f"名单备份失败: {e}")
            return False

    def get_student_backups(self):
        return sorted(glob.glob(os.path.join(self.backup_dir, "名单备份_*.csv")))

    def load_student_backup(self, filepath=None):
        if filepath is None:
            backups = self.get_student_backups()
            if not backups:
                return None
            filepath = backups[-1]
        return self._load_csv_backup(filepath)

    @staticmethod
    def _load_csv_backup(filepath):
        try:
            df = pd.read_csv(filepath, encoding="utf-8-sig")
            if "学号" not in df.columns or "姓名" not in df.columns:
                return None
            df["学号"] = df["学号"].astype(str)
            return df
        except Exception:
            return None

    def backup_score_file(self, source_path):
        today = datetime.now().strftime("%Y%m%d")
        backup_name = f"积分记录_{today}.csv"
        backup_path = os.path.join(self.backup_dir, backup_name)
        if not os.path.exists(backup_path) and os.path.exists(source_path):
            shutil.copy2(source_path, backup_path)
            self._cleanup_old_backups("积分记录_*.csv")
            return True
        return False

    def get_score_backups(self):
        return sorted(glob.glob(os.path.join(self.backup_dir, "积分记录_*.csv")))
