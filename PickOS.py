#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PickOS 班级管理系统 v7.0.0.120 · 程序入口

原单文件源码拆分后的装配点：
    app/    基础设施（配置、路径、system 资源、主题、单实例、自动更新、启动流程）
    core/   业务逻辑（名单、成绩、导入导出、等级经验、成就、备份、存储分析）
    ui/     界面（主窗口、页面、对话框、控件与动画）

运行：python PickOS.py
打包：仍以本文件为唯一入口，其余模块按 import 关系被自动收集。
system 文件夹（用户协议、隐私政策、使用说明、图标）位置不变，依旧在程序根目录下。
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


import app.main  
