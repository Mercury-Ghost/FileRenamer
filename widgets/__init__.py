# -*- coding: utf-8 -*-
"""
自定义部件模块包
包含动画标签页、文件类型选择部件等
"""

from .animated_tab_widget import EnhancedAnimatedTabWidget
from .filetype_widget import FileTypeWidget
from .stats_widget import StatsWidget

__all__ = [
    'EnhancedAnimatedTabWidget',
    'FileTypeWidget',
    'StatsWidget'
]