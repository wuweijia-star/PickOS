# -*- coding: utf-8 -*-
# PickOS 班级管理系统 v6.6.0.300  ·  GPLv3  ·  Copyright (C) 2026 wuweijia-star
"""全局配置、路径常量、系统元信息、可选依赖探测与运行期状态"""
from datetime import datetime
import os
import time
import re





# -*- coding: utf-8 -*-
#
# PickOS 班级管理系统
# Copyright (C) 2026 wuweijia-star  ·  GPLv3
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
#其实上面这些洋文按看不懂，他们让我开源的话就这样写的
#话说真的会有人认真看吗
#
import os
import time
from datetime import datetime


# 全局配置
USER_DIR = "user"                     # 用户数据根目录
DATA_DIR = os.path.join(USER_DIR, "data")       # 数据文件夹
EXPORT_DIR = os.path.join(USER_DIR, "exports")  # 导出文件夹
BACKUP_DIR = os.path.join(USER_DIR, "backups")  # 备份文件夹
# 成绩导入数据持久化文件
CURRENT_SCORES_FILE = os.path.join(DATA_DIR, "current_scores.csv")   # 本次考试
PREVIOUS_SCORES_FILE = os.path.join(DATA_DIR, "previous_scores.csv") # 上次考试
CONFIG_JSON = os.path.join(DATA_DIR, "config.json")
CUSTOM_LISTS_FILE = os.path.join(DATA_DIR, "custom_lists.json")
DEFAULT_STUDENT_EXCEL = os.path.join(DATA_DIR, "全班名单.xlsx")
CLASS_LIST_FILE = os.path.join(DATA_DIR, "班级名单.xlsx")
DATA_CSV = os.path.join(DATA_DIR, "班级积分记录.csv")
INSTALL_TIME_STR = "2026-05-01 18:00:00"
INSTALL_TIMESTAMP = time.mktime(time.strptime(INSTALL_TIME_STR, "%Y-%m-%d %H:%M:%S"))


#默认配置
DEFAULT_SUBJECTS = [
    {"name": "语文", "use_assign": False},
    {"name": "数学", "use_assign": False},
    {"name": "英语", "use_assign": False},
    {"name": "物理", "use_assign": False},
    {"name": "化学", "use_assign": True},
    {"name": "生物", "use_assign": True},
]

#系统元信息

SYSTEM_NAME      = "PickOS 班级管理系统"
SYSTEM_VERSION   = "v7.0.0.120"          
SYSTEM_AUTHOR    = "wuweijia-star"       
SYSTEM_CONTACT   = "2892065430@qq.com"   
SYSTEM_WEBSITE   = "https://wuweijia-star.github.io/PickOS"   # 我自己的官网，页面是一点点抠出来的，欢迎随便逛
SYSTEM_LICENSE   = "GPLv3"               
# 版权年份不写死了：起始年 2026，跨到新年份会自动变成
# 不然每年都得记得回来改一遍，我这记性是真的靠不住
_COPYRIGHT_START_YEAR = 2026
SYSTEM_YEAR      = str(_COPYRIGHT_START_YEAR) if datetime.now().year <= _COPYRIGHT_START_YEAR \
                   else f"{_COPYRIGHT_START_YEAR}-{datetime.now().year}"
CURRENT_VERSION  = SYSTEM_VERSION
COPYRIGHT_UI     = f"Copyright © {SYSTEM_YEAR} {SYSTEM_AUTHOR}  ·  {SYSTEM_LICENSE}"
COPYRIGHT_C      = f"Copyright (C) {SYSTEM_YEAR} {SYSTEM_AUTHOR}  ·  {SYSTEM_LICENSE}"
def _get_major_version() -> int:
    """从 SYSTEM_VERSION 取主版本号，解析失败返回 0。
    兼容 v7.0.0.100 / 7.0.0.100 等写法，取第一段数字。"""
    try:
        nums = re.findall(r"\d+", str(SYSTEM_VERSION))
        return int(nums[0]) if nums else 0
    except (ValueError, IndexError, TypeError):
        return 0

# system 资源目录：用户协议 / 隐私政策 / 使用说明 / 图标 统一从这里读取
# 全部由本地读取，程序里不保留联网拉取和内置兜底文本，改文案换图标都不用重新打包

SYSTEM_DIR_NAME = 'system'          # 根目录下存放系统资源的文件夹名

# 各类文档在 system 文件夹里允许的文件名（按顺序找，找到第一个就用）
EULA_DOC_NAMES = ('EULA.md', 'EULA.txt', '用户协议.md', '用户协议.txt')
PRIVACY_DOC_NAMES = ('PRIVACY.md', 'PRIVACY.txt', '隐私政策.md', '隐私政策.txt')
USER_GUIDE_DOC_NAMES = ('USER_GUIDE.md', 'USER_GUIDE.txt',
                        '使用说明.md', '使用说明.txt',
                        '使用指南.md', '使用指南.txt')

# 开源许可同样从 system 文件夹读取，不再联网拉取 GitHub
LICENSE_DOC_NAMES = ('LICENSE', 'LICENSE.txt', 'LICENSE.md', '开源许可.txt')
# 图标允许的文件名（QPixmap 能直接解析的位图/图标格式）
SYSTEM_ICON_NAMES = ('icon.png', 'icon.ico', 'icon.jpg', 'icon.jpeg', 'icon.bmp',
                     'app.ico', 'app.png', 'logo.png', 'logo.ico',
                     'PickOS.ico', 'PickOS.png', '图标.png', '图标.ico')

# 本来是个 bool，用 dict 是为了能在函数里改值
# 改成 bool 得用 global，试过，编译器报错一堆，就这个方案最省事
POST_BOOT_READY = {"value": False}
def get_main_window():
    """获取主窗口实例"""
    from PyQt6.QtWidgets import QApplication
    return getattr(QApplication.instance(), 'main_window', None)

# 首页
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
import time
from datetime import datetime
