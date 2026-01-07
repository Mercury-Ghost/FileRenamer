# -*- coding: utf-8 -*-
"""
个性化设置对话框
包含动画、主题、字体、控件、性能等设置
"""

import os
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QCheckBox, QPushButton, QFontComboBox, QSlider,
    QSpinBox, QGroupBox, QDialogButtonBox, QScrollArea,
    QWidget, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon

from utils.theme_manager import ThemeManager

class CustomSettings(QDialog):
    """个性化设置对话框，自动适配主题"""
    
    settings_changed = pyqtSignal(dict)  # 设置改变信号
    
    def __init__(self, parent=None):
        """
        初始化设置对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.parent = parent
        self.settings = parent.settings.copy() if parent else {}
        self.init_ui()
        self.setWindowModality(Qt.ApplicationModal)
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("个性化设置")
        self.setMinimumSize(750, 700)
        
        # 移除帮助按钮
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 动画设置组
        animation_group = QGroupBox("🎬 动画设置")
        animation_layout = QVBoxLayout()
        animation_layout.setSpacing(12)
        
        # 动画速度
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("动画速度:"))
        self.animation_speed = QComboBox()
        speed_items = ["慢", "中", "快", "实时"]
        self.animation_speed.addItems(speed_items)
        self.animation_speed.setMinimumWidth(120)
        speed_layout.addWidget(self.animation_speed)
        speed_layout.addStretch()
        animation_layout.addLayout(speed_layout)
        
        # 选项卡动画
        tab_layout = QHBoxLayout()
        self.tab_animation_check = QCheckBox("启用选项卡滑块动画")
        tab_layout.addWidget(self.tab_animation_check)
        tab_layout.addStretch()
        animation_layout.addLayout(tab_layout)
        
        animation_group.setLayout(animation_layout)
        
        # 主题设置组
        theme_group = QGroupBox("🎨 主题设置")
        theme_layout = QVBoxLayout()
        theme_layout.setSpacing(12)
        
        # 主题选择
        theme_combo_layout = QHBoxLayout()
        theme_combo_layout.addWidget(QLabel("应用主题:"))
        self.theme_combo = QComboBox()
        theme_items = ["深色主题", "浅色主题", "自动（跟随系统）"]
        self.theme_combo.addItems(theme_items)
        self.theme_combo.setMinimumWidth(150)
        theme_combo_layout.addWidget(self.theme_combo)
        theme_combo_layout.addStretch()
        theme_layout.addLayout(theme_combo_layout)
        
        # 强调色选择
        accent_layout = QHBoxLayout()
        accent_layout.addWidget(QLabel("强调色:"))
        
        self.accent_color_btn = QPushButton()
        self.accent_color_btn.setFixedSize(40, 40)
        self.accent_color_btn.setCursor(Qt.PointingHandCursor)
        self.accent_color_btn.clicked.connect(self.choose_accent_color)
        
        self.accent_color_label = QLabel("#3498db")
        self.accent_color_label.setMinimumWidth(80)
        
        accent_layout.addWidget(self.accent_color_btn)
        accent_layout.addWidget(self.accent_color_label)
        accent_layout.addStretch()
        theme_layout.addLayout(accent_layout)
        
        theme_group.setLayout(theme_layout)
        
        # 字体设置组
        font_group = QGroupBox("🔤 字体设置")
        font_layout = QVBoxLayout()
        font_layout.setSpacing(12)
        
        # 字体选择
        font_family_layout = QHBoxLayout()
        font_family_layout.addWidget(QLabel("字体:"))
        self.font_combo = QFontComboBox()
        self.font_combo.currentFontChanged.connect(self.update_font_preview)
        font_family_layout.addWidget(self.font_combo, 1)
        font_layout.addLayout(font_family_layout)
        
        # 字号设置
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("字号:"))
        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setRange(9, 16)
        self.size_slider.setSingleStep(1)
        self.size_slider.setPageStep(1)
        self.size_slider.valueChanged.connect(self.update_font_preview)
        
        self.size_label = QLabel("12")
        self.size_label.setMinimumWidth(30)
        
        size_layout.addWidget(self.size_slider, 2)
        size_layout.addWidget(self.size_label)
        size_layout.addStretch()
        font_layout.addLayout(size_layout)
        
        # 字体预览
        self.font_preview = QLabel("字体预览: 这是一段示例文本")
        self.font_preview.setAlignment(Qt.AlignCenter)
        self.font_preview.setMinimumHeight(70)
        font_layout.addWidget(self.font_preview)
        
        font_group.setLayout(font_layout)
        
        # 控件设置组
        control_group = QGroupBox("🎛️ 控件设置")
        control_layout = QVBoxLayout()
        control_layout.setSpacing(12)
        
        # 按钮大小
        button_layout = QHBoxLayout()
        button_layout.addWidget(QLabel("按钮大小:"))
        self.button_size = QComboBox()
        button_sizes = ["紧凑", "适中", "宽松", "特大"]
        self.button_size.addItems(button_sizes)
        button_layout.addWidget(self.button_size)
        button_layout.addStretch()
        control_layout.addLayout(button_layout)
        
        # 控件间距
        spacing_layout = QHBoxLayout()
        spacing_layout.addWidget(QLabel("控件间距:"))
        self.spacing_slider = QSlider(Qt.Horizontal)
        self.spacing_slider.setRange(10, 40)
        self.spacing_slider.setSingleStep(1)
        self.spacing_slider.setPageStep(5)
        self.spacing_slider.valueChanged.connect(lambda v: self.spacing_label.setText(f"{v}px"))
        
        self.spacing_label = QLabel("25px")
        self.spacing_label.setMinimumWidth(40)
        
        spacing_layout.addWidget(self.spacing_slider, 2)
        spacing_layout.addWidget(self.spacing_label)
        spacing_layout.addStretch()
        control_layout.addLayout(spacing_layout)
        
        # 圆角半径
        radius_layout = QHBoxLayout()
        radius_layout.addWidget(QLabel("圆角半径:"))
        self.radius_slider = QSlider(Qt.Horizontal)
        self.radius_slider.setRange(0, 15)
        self.radius_slider.setSingleStep(1)
        self.radius_slider.setPageStep(2)
        self.radius_slider.valueChanged.connect(lambda v: self.radius_label.setText(f"{v}px"))
        
        self.radius_label = QLabel("8px")
        self.radius_label.setMinimumWidth(40)
        
        radius_layout.addWidget(self.radius_slider, 2)
        radius_layout.addWidget(self.radius_label)
        radius_layout.addStretch()
        control_layout.addLayout(radius_layout)
        
        control_group.setLayout(control_layout)
        
        # 性能设置组（独立组）
        performance_group = QGroupBox("⚡ 性能设置")
        performance_layout = QVBoxLayout()
        performance_layout.setSpacing(12)
        
        # Excel预加载
        preload_layout = QHBoxLayout()
        self.enable_preload = QCheckBox("启用Excel数据预加载")
        preload_layout.addWidget(self.enable_preload)
        preload_layout.addStretch()
        performance_layout.addLayout(preload_layout)
        
        # 批量处理数量
        batch_layout = QHBoxLayout()
        batch_layout.addWidget(QLabel("批量处理数量:"))
        
        self.batch_size = QSpinBox()
        self.batch_size.setRange(10, 200)
        self.batch_size.setSingleStep(10)
        self.batch_size.setMinimumWidth(80)
        
        batch_label = QLabel("文件/批")
        batch_label.setMinimumWidth(50)
        
        batch_layout.addWidget(self.batch_size)
        batch_layout.addWidget(batch_label)
        batch_layout.addStretch()
        performance_layout.addLayout(batch_layout)
        
        # 最大线程数
        thread_layout = QHBoxLayout()
        thread_layout.addWidget(QLabel("最大线程数:"))
        self.max_threads = QSpinBox()
        self.max_threads.setRange(1, 8)
        self.max_threads.setValue(4)
        self.max_threads.setMinimumWidth(80)
        thread_layout.addWidget(self.max_threads)
        thread_layout.addStretch()
        performance_layout.addLayout(thread_layout)
        
        performance_group.setLayout(performance_layout)
        
        # 按钮组
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept_settings)
        button_box.rejected.connect(self.reject)
        
        # 添加所有组到布局
        layout.addWidget(animation_group)
        layout.addWidget(theme_group)
        layout.addWidget(font_group)
        layout.addWidget(control_group)
        layout.addWidget(performance_group)  # 独立的性能设置组
        layout.addStretch()
        layout.addWidget(button_box)
        
        scroll_area.setWidget(content_widget)
        
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll_area)
        
        # 加载当前设置
        self.load_current_settings()
        # 应用主题
        self.apply_theme()
        
    def apply_theme(self):
        """应用主题样式到整个对话框"""
        theme = self.settings.get('theme', '深色主题')
        accent_color = self.settings.get('accent_color', '#3498db')
        radius = self.settings.get('radius', 8)
        
        if theme == '深色主题':
            style = f"""
                QDialog {{
                    background-color: #2b2b2b;
                    color: #ffffff;
                }}
                QGroupBox {{
                    font-weight: bold;
                    border: 2px solid {ThemeManager.darken_color(accent_color, 20)};
                    border-radius: {radius}px;
                    padding-top: 20px;
                    margin-top: 10px;
                    color: #cccccc;
                    background-color: #3c3f41;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    subcontrol-position: top left;
                    left: 15px;
                    padding: 0 10px;
                    margin-top: -10px;
                    background-color: #2b2b2b;
                }}
                QLabel {{
                    color: #ffffff;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }}
                QPushButton:hover {{
                    background-color: {ThemeManager.darken_color(accent_color, 20)};
                }}
                QLineEdit, QComboBox, QTextEdit, QSlider, QSpinBox, QFontComboBox {{
                    background-color: #3c3f41;
                    color: #ffffff;
                    border: 1px solid #555555;
                    border-radius: 6px;
                }}
                QCheckBox {{
                    color: #ffffff;
                }}
                QCheckBox::indicator {{
                    background-color: #3c3f41;
                }}
                QScrollArea {{
                    background-color: #2b2b2b;
                    border: none;
                }}
                QWidget {{
                    background-color: #2b2b2b;
                }}
                QFontComboBox, QSlider {{
                    background-color: #3c3f41;
                }}
                QSlider::groove:horizontal {{
                    background-color: #555555;
                    height: 6px;
                    border-radius: 3px;
                }}
                QSlider::handle:horizontal {{
                    background-color: {accent_color};
                    border: 2px solid #3c3f41;
                    width: 18px;
                    height: 18px;
                    margin: -6px 0;
                    border-radius: 9px;
                }}
                QSlider::handle:horizontal:hover {{
                    background-color: {ThemeManager.lighten_color(accent_color, 20)};
                }}
            """
        else:
            style = f"""
                QDialog {{
                    background-color: #f5f5f5;
                    color: #333333;
                }}
                QGroupBox {{
                    font-weight: bold;
                    border: 2px solid {ThemeManager.darken_color(accent_color, 10)};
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
                QLabel {{
                    color: #333333;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }}
                QPushButton:hover {{
                    background-color: {ThemeManager.darken_color(accent_color, 15)};
                }}
                QLineEdit, QComboBox, QTextEdit, QSlider, QSpinBox, QFontComboBox {{
                    background-color: white;
                    color: #333333;
                    border: 1px solid #dddddd;
                    border-radius: 6px;
                }}
                QCheckBox {{
                    color: #333333;
                }}
                QCheckBox::indicator {{
                    background-color: white;
                }}
                QScrollArea {{
                    background-color: #f5f5f5;
                    border: none;
                }}
                QWidget {{
                    background-color: #f5f5f5;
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
                    background-color: {ThemeManager.lighten_color(accent_color, 20)};
                }}
            """
        self.setStyleSheet(style)
        self.font_preview.setStyleSheet("""
            border: 1px solid #ccc;
            border-radius: 8px;
            padding: 15px;
        """)
        
    def load_current_settings(self):
        """加载当前设置"""
        if not self.settings:
            return
            
        # 动画设置
        self.animation_speed.setCurrentText(self.settings.get('animation_speed', '中'))
        self.tab_animation_check.setChecked(self.settings.get('tab_animation', True))
        
        # 主题设置
        self.theme_combo.setCurrentText(self.settings.get('theme', '深色主题'))
        accent_color = self.settings.get('accent_color', '#3498db')
        self.set_button_color(accent_color)
        self.accent_color_label.setText(accent_color)
        
        # 字体设置
        font_family = self.settings.get('font_family', 'Microsoft YaHei UI')
        self.font_combo.setCurrentFont(QFont(font_family))
        
        font_size = self.settings.get('font_size', 12)
        self.size_slider.setValue(font_size)
        self.size_label.setText(str(font_size))
        
        # 控件设置
        self.button_size.setCurrentText(self.settings.get('button_size', '适中'))
        
        spacing = self.settings.get('spacing', 25)
        self.spacing_slider.setValue(spacing)
        self.spacing_label.setText(f"{spacing}px")
        
        radius = self.settings.get('radius', 8)
        self.radius_slider.setValue(radius)
        self.radius_label.setText(f"{radius}px")
        
        # 性能设置
        self.enable_preload.setChecked(self.settings.get('enable_preload', True))
        self.batch_size.setValue(self.settings.get('batch_size', 50))
        self.max_threads.setValue(self.settings.get('max_threads', 4))
        
        # 更新字体预览
        self.update_font_preview()
        
    def set_button_color(self, color):
        """设置颜色按钮样式"""
        self.accent_color_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: 2px solid {ThemeManager.darken_color(color, 50)};
                border-radius: 6px;
            }}
            QPushButton:hover {{
                background-color: {ThemeManager.lighten_color(color, 20)};
                border: 2px solid white;
            }}
        """)
        
    def update_font_preview(self):
        """更新字体预览"""
        font = self.font_combo.currentFont()
        size = self.size_slider.value()
        font.setPointSize(size)
        self.font_preview.setFont(font)
        self.size_label.setText(str(size))
        
    def choose_accent_color(self):
        """选择强调色"""
        current_color = QColor(self.accent_color_label.text())
        color = QColorDialog.getColor(current_color, self, "选择强调色")
        
        if color.isValid():
            color_hex = color.name()
            self.set_button_color(color_hex)
            self.accent_color_label.setText(color_hex)
            # 重新应用主题以更新样式
            self.apply_theme()
            
    def accept_settings(self):
        """接受设置"""
        self.settings = {
            'animation_speed': self.animation_speed.currentText(),
            'tab_animation': self.tab_animation_check.isChecked(),
            'theme': self.theme_combo.currentText(),
            'accent_color': self.accent_color_label.text(),
            'font_family': self.font_combo.currentFont().family(),
            'font_size': self.size_slider.value(),
            'button_size': self.button_size.currentText(),
            'spacing': self.spacing_slider.value(),
            'radius': self.radius_slider.value(),
            'enable_preload': self.enable_preload.isChecked(),
            'batch_size': self.batch_size.value(),
            'max_threads': self.max_threads.value()
        }
        
        # 发射设置改变信号
        self.settings_changed.emit(self.settings)
        
        if self.parent:
            self.parent.apply_settings(self.settings)
            
        self.accept()
    
    def get_settings(self):
        """
        获取当前设置
        
        Returns:
            dict: 当前设置
        """
        return self.settings.copy()