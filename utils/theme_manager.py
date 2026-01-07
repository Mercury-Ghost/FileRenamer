# -*- coding: utf-8 -*-
"""
主题管理器
管理深色和浅色主题样式
"""

from PyQt5.QtGui import QColor

class ThemeManager:
    """主题管理器"""
    
    @staticmethod
    def get_theme_stylesheet(theme, accent_color="#3498db", radius=8):
        """
        获取主题样式表
        
        Args:
            theme: 主题名称 ("深色主题" 或 "浅色主题")
            accent_color: 强调色
            radius: 圆角半径
            
        Returns:
            str: 样式表
        """
        if theme == '深色主题':
            return ThemeManager._get_dark_theme_stylesheet(accent_color, radius)
        else:
            return ThemeManager._get_light_theme_stylesheet(accent_color, radius)
    
    @staticmethod
    def _get_dark_theme_stylesheet(accent_color, radius):
        """获取深色主题样式表"""
        darker_accent = ThemeManager.darken_color(accent_color, 20)
        lighter_accent = ThemeManager.lighten_color(accent_color, 20)
        
        return f"""
        QMainWindow {{
            background-color: #1e1e1e;
            color: #ffffff;
        }}
        
        QWidget {{
            color: #ffffff;
            background-color: #1e1e1e;
        }}
        
        QPushButton {{
            background-color: {accent_color};
            color: white;
            border: none;
            border-radius: {radius}px;
            padding: 8px 16px;
            font-weight: bold;
            min-height: 30px;
        }}
        QPushButton:hover {{
            background-color: {darker_accent};
        }}
        QPushButton:pressed {{
            background-color: {ThemeManager.darken_color(accent_color, 40)};
        }}
        QPushButton:disabled {{
            background-color: #555555;
            color: #999999;
        }}
        
        QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {{
            border: 2px solid #444444;
            border-radius: {radius}px;
            padding: 10px;
            background: #2b2b2b;
            color: #ffffff;
            selection-background-color: {accent_color};
            min-height: 45px;
            font-size: 11pt;
        }}
        QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {accent_color};
            background: #333333;
        }}
        
        QGroupBox {{
            font-weight: bold;
            border: 2px solid {darker_accent};
            border-radius: {radius}px;
            padding-top: 20px;
            margin-top: 10px;
            color: #cccccc;
            background-color: #2b2b2b;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 15px;
            padding: 0 10px;
            margin-top: -10px;
            background-color: #1e1e1e;
        }}
        
        QTabWidget::pane {{
            border: 2px solid #444444;
            border-radius: {radius}px;
            background: #2b2b2b;
            margin-top: 5px;
        }}
        QTabBar::tab {{
            padding: 10px 20px;
            background: #2b2b2b;
            color: #aaaaaa;
            border-top-left-radius: {radius}px;
            border-top-right-radius: {radius}px;
            margin-right: 2px;
            border: 1px solid #444444;
            border-bottom: none;
        }}
        QTabBar::tab:selected {{
            background: {accent_color};
            color: white;
            border-color: {accent_color};
        }}
        QTabBar::tab:hover {{
            background: {darker_accent};
            color: white;
        }}
        
        QProgressBar {{
            border: 2px solid #444444;
            border-radius: {radius}px;
            text-align: center;
            color: #ffffff;
            height: 20px;
        }}
        QProgressBar::chunk {{
            background-color: {accent_color};
            border-radius: {radius - 2}px;
        }}
        
        QCheckBox, QRadioButton {{
            spacing: 8px;
            color: #ffffff;
        }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 18px;
            height: 18px;
            border-radius: {radius - 4}px;
        }}
        QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
            background-color: {accent_color};
            border: 2px solid {ThemeManager.darken_color(accent_color, 40)};
        }}
        QCheckBox::indicator:unchecked, QRadioButton::indicator:unchecked {{
            background-color: #2b2b2b;
            border: 2px solid #555555;
        }}
        
        QScrollBar:vertical {{
            background: #2b2b2b;
            width: 12px;
            border-radius: 6px;
        }}
        QScrollBar::handle:vertical {{
            background: #555555;
            border-radius: 6px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {accent_color};
        }}
        
        QStatusBar {{
            background-color: #2b2b2b;
            border-top: 1px solid #444444;
            color: #aaaaaa;
        }}
        
        QMenuBar {{
            background-color: #2b2b2b;
            color: #ffffff;
        }}
        QMenuBar::item {{
            padding: 6px 12px;
            border-radius: {radius - 4}px;
        }}
        QMenuBar::item:selected {{
            background-color: {accent_color};
        }}
        
        QMenu {{
            background-color: #2b2b2b;
            color: #ffffff;
            border: 1px solid #444444;
            border-radius: {radius}px;
        }}
        QMenu::item {{
            padding: 6px 24px 6px 20px;
        }}
        QMenu::item:selected {{
            background-color: {accent_color};
            color: white;
        }}
        
        QLabel {{
            color: #ffffff;
            background-color: transparent;
        }}
        
        QScrollArea {{
            background-color: #1e1e1e;
            border: none;
        }}
        
        QDialog {{
            background-color: #2b2b2b;
            color: #ffffff;
        }}
        
        QFontComboBox, QSlider {{
            background-color: #2b2b2b;
        }}
        QSlider::groove:horizontal {{
            background-color: #555555;
            height: 6px;
            border-radius: 3px;
        }}
        QSlider::handle:horizontal {{
            background-color: {accent_color};
            border: 2px solid #2b2b2b;
            width: 18px;
            height: 18px;
            margin: -6px 0;
            border-radius: 9px;
        }}
        QSlider::handle:horizontal:hover {{
            background-color: {lighter_accent};
        }}
        
        /* 工具栏特殊样式 */
        #log_toolbar {{
            background-color: #2b2b2b;
            border: none;
        }}
        
        #log_toolbar QPushButton {{
            background-color: {accent_color};
            color: white;
            border: none;
            border-radius: {radius}px;
            padding: 6px 12px;
            font-weight: bold;
            min-height: 28px;
        }}
        
        #log_toolbar QPushButton:hover {{
            background-color: {darker_accent};
        }}
        
        /* 日志过滤器容器样式 */
        #log_filter_container {{
            background-color: #2b2b2b;
        }}
        
        #log_filter_label {{
            color: #ffffff;
            background-color: #2b2b2b;
        }}
        
        #log_toolbar QComboBox {{
            border: 1px solid #555555;
            border-radius: {radius - 2}px;
            padding: 4px 8px;
            background: #3c3f41;
            color: #ffffff;
            min-height: 28px;
        }}
        
        /* 统计卡片样式 */
        .stat-card {{
            background-color: #2b2b2b;
            border: 2px solid {accent_color};
            border-radius: {radius}px;
        }}
        
        .stat-card QLabel {{
            color: {accent_color};
            background-color: transparent;
        }}
        """
    
    @staticmethod
    def _get_light_theme_stylesheet(accent_color, radius):
        """获取浅色主题样式表"""
        darker_accent = ThemeManager.darken_color(accent_color, 15)
        lighter_accent = ThemeManager.lighten_color(accent_color, 20)
        
        return f"""
        QMainWindow {{
            background-color: #f5f5f5;
            color: #333333;
        }}
        
        QWidget {{
            color: #333333;
            background-color: #f5f5f5;
        }}
        
        QPushButton {{
            background-color: {accent_color};
            color: white;
            border: none;
            border-radius: {radius}px;
            padding: 8px 16px;
            font-weight: bold;
            min-height: 30px;
        }}
        QPushButton:hover {{
            background-color: {darker_accent};
        }}
        QPushButton:pressed {{
            background-color: {ThemeManager.darken_color(accent_color, 30)};
        }}
        QPushButton:disabled {{
            background-color: #cccccc;
            color: #999999;
        }}
        
        QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {{
            border: 2px solid #dddddd;
            border-radius: {radius}px;
            padding: 10px;
            background: white;
            color: #333333;
            selection-background-color: {accent_color};
            min-height: 45px;
            font-size: 11pt;
        }}
        QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {accent_color};
            background: #fafafa;
        }}
        
        QGroupBox {{
            font-weight: bold;
            border: 2px solid {darker_accent};
            border-radius: {radius}px;
            padding-top: 20px;
            margin-top: 10px;
            color: #555555;
            background-color: white;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 15px;
            padding: 0 10px;
            margin-top: -10px;
            background-color: #f5f5f5;
        }}
        
        QTabWidget::pane {{
            border: 2px solid #dddddd;
            border-radius: {radius}px;
            background: white;
            margin-top: 5px;
        }}
        QTabBar::tab {{
            padding: 10px 20px;
            background: #eeeeee;
            color: #666666;
            border-top-left-radius: {radius}px;
            border-top-right-radius: {radius}px;
            margin-right: 2px;
            border: 1px solid #dddddd;
            border-bottom: none;
        }}
        QTabBar::tab:selected {{
            background: {accent_color};
            color: white;
            border-color: {accent_color};
        }}
        QTabBar::tab:hover {{
            background: {darker_accent};
            color: white;
        }}
        
        QProgressBar {{
            border: 2px solid #dddddd;
            border-radius: {radius}px;
            text-align: center;
            color: #333333;
            height: 20px;
        }}
        QProgressBar::chunk {{
            background-color: {accent_color};
            border-radius: {radius - 2}px;
        }}
        
        QCheckBox, QRadioButton {{
            spacing: 8px;
            color: #333333;
        }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 18px;
            height: 18px;
            border-radius: {radius - 4}px;
        }}
        QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
            background-color: {accent_color};
            border: 2px solid {ThemeManager.darken_color(accent_color, 30)};
        }}
        QCheckBox::indicator:unchecked, QRadioButton::indicator:unchecked {{
            background-color: white;
            border: 2px solid #cccccc;
        }}
        
        QScrollBar:vertical {{
            background: #f0f0f0;
            width: 12px;
            border-radius: 6px;
        }}
        QScrollBar::handle:vertical {{
            background: #cccccc;
            border-radius: 6px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {accent_color};
        }}
        
        QStatusBar {{
            background-color: #f0f0f0;
            border-top: 1px solid #dddddd;
            color: #666666;
        }}
        
        QMenuBar {{
            background-color: #f0f0f0;
            color: #333333;
        }}
        QMenuBar::item {{
            padding: 6px 12px;
            border-radius: {radius - 4}px;
        }}
        QMenuBar::item:selected {{
            background-color: {accent_color};
            color: white;
        }}
        
        QMenu {{
            background-color: white;
            color: #333333;
            border: 1px solid #dddddd;
            border-radius: {radius}px;
        }}
        QMenu::item {{
            padding: 6px 24px 6px 20px;
        }}
        QMenu::item:selected {{
            background-color: {accent_color};
            color: white;
        }}
        
        QLabel {{
            color: #333333;
            background-color: transparent;
        }}
        
        QScrollArea {{
            background-color: #f5f5f5;
            border: none;
        }}
        
        QDialog {{
            background-color: #f5f5f5;
            color: #333333;
        }}
        
        QFontComboBox, QSlider {{
            background-color: white;
        }}
        QSlider::groove:horizontal {{
            background-color: #e0e0e0;
            height: 6px;
            border-radius: 3px;
        }}
        QSlider::handle:horizontal {{
            background-color: {accent_color};
            border: 2px solid white;
            width: 18px;
            height: 18px;
            margin: -6px 0;
            border-radius: 9px;
        }}
        QSlider::handle:horizontal:hover {{
            background-color: {lighter_accent};
        }}
        
        /* 工具栏特殊样式 */
        #log_toolbar {{
            background-color: white;
            border: none;
        }}
        
        #log_toolbar QPushButton {{
            background-color: {accent_color};
            color: white;
            border: none;
            border-radius: {radius}px;
            padding: 6px 12px;
            font-weight: bold;
            min-height: 28px;
        }}
        
        #log_toolbar QPushButton:hover {{
            background-color: {darker_accent};
        }}
        
        /* 日志过滤器容器样式 */
        #log_filter_container {{
            background-color: white;
        }}
        
        #log_filter_label {{
            color: #333333;
            background-color: white;
        }}
        
        #log_toolbar QComboBox {{
            border: 1px solid #dddddd;
            border-radius: {radius - 2}px;
            padding: 4px 8px;
            background: white;
            color: #333333;
            min-height: 28px;
        }}
        
        /* 统计卡片样式 */
        .stat-card {{
            background-color: white;
            border: 2px solid {accent_color};
            border-radius: {radius}px;
        }}
        
        .stat-card QLabel {{
            color: {accent_color};
            background-color: transparent;
        }}
        """
    
    @staticmethod
    def darken_color(hex_color, factor=30):
        """
        使颜色变暗
        
        Args:
            hex_color: 十六进制颜色
            factor: 变暗因子
            
        Returns:
            变暗后的颜色
        """
        color = QColor(hex_color)
        return color.darker(100 + factor).name()
        
    @staticmethod
    def lighten_color(hex_color, factor=30):
        """
        使颜色变亮
        
        Args:
            hex_color: 十六进制颜色
            factor: 变亮因子
            
        Returns:
            变亮后的颜色
        """
        color = QColor(hex_color)
        return color.lighter(100 + factor).name()
    
    @staticmethod
    def get_log_style(theme, level):
        """
        获取日志样式
        
        Args:
            theme: 主题
            level: 日志级别
            
        Returns:
            dict: 样式字典
        """
        # 定义日志级别颜色
        colors = {
            "error": "#e74c3c",
            "warning": "#f39c12",
            "success": "#2ecc71",
            "info": "#3498db"
        }
        
        if theme == '深色主题':
            text_color = "#ffffff"
            bg_color = "rgba(255, 255, 255, 0.05)"
        else:
            text_color = "#333333"
            bg_color = "rgba(0, 0, 0, 0.03)"
        
        return {
            'color': colors.get(level, colors["info"]),
            'text_color': text_color,
            'bg_color': bg_color
        }
    
    @staticmethod
    def get_groupbox_bg_color(theme):
        """
        获取GroupBox背景颜色
        
        Args:
            theme: 主题
            
        Returns:
            str: 背景颜色
        """
        if theme == '深色主题':
            return "#2b2b2b"
        else:
            return "white"
    
    @staticmethod
    def get_groupbox_text_color(theme):
        """
        获取GroupBox文本颜色
        
        Args:
            theme: 主题
            
        Returns:
            str: 文本颜色
        """
        if theme == '深色主题':
            return "#cccccc"
        else:
            return "#555555"
    
    @staticmethod
    def get_stat_card_style(theme, accent_color="#3498db"):
        """
        获取统计卡片样式
        
        Args:
            theme: 主题
            accent_color: 强调色
            
        Returns:
            dict: 卡片样式
        """
        if theme == '深色主题':
            return {
                'bg_color': "#2b2b2b",  # GroupBox背景色
                'border_color': accent_color,
                'text_color': accent_color
            }
        else:
            return {
                'bg_color': "white",  # GroupBox背景色
                'border_color': accent_color,
                'text_color': accent_color
            }
    
    @staticmethod
    def get_toolbar_style(theme):
        """
        获取工具栏样式
        
        Args:
            theme: 主题
            
        Returns:
            dict: 工具栏样式
        """
        if theme == '深色主题':
            return {
                'bg_color': "#2b2b2b",
                'text_color': "#ffffff"
            }
        else:
            return {
                'bg_color': "white",
                'text_color': "#333333"
            }