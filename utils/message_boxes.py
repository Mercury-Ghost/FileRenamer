# -*- coding: utf-8 -*-
"""
增强的消息框
支持详情展开和主题适配
"""

from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QTextCursor

class EnhancedMessageBox(QDialog):
    """增强的消息框，支持详情展开，自动适配主题"""
    
    def __init__(self, title, message, level="info", parent=None, theme="深色主题"):
        """
        初始化消息框
        
        Args:
            title: 窗口标题
            message: 消息内容
            level: 消息级别 (info, warning, error, success)
            parent: 父窗口
            theme: 主题
        """
        super().__init__(parent)
        self.theme = theme
        self.setWindowTitle(title)
        self.setMinimumWidth(500)
        self.setModal(True)
        self.init_ui(message, level)
        
    def init_ui(self, message, level):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 图标和主消息
        message_layout = QHBoxLayout()
        
        # 图标
        icon_label = QLabel()
        icon_size = 60
        
        # 根据级别设置图标
        if level == "error":
            icon_label.setPixmap(QIcon.fromTheme("dialog-error").pixmap(icon_size, icon_size))
        elif level == "warning":
            icon_label.setPixmap(QIcon.fromTheme("dialog-warning").pixmap(icon_size, icon_size))
        elif level == "info":
            icon_label.setPixmap(QIcon.fromTheme("dialog-information").pixmap(icon_size, icon_size))
        elif level == "success":
            icon_label.setPixmap(QIcon.fromTheme("dialog-ok").pixmap(icon_size, icon_size))
        else:
            # 默认图标
            icon_label.setPixmap(QIcon.fromTheme("dialog-information").pixmap(icon_size, icon_size))
        
        message_layout.addWidget(icon_label)
        
        # 消息文本
        message_text = QTextEdit()
        message_text.setReadOnly(True)
        message_text.setHtml(f"<div style='font-size: 12pt; padding: 10px;'>{message}</div>")
        message_text.setMaximumHeight(150)
        message_text.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        message_layout.addWidget(message_text, 1)
        layout.addLayout(message_layout)
        
        # 详情展开
        self.details_widget = QWidget()
        details_layout = QVBoxLayout(self.details_widget)
        details_layout.setContentsMargins(0, 0, 0, 0)
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMaximumHeight(200)
        self.details_text.setVisible(False)
        
        details_layout.addWidget(self.details_text)
        self.details_widget.setVisible(False)
        
        layout.addWidget(self.details_widget)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.toggle_details = QPushButton("显示详情")
        self.toggle_details.setCheckable(True)
        self.toggle_details.clicked.connect(self.toggle_details_view)
        button_layout.addWidget(self.toggle_details)
        
        button_layout.addStretch()
        
        self.ok_button = QPushButton("确定")
        self.ok_button.clicked.connect(self.accept)
        self.ok_button.setDefault(True)
        button_layout.addWidget(self.ok_button)
        
        layout.addLayout(button_layout)
        
        # 应用主题
        self.apply_theme()
        
    def apply_theme(self):
        """应用主题样式"""
        if self.theme == "深色主题":
            self.setStyleSheet("""
                QDialog {
                    background-color: #2b2b2b;
                    color: #ffffff;
                }
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:checked {
                    background-color: #1d6fa5;
                }
                QTextEdit {
                    background-color: #3c3f41;
                    color: #ffffff;
                    border: 1px solid #555555;
                    border-radius: 6px;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #f5f5f5;
                    color: #333333;
                }
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:checked {
                    background-color: #1d6fa5;
                }
                QTextEdit {
                    background-color: white;
                    color: #333333;
                    border: 1px solid #dddddd;
                    border-radius: 6px;
                }
            """)
        
    def toggle_details_view(self):
        """切换详情视图"""
        if self.toggle_details.isChecked():
            self.toggle_details.setText("隐藏详情")
            self.details_widget.setVisible(True)
            self.details_text.setVisible(True)
            self.adjustSize()
        else:
            self.toggle_details.setText("显示详情")
            self.details_widget.setVisible(False)
            self.details_text.setVisible(False)
            self.adjustSize()
    
    def set_details(self, details):
        """
        设置详情文本
        
        Args:
            details: 详情文本
        """
        self.details_text.setPlainText(details)
        
    def get_details(self):
        """
        获取详情文本
        
        Returns:
            str: 详情文本
        """
        return self.details_text.toPlainText()
    
    @staticmethod
    def show_message(parent, title, message, level="info", details=""):
        """
        静态方法：显示消息框
        
        Args:
            parent: 父窗口
            title: 窗口标题
            message: 消息内容
            level: 消息级别
            details: 详情文本
            
        Returns:
            对话框执行结果
        """
        theme = parent.settings.get('theme', '深色主题') if hasattr(parent, 'settings') else '深色主题'
        dialog = EnhancedMessageBox(title, message, level, parent, theme)
        if details:
            dialog.set_details(details)
        return dialog.exec_()
    
    @staticmethod
    def show_error(parent, title, message, details=""):
        """
        显示错误消息框
        
        Args:
            parent: 父窗口
            title: 窗口标题
            message: 消息内容
            details: 详情文本
            
        Returns:
            对话框执行结果
        """
        return EnhancedMessageBox.show_message(parent, title, message, "error", details)
    
    @staticmethod
    def show_warning(parent, title, message, details=""):
        """
        显示警告消息框
        
        Args:
            parent: 父窗口
            title: 窗口标题
            message: 消息内容
            details: 详情文本
            
        Returns:
            对话框执行结果
        """
        return EnhancedMessageBox.show_message(parent, title, message, "warning", details)
    
    @staticmethod
    def show_info(parent, title, message, details=""):
        """
        显示信息消息框
        
        Args:
            parent: 父窗口
            title: 窗口标题
            message: 消息内容
            details: 详情文本
            
        Returns:
            对话框执行结果
        """
        return EnhancedMessageBox.show_message(parent, title, message, "info", details)
    
    @staticmethod
    def show_success(parent, title, message, details=""):
        """
        显示成功消息框
        
        Args:
            parent: 父窗口
            title: 窗口标题
            message: 消息内容
            details: 详情文本
            
        Returns:
            对话框执行结果
        """
        return EnhancedMessageBox.show_message(parent, title, message, "success", details)