@echo off
chcp 65001 >nul
cd /d "%~dp0"
pythonw main.py
if errorlevel 1 (
    echo.
    echo 启动失败，请确保已安装Python和依赖
    echo 如未安装依赖，请先运行"安装依赖.bat"
    pause
)
