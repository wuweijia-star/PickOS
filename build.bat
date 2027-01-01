@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
title PickOS 打包工具（拆分版 · onedir）
cd /d "%~dp0"

echo ============================================
echo    PickOS 班级管理系统 - 打包工具（拆分版）
echo    模式：onedir  ·  入口：PickOS.py
echo ============================================
echo.

:: ============ 配置区 ============
set "APP_NAME=PickOS"
set "MAIN_FILE=PickOS.py"
set "SYSTEM_DIR=system"
:: ================================

:: ---- 1. 自动检测 Python ----
echo [1/5] 检测 Python...
set "PYTHON_CMD="
py -3.12 --version >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=py -3.12"
if not defined PYTHON_CMD (
    python --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
    py --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=py"
)
if not defined PYTHON_CMD (
    echo [错误] 未检测到可用的 Python
    pause
    exit /b 1
)
echo 使用 Python：%PYTHON_CMD%
%PYTHON_CMD% --version
echo.

:: ---- 2. 检查入口文件 ----
if not exist "%MAIN_FILE%" (
    echo [错误] 找不到入口文件 %MAIN_FILE%
    pause
    exit /b 1
)
echo 入口文件：%MAIN_FILE%
echo.

:: ---- 3. 安装依赖 ----
echo [2/5] 检查并安装依赖...
set "PKGS=PyQt6 PyQt6-Fluent-Widgets pandas openpyxl psutil certifi darkdetect lunardate pyinstaller"
%PYTHON_CMD% -m pip install %PKGS% -i https://pypi.org/simple/
if errorlevel 1 (
    echo [提示] 官方源失败，改用清华镜像重试...
    %PYTHON_CMD% -m pip install %PKGS% -i https://pypi.tuna.tsinghua.edu.cn/simple
)
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)

echo 验证依赖与模块...
%PYTHON_CMD% -c "import PyQt6, qfluentwidgets, pandas, openpyxl, certifi, psutil; import app, core, ui; print('[OK] 依赖与模块正常')"
if errorlevel 1 (
    echo [错误] 依赖或模块导入失败
    pause
    exit /b 1
)
echo.

:: ---- 4. 清理旧构建 ----
echo [3/5] 清理旧构建...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "%APP_NAME%.spec" del /q "%APP_NAME%.spec"
echo.

:: ---- 5. 图标自动查找 ----
set "ICON_FILE="
if exist "system\icon.ico" set "ICON_FILE=system\icon.ico"
if not defined ICON_FILE if exist "system\PickOS.ico" set "ICON_FILE=system\PickOS.ico"
if not defined ICON_FILE if exist "system\app.ico" set "ICON_FILE=system\app.ico"
if not defined ICON_FILE if exist "icon.ico" set "ICON_FILE=icon.ico"
if not defined ICON_FILE if exist "PickOS.ico" set "ICON_FILE=PickOS.ico"

set "ICON_ARG="
if defined ICON_FILE (
    set "ICON_ARG=--icon=%ICON_FILE%"
    echo 使用图标：%ICON_FILE%
) else (
    echo [提示] 未找到图标，使用默认图标
)
echo.

:: ---- 6. 打包 ----
echo [4/5] 开始打包（约 3-8 分钟）...
echo.

%PYTHON_CMD% -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --windowed ^
    --onedir ^
    --name "%APP_NAME%" ^
    --paths "." ^
    !ICON_ARG! ^
    --collect-all qfluentwidgets ^
    --collect-submodules app ^
    --collect-submodules core ^
    --collect-submodules ui ^
    --collect-data pandas ^
    --collect-data numpy ^
    --collect-data certifi ^
    --collect-submodules openpyxl ^
    --collect-submodules psutil ^
    --hidden-import=PyQt6.QtSvg ^
    --hidden-import=PyQt6.QtSvgWidgets ^
    --hidden-import=PyQt6.QtNetwork ^
    --hidden-import=PyQt6.QtPrintSupport ^
    --hidden-import=darkdetect ^
    --hidden-import=lunardate ^
    --hidden-import=winreg ^
    --hidden-import=ctypes ^
    --hidden-import=ctypes.wintypes ^
    --hidden-import=sqlite3 ^
    "%MAIN_FILE%"

if errorlevel 1 (
    echo.
    echo [错误] 打包失败
    echo 如果闪退，请把 --windowed 临时改成 --console 重打一次看报错
    pause
    exit /b 1
)

:: ---- 7. 复制 system 资源到 exe 同级目录 ----
echo.
echo [5/5] 复制 system 资源...
if exist "%SYSTEM_DIR%" (
    if not exist "dist\%APP_NAME%\%SYSTEM_DIR%" mkdir "dist\%APP_NAME%\%SYSTEM_DIR%"
    xcopy "%SYSTEM_DIR%\*" "dist\%APP_NAME%\%SYSTEM_DIR%\" /E /I /Y /Q >nul
    echo 已复制 %SYSTEM_DIR%\ 到 dist\%APP_NAME%\%SYSTEM_DIR%\
) else (
    echo [提示] 未找到 %SYSTEM_DIR%\ 文件夹，跳过复制
)

if not exist "dist\%APP_NAME%\%APP_NAME%.exe" (
    echo [错误] 未生成 %APP_NAME%.exe
    pause
    exit /b 1
)
echo.

echo ============================================
echo    打包完成
echo    目录：dist\%APP_NAME%\
echo    EXE ：dist\%APP_NAME%\%APP_NAME%.exe
echo ============================================
echo.
echo [打包后自检]
echo   1. 把 dist\%APP_NAME%\ 整个复制到别的空目录，双击 exe 测试
echo   2. 确认 dist\%APP_NAME%\system\ 存在（图标/协议文档靠它）
echo   3. 测试：启动、首页、录积分、导出、主题切换、关于页彩蛋、检查更新
echo   4. 分发时把整个 dist\%APP_NAME%\ 文件夹打包发给别人
echo.

choice /c YN /m "是否立即打开输出目录"
if errorlevel 2 goto :end
if errorlevel 1 explorer "dist\%APP_NAME%"

:end
pause
endlocal