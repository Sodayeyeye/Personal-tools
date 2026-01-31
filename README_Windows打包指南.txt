=====================================
   Windows 打包成 EXE 文件指南
=====================================

【准备工作】

1. 安装 Python 3.9+
   下载地址：https://www.python.org/downloads/
   安装时务必勾选 "Add Python to PATH"

2. 打开命令提示符（CMD）或 PowerShell
   Win+R 输入 cmd 回车


【安装依赖】

在命令行中执行：

pip install PyQt5 pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple


【打包命令】

进入本文件夹目录，执行：

cd 你的文件夹路径
pyinstaller --onedir --windowed --name "日程管理" --noconfirm main.py


【打包结果】

打包完成后，在 dist 文件夹中会生成：
dist/
└── 日程管理/
    ├── 日程管理.exe    ← 双击运行
    └── ...其他依赖文件

将整个「日程管理」文件夹复制给别人即可使用。


【可选：单文件打包】

如果想生成单个 exe 文件（体积较大，启动稍慢）：

pyinstaller --onefile --windowed --name "日程管理" main.py


【常见问题】

Q: 提示 pip 不是内部命令
A: Python 安装时没勾选 Add to PATH，重新安装并勾选

Q: 打包后运行闪退
A: 在命令行中运行 exe 查看错误信息

Q: 杀毒软件报警
A: PyInstaller 打包的程序可能被误报，添加信任即可

=====================================
