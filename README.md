# ☁️ 云边记事

一款基于 PyQt5 的日程管理工具，包含日历视图、任务管理与趣味轮盘抽取功能。

## 功能
- 日历视图（日期、节日、二十四节气）
- 任务管理（新增、编辑、完成、删除）
- 主题切换与背景图
- 轮盘抽取（支持不放回模式）

## 运行
1. 安装依赖：双击  安装依赖.bat
2. 启动程序：双击  启动.bat  或运行  python main.py

## 打包
使用 PyInstaller 目录版打包：

```
pyinstaller --clean --noconsole --onedir --name="云边记事" main.py
```

打包后目录在 dist/云边记事

## 目录结构
- main.py：主程序
- database.py：SQLite 数据层
- lunar_calendar.py：农历与节气
- themes.py：主题配置
- notebook.db：本地数据
