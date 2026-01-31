@echo off
chcp 65001 >nul
echo ========================================
echo    日程管理 - 安装依赖
echo ========================================
echo.
echo 正在安装 PyQt5，请稍候...
echo.
pip install PyQt5 -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.
echo ========================================
echo 安装完成！现在可以双击"启动.bat"运行程序
echo ========================================
pause
