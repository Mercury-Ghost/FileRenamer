# -*- coding: utf-8 -*-
"""
动画标签页部件
支持滑块动画效果的标签页
"""

from PyQt5.QtWidgets import QTabWidget, QWidget
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, QRect, QTimer, Qt
from PyQt5.QtGui import QColor

class EnhancedAnimatedTabWidget(QTabWidget):
    """增强的动画标签页部件"""
    
    def __init__(self, parent=None):
        """
        初始化动画标签页部件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.parent = parent
        self.slider = QWidget(self)
        self.slider_animation = QPropertyAnimation(self.slider, b"geometry")
        self.slider_animation.setEasingCurve(QEasingCurve.OutCubic)
        
        self.init_slider()
        
    def init_slider(self):
        """初始化滑块"""
        if self.parent and hasattr(self.parent, 'settings'):
            accent_color = self.parent.settings.get('accent_color', '#3498db')
        else:
            accent_color = '#3498db'
            
        self.slider.setStyleSheet(f"""
            background-color: {accent_color};
            border-radius: 0px;
        """)
        
        # 初始隐藏
        self.slider.hide()
        
        # 连接信号
        self.currentChanged.connect(self.on_tab_changed)
        
    def showEvent(self, event):
        """显示事件"""
        super().showEvent(event)
        
        # 延迟初始化滑块位置
        QTimer.singleShot(100, self.initialize_slider)
        
    def initialize_slider(self):
        """初始化滑块位置"""
        if not self.slider.isVisible():
            index = self.currentIndex()
            if index >= 0 and self.count() > 0:
                self.update_slider_position(index, animate=False)
                self.slider.show()
                
    def resizeEvent(self, event):
        """调整大小事件"""
        super().resizeEvent(event)
        
        # 更新滑块位置
        if self.slider.isVisible():
            self.update_slider_position(self.currentIndex(), animate=False)
            
    def on_tab_changed(self, index):
        """标签页改变事件"""
        if index < 0 or index >= self.count():
            return
            
        # 检查是否启用动画
        if self.parent and self.parent.settings.get('tab_animation', True):
            self.animate_to_tab(index)
        else:
            self.update_slider_position(index, animate=False)
            
    def animate_to_tab(self, index):
        """动画切换到指定标签页"""
        if index < 0 or index >= self.count():
            return
            
        tab_rect = self.tabBar().tabRect(index)
        slider_height = 2
        
        # 目标位置 - 转换为整数
        target_x = int(tab_rect.x())
        target_width = int(tab_rect.width()) - 1  # 减少1像素宽度
        
        # 当前滑块位置
        current_rect = self.slider.geometry()
        
        # 如果滑块不可见，从当前标签页开始
        if not self.slider.isVisible() or current_rect.width() == 0:
            current_index = self.currentIndex()
            if current_index >= 0:
                current_tab_rect = self.tabBar().tabRect(current_index)
                current_rect = QRect(
                    int(current_tab_rect.x()),
                    self.tabBar().height() - slider_height,
                    int(current_tab_rect.width()),
                    slider_height
                )
            else:
                current_rect = QRect(target_x, self.tabBar().height() - slider_height, 0, slider_height)
        
        # 设置动画速度
        if self.parent:
            speed_setting = self.parent.settings.get('animation_speed', '中')
        else:
            speed_setting = '中'
            
        speed_map = {'慢': 800, '中': 500, '快': 300, '实时': 0}
        duration = speed_map.get(speed_setting, 500)
        
        if duration == 0:
            self.update_slider_position(index, animate=False)
            return
            
        # 确保滑块可见
        if not self.slider.isVisible():
            self.slider.show()
            
        # 设置并启动动画
        self.slider_animation.stop()
        self.slider_animation.setDuration(duration)
        self.slider_animation.setStartValue(current_rect)
        self.slider_animation.setEndValue(QRect(
            target_x,
            self.tabBar().height() - slider_height,
            target_width,
            slider_height
        ))
        self.slider_animation.start()
        
    def update_slider_position(self, index, animate=True):
        """更新滑块位置"""
        if index < 0 or index >= self.count():
            return
            
        if animate and self.parent and self.parent.settings.get('tab_animation', True):
            self.animate_to_tab(index)
        else:
            tab_rect = self.tabBar().tabRect(index)
            slider_height = 2
            
            # 转换为整数，减少1像素宽度
            x = int(tab_rect.x())
            width = int(tab_rect.width()) - 1
            
            self.slider.setGeometry(
                x,
                self.tabBar().height() - slider_height,
                width,
                slider_height
            )
            
            if not self.slider.isVisible():
                self.slider.show()
                
    def update_slider_style(self, accent_color):
        """更新滑块样式"""
        self.slider.setStyleSheet(f"""
            background-color: {accent_color};
            border-radius: 0px;
        """)
    
    def set_accent_color(self, accent_color):
        """
        设置强调色
        
        Args:
            accent_color: 强调色
        """
        self.update_slider_style(accent_color)
    
    def get_slider_info(self):
        """
        获取滑块信息
        
        Returns:
            dict: 滑块信息
        """
        return {
            'is_visible': self.slider.isVisible(),
            'geometry': self.slider.geometry(),
            'animation_running': self.slider_animation.state() == QPropertyAnimation.Running
        }