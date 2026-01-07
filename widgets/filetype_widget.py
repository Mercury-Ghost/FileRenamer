# -*- coding: utf-8 -*-
"""
文件类型选择部件
支持多种文件类型的分类选择
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
    QCheckBox, QPushButton, QLabel, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal

class FileTypeWidget(QWidget):
    """文件类型选择部件"""
    
    # 定义信号
    selection_changed = pyqtSignal(dict)  # 文件类型选择改变
    
    def __init__(self, parent=None):
        """
        初始化文件类型选择部件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.filetype_checks = {}
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(5)  # 减少间距
        
        # 快速选择按钮
        quick_select_layout = QHBoxLayout()
        quick_select_layout.setSpacing(8)
        
        self.btn_select_all = QPushButton("全选")
        self.btn_select_all.clicked.connect(self.select_all_filetypes)
        
        self.btn_select_none = QPushButton("全不选")
        self.btn_select_none.clicked.connect(self.deselect_all_filetypes)
        
        self.btn_select_docs = QPushButton("仅文档")
        self.btn_select_docs.clicked.connect(self.select_document_filetypes)
        
        self.btn_select_images = QPushButton("仅图片")
        self.btn_select_images.clicked.connect(self.select_image_filetypes)
        
        self.btn_select_media = QPushButton("仅媒体")
        self.btn_select_media.clicked.connect(self.select_media_filetypes)
        
        self.btn_select_archives = QPushButton("仅压缩")
        self.btn_select_archives.clicked.connect(self.select_archive_filetypes)
        
        quick_select_layout.addWidget(self.btn_select_all)
        quick_select_layout.addWidget(self.btn_select_none)
        quick_select_layout.addWidget(self.btn_select_docs)
        quick_select_layout.addWidget(self.btn_select_images)
        quick_select_layout.addWidget(self.btn_select_media)
        quick_select_layout.addWidget(self.btn_select_archives)
        quick_select_layout.addStretch()
        
        layout.addLayout(quick_select_layout)
        
        # 文件类型分组
        file_types = {
            "📝 文档文件": [".doc", ".docx", ".pdf", ".txt", ".rtf", ".md"],
            "📊 表格文件": [".xls", ".xlsx", ".csv"],
            "📈 演示文稿": [".ppt", ".pptx"],
            "🖼️ 图片文件": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".svg"],
            "🎵 媒体文件": [".mp3", ".mp4", ".avi", ".mov", ".wmv", ".flv"],
            "🗜️ 压缩文件": [".zip", ".rar", ".7z", ".tar", ".gz"],
            "💻 代码文件": [".py", ".java", ".cpp", ".html", ".css", ".js", ".json"],
            "📚 其他文件": [".xml", ".yml", ".yaml", ".ini", ".cfg"]
        }
        
        for category, extensions in file_types.items():
            group_box = QGroupBox(category)
            group_layout = QHBoxLayout()  # 使用水平布局
            group_layout.setSpacing(15)  # 设置间距
            group_layout.setContentsMargins(10, 12, 10, 12)
            
            for ext in extensions:
                check = QCheckBox(ext)
                check.setChecked(True)
                check.stateChanged.connect(self.on_selection_changed)
                self.filetype_checks[ext] = check
                group_layout.addWidget(check)
            
            group_layout.addStretch()
            group_box.setLayout(group_layout)
            layout.addWidget(group_box)
        
        # 添加伸缩因子
        layout.addStretch()
    
    def on_selection_changed(self):
        """选择改变时触发信号"""
        self.selection_changed.emit(self.get_selected_extensions())
    
    def select_all_filetypes(self):
        """全选所有文件类型"""
        for check in self.filetype_checks.values():
            check.setChecked(True)
        self.on_selection_changed()
    
    def deselect_all_filetypes(self):
        """全不选所有文件类型"""
        for check in self.filetype_checks.values():
            check.setChecked(False)
        self.on_selection_changed()
    
    def select_document_filetypes(self):
        """仅选择文档文件类型"""
        document_exts = ['.doc', '.docx', '.pdf', '.txt', '.rtf', '.md']
        for ext, check in self.filetype_checks.items():
            check.setChecked(ext in document_exts)
        self.on_selection_changed()
    
    def select_image_filetypes(self):
        """仅选择图片文件类型"""
        image_exts = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg']
        for ext, check in self.filetype_checks.items():
            check.setChecked(ext in image_exts)
        self.on_selection_changed()
    
    def select_media_filetypes(self):
        """仅选择媒体文件类型"""
        media_exts = ['.mp3', '.mp4', '.avi', '.mov', '.wmv', '.flv']
        for ext, check in self.filetype_checks.items():
            check.setChecked(ext in media_exts)
        self.on_selection_changed()
    
    def select_archive_filetypes(self):
        """仅选择压缩文件类型"""
        archive_exts = ['.zip', '.rar', '.7z', '.tar', '.gz']
        for ext, check in self.filetype_checks.items():
            check.setChecked(ext in archive_exts)
        self.on_selection_changed()
    
    def get_selected_extensions(self):
        """
        获取选中的扩展名列表
        
        Returns:
            list: 选中的扩展名列表
        """
        selected = []
        for ext, check in self.filetype_checks.items():
            if check.isChecked():
                selected.append(ext)
        return selected
    
    def set_selected_extensions(self, extensions):
        """
        设置选中的扩展名
        
        Args:
            extensions: 扩展名列表
        """
        for ext, check in self.filetype_checks.items():
            check.setChecked(ext in extensions)
    
    def get_all_extensions(self):
        """
        获取所有支持的扩展名
        
        Returns:
            list: 所有扩展名
        """
        return list(self.filetype_checks.keys())
    
    def get_selection_count(self):
        """
        获取选中的文件类型数量
        
        Returns:
            int: 选中的数量
        """
        count = 0
        for check in self.filetype_checks.values():
            if check.isChecked():
                count += 1
        return count
    
    def select_by_category(self, category_keywords):
        """
        根据关键词选择文件类型
        
        Args:
            category_keywords: 关键词列表，如 ["文档", "图片"]
        """
        # 这里可以根据需要实现更复杂的分类选择逻辑
        pass