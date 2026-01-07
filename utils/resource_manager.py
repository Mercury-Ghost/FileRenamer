# -*- coding: utf-8 -*-
"""
资源路径管理
处理开发和打包环境下的资源路径问题
"""

import sys
import os
from pathlib import Path

def resource_path(relative_path):
    """
    获取资源的绝对路径
    适用于开发环境和PyInstaller打包后
    
    Args:
        relative_path: 相对路径
        
    Returns:
        绝对路径字符串
    """
    try:
        # PyInstaller创建的临时文件夹
        base_path = sys._MEIPASS
    except Exception:
        # 开发环境
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

def get_script_dir():
    """
    获取脚本所在目录
    
    Returns:
        脚本目录的Path对象
    """
    if getattr(sys, 'frozen', False):
        # 如果是打包后的程序
        return Path(sys.executable).parent
    else:
        # 如果是开发环境
        return Path(__file__).parent.parent  # 返回项目根目录