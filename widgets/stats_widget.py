# -*- coding: utf-8 -*-
"""
统计信息部件
显示文件处理的统计信息
"""

from PyQt5.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QWidget, QGridLayout, 
    QGroupBox, QProgressBar, QHBoxLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor  # 添加QColor导入

class StatsWidget(QWidget):
    """统计信息部件"""
    
    # 定义信号
    stats_updated = pyqtSignal(dict)  # 统计信息更新
    
    def __init__(self, parent=None):
        """
        初始化统计部件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.stat_labels = {}
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 统计卡片网格
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)
        
        # 创建统计卡片
        stats = [
            ("总文件数", "0", "#3498db", "stats_total"),
            ("已处理", "0", "#f39c12", "stats_processed"),
            ("成功", "0", "#2ecc71", "stats_success"),
            ("失败", "0", "#e74c3c", "stats_failed"),
            ("跳过", "0", "#9b59b6", "stats_skipped"),
            ("耗时", "0s", "#1abc9c", "stats_time")
        ]
        
        for i, (title, value, color, name) in enumerate(stats):
            row = i // 3
            col = i % 3
            
            card = self._create_stat_card(title, value, color, name)
            self.stat_labels[title] = card.findChild(QLabel, name)
            stats_grid.addWidget(card, row, col)
        
        layout.addLayout(stats_grid)
        
        # 添加进度条
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(5)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(20)
        
        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        self.progress_label.setAlignment(Qt.AlignCenter)
        
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.progress_label)
        
        layout.addLayout(progress_layout)
        layout.addStretch()
    
    def _create_stat_card(self, title, value, color, name):
        """
        创建统计卡片
        
        Args:
            title: 标题
            value: 值
            color: 颜色
            name: 对象名
            
        Returns:
            QFrame: 统计卡片
        """
        # 降低背景颜色亮度
        card_bg_color = self._darken_color(color, 30)  # 降低亮度30%
        text_color = "#ffffff"  # 文字使用白色
        
        # 如果颜色太亮，使用深色文字
        if self._is_light_color(card_bg_color):
            text_color = "#000000"
        
        card = QFrame()
        card.setFrameStyle(QFrame.NoFrame)  # 移除卡片边框
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {card_bg_color};
                border-radius: 8px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题 - 移除背景色设置，让标签透明
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"""
            font-size: 12pt; 
            color: {text_color}; 
            font-weight: bold;
            background-color: transparent;  # 设置为透明背景
            border: none;  # 移除边框
        """)
        
        # 值 - 移除背景色设置，让标签透明
        value_label = QLabel(value)
        value_label.setObjectName(name)
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet(f"""
            font-size: 16pt; 
            font-weight: bold;
            color: {text_color};
            background-color: transparent;  # 设置为透明背景
            border: none;  # 移除边框
        """)
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        return card
    
    def _is_light_color(self, hex_color):
        """
        判断颜色是否为亮色
        
        Args:
            hex_color: 十六进制颜色
            
        Returns:
            bool: 是否为亮色
        """
        # 移除#号
        hex_color = hex_color.lstrip('#')
        
        # 转换为RGB
        if len(hex_color) == 3:
            hex_color = ''.join([c*2 for c in hex_color])
        
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        # 计算亮度
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        
        # 如果亮度大于0.5，认为是亮色
        return luminance > 0.5
    
    def _darken_color(self, hex_color, factor=30):
        """
        使颜色变暗
        
        Args:
            hex_color: 十六进制颜色
            factor: 变暗因子 (百分比)
            
        Returns:
            变暗后的颜色
        """
        color = QColor(hex_color)
        return color.darker(100 + factor).name()
    
    def update_stat(self, name, value):
        """
        更新单个统计
        
        Args:
            name: 统计名称
            value: 值
        """
        if name in self.stat_labels:
            self.stat_labels[name].setText(str(value))
            
            # 发射更新信号
            stats = self.get_all_stats()
            self.stats_updated.emit(stats)
    
    def update_stats(self, stats_dict):
        """
        更新多个统计
        
        Args:
            stats_dict: 统计字典
        """
        for name, value in stats_dict.items():
            self.update_stat(name, value)
    
    def get_all_stats(self):
        """
        获取所有统计
        
        Returns:
            dict: 所有统计信息
        """
        stats = {}
        for name, label in self.stat_labels.items():
            stats[name] = label.text()
        return stats
    
    def reset_stats(self):
        """重置统计信息"""
        default_stats = {
            "总文件数": "0",
            "已处理": "0",
            "成功": "0",
            "失败": "0",
            "跳过": "0",
            "耗时": "0s"
        }
        self.update_stats(default_stats)
    
    def show_progress(self, show=True):
        """
        显示/隐藏进度条
        
        Args:
            show: 是否显示
        """
        self.progress_bar.setVisible(show)
        self.progress_label.setVisible(show)
    
    def update_progress(self, value, text=""):
        """
        更新进度条
        
        Args:
            value: 进度值 (0-100)
            text: 进度文本
        """
        self.progress_bar.setValue(value)
        if text:
            self.progress_label.setText(text)
    
    def get_progress_info(self):
        """
        获取进度信息
        
        Returns:
            tuple: (value, text)
        """
        return self.progress_bar.value(), self.progress_label.text()