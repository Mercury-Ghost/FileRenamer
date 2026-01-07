#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量重命名文件工具 - 主程序入口
版本: 2.3
作者: Mercury
"""

import sys
import os
import platform
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from utils.resource_manager import resource_path
from core.main_window import FileRenamerGUIAdvanced

def main():
    """主函数"""
    # 预加载优化 - 仅在 Windows 上执行
    if platform.system() == "Windows":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FileRenamer.Tool.v2.3")
        except Exception as e:
            print(f"Windows 特定优化失败: {e}")
    
    # 创建应用实例
    app = QApplication(sys.argv)
    app.setApplicationName("批量重命名文件工具")
    app.setApplicationVersion("2.3")
    app.setOrganizationName("Mercury")
    
    # 设置高DPI支持
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # 设置应用程序图标
    icon_path = resource_path("resources/icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    else:
        # 尝试其他路径
        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
    
    # 创建并显示主窗口
    window = FileRenamerGUIAdvanced()
    window.show()
    
    # 运行应用
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()