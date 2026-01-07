# -*- coding: utf-8 -*-
"""
主窗口模块
包含批量重命名文件工具的主窗口类
"""

import sys
import os
import json
import time
import platform
import pandas as pd
from pathlib import Path
from collections import defaultdict

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTextEdit, QProgressBar, QComboBox,
    QGroupBox, QCheckBox, QTabWidget, QStatusBar, QMenuBar,
    QMenu, QAction, QFileDialog, QMessageBox, QDialog,
    QScrollArea, QGridLayout, QDialogButtonBox, QFrame,
    QApplication, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QFontComboBox, QSlider, QSpinBox,
    QSizePolicy, QSplitter, QToolBar, QToolButton
)
from PyQt5.QtCore import (
    Qt, QTimer, QDateTime, QPropertyAnimation, QEasingCurve,
    QRect, QSize, pyqtSignal, QThread
)
from PyQt5.QtGui import (
    QFont, QIcon, QColor, QPalette, QTextCursor,
    QKeySequence, QTextCharFormat
)

# 导入自定义模块
from utils.resource_manager import resource_path, get_script_dir
from utils.undo_manager import UndoManager
from utils.message_boxes import EnhancedMessageBox
from utils.theme_manager import ThemeManager

from dialogs.settings_dialog import CustomSettings
from dialogs.excel_preview_dialog import ExcelPreviewDialog
from dialogs.help_dialogs import HelpDialog, AboutDialog

from widgets.animated_tab_widget import EnhancedAnimatedTabWidget
from widgets.filetype_widget import FileTypeWidget
from widgets.stats_widget import StatsWidget

from workers.rename_worker import RenameWorker


class FileRenamerGUIAdvanced(QMainWindow):
    """批量重命名文件工具主窗口"""
    
    # 定义信号
    settings_changed = pyqtSignal(dict)
    
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        
        # 获取脚本目录
        self.script_dir = get_script_dir()
        
        # 加载设置
        self.settings = self.load_settings()
        
        # 初始化撤销管理器
        self.undo_manager = UndoManager()
        
        # 初始化工作线程
        self.rename_worker = None
        self.processing = False
        self.start_time = None
        
        # 初始化UI
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("批量重命名文件工具 v2.3")
        self.setGeometry(100, 100, 1200, 850)
        
        # 设置窗口图标
        self.setWindowIcon(self._get_window_icon())
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setSpacing(self.settings.get('spacing', 20))
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建标题
        self.create_header()
        
        # 创建标签页
        self.tab_widget = EnhancedAnimatedTabWidget(self)
        self.setup_data_tab()
        self.setup_settings_tab()
        self.setup_template_tab()
        self.setup_execution_tab()
        
        self.main_layout.addWidget(self.tab_widget, 1)
        
        # 创建进度区域
        self.create_progress_area()
        
        # 创建底部按钮
        self.create_footer()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 应用设置
        self.apply_current_settings()
        
        # 更新状态栏定时器
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status_bar)
        self.status_timer.start(2000)  # 每2秒更新一次
        
    def _get_window_icon(self):
        """获取窗口图标"""
        icon_path = resource_path("resources/icon.ico")
        if os.path.exists(icon_path):
            return QIcon(icon_path)
        
        icon_path = resource_path("icon.ico")
        if os.path.exists(icon_path):
            return QIcon(icon_path)
        
        # 如果没有找到图标，返回默认图标
        return QIcon()
        
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        new_action = QAction(QIcon.fromTheme("document-new"), "新建", self)
        new_action.setShortcut("Ctrl+N")
        new_action.setStatusTip("创建新项目")
        new_action.triggered.connect(self.new_project)
        file_menu.addAction(new_action)
        
        open_action = QAction(QIcon.fromTheme("document-open"), "打开...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.setStatusTip("打开项目文件")
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        save_action = QAction(QIcon.fromTheme("document-save"), "保存项目", self)
        save_action.setShortcut("Ctrl+S")
        save_action.setStatusTip("保存当前项目")
        save_action.triggered.connect(self.save_project)
        file_menu.addAction(save_action)
        
        export_log_action = QAction(QIcon.fromTheme("document-export"), "导出日志...", self)
        export_log_action.setStatusTip("导出操作日志")
        export_log_action.triggered.connect(self.export_log)
        file_menu.addAction(export_log_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction(QIcon.fromTheme("application-exit"), "退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.setStatusTip("退出程序")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑")
        
        undo_action = QAction(QIcon.fromTheme("edit-undo"), "撤销", self)
        undo_action.setShortcut("Ctrl+Z")
        undo_action.setStatusTip("撤销上一次操作")
        undo_action.triggered.connect(self.undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction(QIcon.fromTheme("edit-redo"), "重做", self)
        redo_action.setShortcut("Ctrl+Y")
        redo_action.setStatusTip("重做上一次撤销的操作")
        redo_action.triggered.connect(self.redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        settings_action = QAction(QIcon.fromTheme("preferences-system"), "个性化设置...", self)
        settings_action.setShortcut("Ctrl+,")
        settings_action.setStatusTip("打开个性化设置")
        settings_action.triggered.connect(self.open_settings)
        edit_menu.addAction(settings_action)
        
        # 工具菜单
        tools_menu = menubar.addMenu("工具")
        
        test_action = QAction("创建测试环境", self)
        test_action.setStatusTip("创建测试文件和Excel名单")
        test_action.triggered.connect(self.create_test_environment)
        tools_menu.addAction(test_action)
        
        validate_action = QAction("验证Excel格式", self)
        validate_action.setShortcut("Ctrl+V")
        validate_action.setStatusTip("验证Excel文件格式")
        validate_action.triggered.connect(self.validate_excel)
        tools_menu.addAction(validate_action)
        
        tools_menu.addSeparator()
        
        clear_cache_action = QAction("清理缓存", self)
        clear_cache_action.setStatusTip("清理程序缓存")
        clear_cache_action.triggered.connect(self.clear_cache)
        tools_menu.addAction(clear_cache_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        help_action = QAction(QIcon.fromTheme("help-contents"), "使用说明", self)
        help_action.setShortcut("F1")
        help_action.setStatusTip("查看使用说明")
        help_action.triggered.connect(self.show_help)
        help_menu.addAction(help_action)
        
        check_update_action = QAction("检查更新", self)
        check_update_action.setStatusTip("检查程序更新")
        check_update_action.triggered.connect(self.check_for_updates)
        help_menu.addAction(check_update_action)
        
        help_menu.addSeparator()
        
        about_action = QAction(QIcon.fromTheme("help-about"), "关于", self)
        about_action.setStatusTip("关于本程序")
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def create_header(self):
        """创建标题区域"""
        header_layout = QHBoxLayout()
        
        # 标题
        title_label = QLabel("📁 批量重命名文件工具")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setMinimumHeight(60)
        
        # 版本标签
        version_label = QLabel("v2.3")
        version_label.setStyleSheet("color: #7f8c8d; font-size: 12pt; font-weight: bold;")
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(version_label)
        header_layout.addStretch()
        
        # 主题切换按钮
        self.theme_btn = QPushButton()
        self.update_theme_button_icon()
        self.theme_btn.setFixedSize(60, 40)
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        self.theme_btn.setToolTip("切换主题")
        
        header_layout.addWidget(self.theme_btn)
        
        self.main_layout.addLayout(header_layout)
        
    def update_theme_button_icon(self):
        """更新主题按钮图标"""
        theme = self.settings.get('theme', '深色主题')
        if theme == '深色主题':
            # 深色主题显示太阳图标（切换到浅色）
            self.theme_btn.setText("☀️")
            self.theme_btn.setToolTip("切换到浅色主题")
        else:
            # 浅色主题显示月亮图标（切换到深色）
            self.theme_btn.setText("🌙")
            self.theme_btn.setToolTip("切换到深色主题")
        
    def create_progress_area(self):
        """创建进度区域"""
        self.progress_container = QWidget()
        progress_layout = QVBoxLayout(self.progress_container)
        progress_layout.setContentsMargins(0, 10, 0, 10)
        progress_layout.setSpacing(5)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(25)
        
        # 进度标签
        self.progress_label = QLabel("")
        self.progress_label.setVisible(False)
        self.progress_label.setAlignment(Qt.AlignCenter)
        
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.progress_label)
        
        self.main_layout.addWidget(self.progress_container)
        
    def create_footer(self):
        """创建底部按钮区域"""
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        # 开始按钮
        self.btn_start = QPushButton("▶ 开始重命名")
        self.btn_start.setMinimumHeight(45)
        self.btn_start.clicked.connect(self.start_renaming)
        
        # 暂停按钮
        self.btn_pause = QPushButton("⏸ 暂停")
        self.btn_pause.setMinimumHeight(45)
        self.btn_pause.setVisible(False)
        self.btn_pause.clicked.connect(self.toggle_pause)
        
        # 撤销按钮
        self.btn_undo = QPushButton("↶ 撤销")
        self.btn_undo.setMinimumHeight(45)
        self.btn_undo.clicked.connect(self.undo)
        self.btn_undo.setEnabled(False)
        
        # 重做按钮
        self.btn_redo = QPushButton("↷ 重做")
        self.btn_redo.setMinimumHeight(45)
        self.btn_redo.clicked.connect(self.redo)
        self.btn_redo.setEnabled(False)
        
        # 清空按钮
        self.btn_clear = QPushButton("🗑 清空")
        self.btn_clear.setMinimumHeight(45)
        self.btn_clear.clicked.connect(self.clear_all)
        
        # 帮助按钮
        self.btn_help = QPushButton("❓ 帮助")
        self.btn_help.setMinimumHeight(45)
        self.btn_help.clicked.connect(self.show_help)
        
        # 退出按钮
        self.btn_exit = QPushButton("🚪 退出")
        self.btn_exit.setMinimumHeight(45)
        self.btn_exit.clicked.connect(self.close)
        
        # 添加按钮到布局
        button_layout.addWidget(self.btn_start)
        button_layout.addWidget(self.btn_pause)
        button_layout.addWidget(self.btn_undo)
        button_layout.addWidget(self.btn_redo)
        button_layout.addStretch()
        button_layout.addWidget(self.btn_clear)
        button_layout.addWidget(self.btn_help)
        button_layout.addWidget(self.btn_exit)
        
        self.main_layout.addLayout(button_layout)
        
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label, 1)
        
        # 文件计数标签
        self.file_count_label = QLabel("")
        self.status_bar.addPermanentWidget(self.file_count_label)
        
        # 内存使用标签
        self.memory_label = QLabel("")
        self.status_bar.addPermanentWidget(self.memory_label)
        
        self.update_status_bar()
        
    def setup_data_tab(self):
        """设置数据准备标签页"""
        # 创建可滚动的数据标签页
        data_tab = QWidget()
        data_layout = QVBoxLayout(data_tab)
        data_layout.setSpacing(0)
        data_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Excel文件组
        excel_group = QGroupBox("📊 Excel名单文件")
        excel_layout = QVBoxLayout()
        excel_layout.setSpacing(15)
        
        # 文件路径选择
        file_path_layout = QHBoxLayout()
        file_path_layout.addWidget(QLabel("Excel文件路径:"))
        
        self.txt_excel_path = QLineEdit(self.settings.get('last_excel_path', ''))
        self.txt_excel_path.setMinimumHeight(45)
        self.txt_excel_path.textChanged.connect(self.on_excel_path_changed)
        
        self.btn_browse_excel = QPushButton("浏览...")
        self.btn_browse_excel.setMinimumHeight(45)
        self.btn_browse_excel.clicked.connect(self.browse_excel)
        
        file_path_layout.addWidget(self.txt_excel_path, 1)
        file_path_layout.addWidget(self.btn_browse_excel)
        excel_layout.addLayout(file_path_layout)
        
        # 预览和验证按钮
        button_layout = QHBoxLayout()
        
        self.btn_preview_excel = QPushButton("预览Excel数据")
        self.btn_preview_excel.setMinimumHeight(45)
        self.btn_preview_excel.clicked.connect(self.preview_excel)
        
        self.btn_validate_excel = QPushButton("验证格式")
        self.btn_validate_excel.setMinimumHeight(45)
        self.btn_validate_excel.clicked.connect(self.validate_excel)
        
        button_layout.addWidget(self.btn_preview_excel)
        button_layout.addWidget(self.btn_validate_excel)
        button_layout.addStretch()
        
        excel_layout.addLayout(button_layout)
        excel_group.setLayout(excel_layout)
        
        # 文件夹设置组
        folder_group = QGroupBox("📁 文件夹设置")
        folder_layout = QVBoxLayout()
        folder_layout.setSpacing(15)
        
        # 源文件夹选择
        source_layout = QHBoxLayout()
        source_layout.addWidget(QLabel("源文件夹:"))
        
        self.txt_source = QLineEdit(self.settings.get('last_source_folder', ''))
        self.txt_source.setMinimumHeight(45)
        self.txt_source.textChanged.connect(self.on_source_folder_changed)
        
        self.btn_browse_source = QPushButton("浏览...")
        self.btn_browse_source.setMinimumHeight(45)
        self.btn_browse_source.clicked.connect(self.browse_source)
        
        source_layout.addWidget(self.txt_source, 1)
        source_layout.addWidget(self.btn_browse_source)
        folder_layout.addLayout(source_layout)
        
        folder_group.setLayout(folder_layout)
        
        # 信息面板
        info_group = QGroupBox("ℹ️ 信息")
        info_layout = QVBoxLayout()
        
        self.file_info_label = QLabel("请选择Excel文件和源文件夹")
        self.file_info_label.setWordWrap(True)
        self.file_info_label.setMinimumHeight(60)
        
        info_layout.addWidget(self.file_info_label)
        info_group.setLayout(info_layout)
        
        # 添加到布局
        layout.addWidget(excel_group)
        layout.addWidget(folder_group)
        layout.addWidget(info_group)
        layout.addStretch()
        
        scroll_area.setWidget(content_widget)
        data_layout.addWidget(scroll_area)
        
        self.tab_widget.addTab(data_tab, "📊 数据准备")
        
    def setup_settings_tab(self):
        """设置参数设置标签页"""
        # 创建可滚动的设置标签页
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)
        settings_layout.setSpacing(0)
        settings_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 列名设置组
        column_group = QGroupBox("📝 Excel列名设置")
        column_layout = QGridLayout()
        column_layout.setSpacing(15)
        column_layout.setContentsMargins(15, 15, 15, 15)
        
        # 姓名列
        column_layout.addWidget(QLabel("姓名列名:"), 0, 0)
        self.txt_name_col = QLineEdit(self.settings.get('last_name_column', '姓名'))
        self.txt_name_col.setMinimumHeight(45)
        self.txt_name_col.setPlaceholderText("例如: 姓名")
        column_layout.addWidget(self.txt_name_col, 0, 1)
        
        # 学号列
        column_layout.addWidget(QLabel("学号列名:"), 1, 0)
        self.txt_id_col = QLineEdit(self.settings.get('last_id_column', '学号'))
        self.txt_id_col.setMinimumHeight(45)
        self.txt_id_col.setPlaceholderText("例如: 学号")
        column_layout.addWidget(self.txt_id_col, 1, 1)
        
        # 序号列
        column_layout.addWidget(QLabel("序号列名:"), 2, 0)
        self.txt_serial_col = QLineEdit(self.settings.get('last_serial_column', '序号'))
        self.txt_serial_col.setMinimumHeight(45)
        self.txt_serial_col.setPlaceholderText("例如: 序号")
        column_layout.addWidget(self.txt_serial_col, 2, 1)
        
        # 提示
        hint_label = QLabel("💡 提示: 如果Excel中没有序号列，程序会自动使用学号作为序号")
        hint_label.setStyleSheet("color: #7f8c8d; font-size: 11pt; padding: 10px 0;")
        column_layout.addWidget(hint_label, 3, 0, 1, 2)
        
        column_group.setLayout(column_layout)
        
        # 文件类型设置组
        filetype_group = QGroupBox("📄 支持的文件类型")
        filetype_layout = QVBoxLayout()
        filetype_layout.setSpacing(15)
        filetype_layout.setContentsMargins(15, 15, 15, 15)
        
        # 创建文件类型选择部件
        self.filetype_widget = FileTypeWidget()
        self.filetype_widget.selection_changed.connect(self.on_filetype_selection_changed)
        
        filetype_layout.addWidget(self.filetype_widget)
        filetype_group.setLayout(filetype_layout)
        
        # 添加到布局
        layout.addWidget(column_group)
        layout.addWidget(filetype_group)
        layout.addStretch()
        
        scroll_area.setWidget(content_widget)
        settings_layout.addWidget(scroll_area)
        
        self.tab_widget.addTab(settings_tab, "⚙️ 参数设置")
        
    def on_filetype_selection_changed(self, extensions):
        """文件类型选择改变"""
        count = len(extensions)
        self.log_message(f"已选择 {count} 种文件类型", "info")
        
    def setup_template_tab(self):
        """设置模板设置标签页"""
        # 创建可滚动的模板标签页
        template_tab = QWidget()
        template_layout = QVBoxLayout(template_tab)
        template_layout.setSpacing(0)
        template_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 预设模板组
        preset_group = QGroupBox("🎯 预设模板")
        preset_layout = QVBoxLayout()
        preset_layout.setSpacing(10)
        
        presets = [
            ("{序号}-{学号}-{姓名}", "标准格式"),
            ("{序号}_{学号}_{姓名}", "下划线格式"),
            ("{学号}-{姓名}", "学号姓名格式"),
            ("{姓名}-{学号}", "姓名学号格式"),
            ("{序号} {姓名}", "序号姓名格式"),
            ("作业_{学号}_{姓名}", "作业格式"),
            ("实验报告_{序号}_{姓名}", "实验报告格式"),
            ("{姓名}_{学号}_提交", "提交格式")
        ]
        
        for template, description in presets:
            btn = QPushButton(f"{template} ({description})")
            btn.setMinimumHeight(45)
            btn.clicked.connect(lambda checked, t=template: self.on_preset_selected(t))
            preset_layout.addWidget(btn)
            
        preset_group.setLayout(preset_layout)
        
        # 自定义模板组
        custom_group = QGroupBox("✏️ 自定义模板")
        custom_layout = QVBoxLayout()
        custom_layout.setSpacing(12)
        
        # 模板输入
        custom_layout.addWidget(QLabel("模板格式:"))
        self.txt_template = QLineEdit(self.settings.get('last_template', '{序号}-{学号}-{姓名}'))
        self.txt_template.setMinimumHeight(45)
        self.txt_template.textChanged.connect(self.update_preview)
        
        # 提示
        hint_label = QLabel("💡 提示: 可用变量：{序号}、{学号}、{姓名}，支持任意组合和分隔符。您也可以输入任意字符作为固定文本。")
        hint_label.setStyleSheet("color: #7f8c8d; font-size: 11pt;")
        hint_label.setWordWrap(True)
        
        # 变量插入按钮
        var_layout = QHBoxLayout()
        var_layout.setSpacing(8)
        
        for var, desc in [("{序号}", "插入序号"), ("{学号}", "插入学号"), ("{姓名}", "插入姓名")]:
            btn = QPushButton(var)
            btn.setMinimumHeight(40)
            btn.setToolTip(desc)
            btn.clicked.connect(lambda checked, v=var: self.insert_template_var(v))
            var_layout.addWidget(btn)
        
        var_layout.addStretch()
        
        # 分隔符按钮
        separator_layout = QHBoxLayout()
        separator_layout.addWidget(QLabel("分隔符:"))
        
        # 使用更明显的字符和样式
        separators = [
            ("-", "短横线"), 
            ("_", "下划线"), 
            (" ", "空格"), 
            ("·", "中点"), 
            ("|", "竖线"), 
            ("——", "破折号"),
            ("(", "左括号"), 
            (")", "右括号"), 
            ("[", "左方括号"), 
            ("]", "右方括号"),
            ("{", "左花括号"), 
            ("}", "右花括号"), 
            ("<", "小于号"), 
            (">", "大于号")
        ]
        
        for sep, tooltip in separators:
            btn = QPushButton(sep)
            btn.setFixedSize(45, 45)
            btn.setToolTip(tooltip)
            # 为下划线按钮设置特殊样式
            if sep == "_":
                btn.setStyleSheet("font-weight: bold; font-size: 14pt;")
            elif sep == "——":
                btn.setStyleSheet("font-weight: bold;")
            btn.clicked.connect(lambda checked, s=sep: self.insert_template_var(s))
            separator_layout.addWidget(btn)
        
        separator_layout.addStretch()
        
        custom_layout.addWidget(self.txt_template)
        custom_layout.addWidget(hint_label)
        custom_layout.addWidget(QLabel("插入变量:"))
        custom_layout.addLayout(var_layout)
        custom_layout.addWidget(QLabel("插入分隔符:"))
        custom_layout.addLayout(separator_layout)
        custom_group.setLayout(custom_layout)
        
        # 预览组
        preview_group = QGroupBox("👁️ 模板预览")
        preview_layout = QVBoxLayout()
        
        self.lbl_preview = QLabel("示例：01-20250001-张三.docx")
        self.lbl_preview.setMinimumHeight(50)
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setWordWrap(True)
        
        preview_layout.addWidget(self.lbl_preview)
        preview_group.setLayout(preview_layout)
        
        # 添加到布局
        layout.addWidget(preset_group)
        layout.addWidget(custom_group)
        layout.addWidget(preview_group)
        layout.addStretch()
        
        scroll_area.setWidget(content_widget)
        template_layout.addWidget(scroll_area)
        
        self.tab_widget.addTab(template_tab, "🎨 模板设置")
        
    def setup_execution_tab(self):
        """设置执行与日志标签页"""
        # 创建固定高度的执行标签页
        execution_tab = QWidget()
        layout = QVBoxLayout(execution_tab)
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 统计信息组
        self.stats_widget = StatsWidget()
        self.stats_widget.stats_updated.connect(self.on_stats_updated)
        
        layout.addWidget(self.stats_widget)
        
        # 操作日志组
        log_group = QGroupBox("📝 操作日志")
        log_layout = QVBoxLayout()
        log_layout.setSpacing(12)
        log_layout.setContentsMargins(15, 20, 15, 15)
        
        # 工具栏
        toolbar_widget = QWidget()
        toolbar_widget.setObjectName("log_toolbar")
        
        toolbar_layout = QHBoxLayout(toolbar_widget)
        toolbar_layout.setSpacing(8)
        toolbar_layout.setContentsMargins(0, 5, 0, 5)
        
        # 左侧按钮组
        left_button_layout = QHBoxLayout()
        left_button_layout.setSpacing(6)
        
        self.btn_export_log = QPushButton("📤 导出日志")
        self.btn_export_log.setMinimumWidth(100)
        self.btn_export_log.clicked.connect(self.export_log)
     
        self.btn_copy_log = QPushButton("📋 复制日志")
        self.btn_copy_log.setMinimumWidth(100)
        self.btn_copy_log.clicked.connect(self.copy_log)
        
        self.btn_clear_log = QPushButton("🗑️ 清空日志")
        self.btn_clear_log.setMinimumWidth(100)
        self.btn_clear_log.clicked.connect(self.clear_log_only)
        
        left_button_layout.addWidget(self.btn_export_log)
        left_button_layout.addWidget(self.btn_copy_log)
        left_button_layout.addWidget(self.btn_clear_log)
        left_button_layout.addStretch()
        
        # 右侧过滤组
        right_filter_container = QFrame()
        right_filter_container.setFrameShape(QFrame.NoFrame)
        right_filter_container.setObjectName("log_filter_container")
        
        right_filter_layout = QHBoxLayout(right_filter_container)
        right_filter_layout.setSpacing(4)
        right_filter_layout.setContentsMargins(0, 0, 0, 0)
        
        filter_label = QLabel("日志级别:")
        filter_label.setFixedWidth(105)
        filter_label.setObjectName("log_filter_label")
        
        right_filter_layout.addWidget(filter_label)
        
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["全部", "信息", "成功", "警告", "错误"])
        self.log_level_combo.currentTextChanged.connect(self.filter_log)
        self.log_level_combo.setFixedWidth(100)
        
        right_filter_layout.addWidget(self.log_level_combo)
        
        # 将左右布局添加到工具栏
        toolbar_layout.addLayout(left_button_layout)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(right_filter_container)
        
        # 添加工具栏到主布局
        log_layout.addWidget(toolbar_widget)
        
        # 添加分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setMaximumHeight(1)
        separator.setObjectName("log_separator")
        log_layout.addWidget(separator)
        
        # 日志文本框
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(300)
        
        # 设置日志字体
        log_font = QFont("Consolas", 10)
        self.log_text.setFont(log_font)
        
        # 添加日志文本框
        log_layout.addWidget(self.log_text, 1)
        
        log_group.setLayout(log_layout)
        
        # 添加到布局
        layout.addWidget(log_group, 1)
        
        self.tab_widget.addTab(execution_tab, "🚀 执行与日志")
        
    def on_stats_updated(self, stats):
        """统计信息更新"""
        # 这里可以添加处理统计更新的逻辑
        pass
        
    def apply_current_settings(self):
        """应用当前设置"""
        theme = self.settings.get('theme', '深色主题')
        font_family = self.settings.get('font_family', 'Microsoft YaHei UI')
        font_size = self.settings.get('font_size', 12)
        accent_color = self.settings.get('accent_color', '#3498db')
        radius = self.settings.get('radius', 8)
        spacing = self.settings.get('spacing', 20)
        
        # 设置应用程序字体
        app = QApplication.instance()
        app_font = QFont(font_family, font_size)
        app.setFont(app_font)
        
        # 应用主题
        self.apply_theme(theme, accent_color, radius)
        
        # 更新布局间距
        self.main_layout.setSpacing(spacing)
        
        # 更新按钮大小
        self.update_button_sizes()
        
        # 更新主题按钮图标
        self.update_theme_button_icon()
        
        # 更新标签页滑块
        if hasattr(self, 'tab_widget') and self.tab_widget:
            self.tab_widget.update_slider_style(accent_color)
            
    def apply_theme(self, theme, accent_color, radius):
        """应用主题样式"""
        if theme == '深色主题':
            self.apply_dark_theme(accent_color, radius)
        else:
            self.apply_light_theme(accent_color, radius)
            
    def apply_dark_theme(self, accent_color, radius):
        """应用深色主题"""
        style = ThemeManager.get_theme_stylesheet('深色主题', accent_color, radius)
        self.setStyleSheet(style)
            
    def apply_light_theme(self, accent_color, radius):
        """应用浅色主题"""
        style = ThemeManager.get_theme_stylesheet('浅色主题', accent_color, radius)
        self.setStyleSheet(style)
        
    def darken_color(self, hex_color, factor=30):
        """使颜色变暗"""
        return ThemeManager.darken_color(hex_color, factor)
        
    def lighten_color(self, hex_color, factor=30):
        """使颜色变亮"""
        return ThemeManager.lighten_color(hex_color, factor)
        
    def update_button_sizes(self):
        """更新按钮大小"""
        button_size = self.settings.get('button_size', '适中')
        
        size_map = {
            '紧凑': (120, 35),
            '适中': (140, 40),
            '宽松': (160, 45),
            '特大': (180, 50)
        }
        
        btn_size = size_map.get(button_size, (140, 40))
        
        # 更新底部按钮大小
        for btn in [self.btn_start, self.btn_pause, self.btn_undo, self.btn_redo, 
                   self.btn_clear, self.btn_help, self.btn_exit]:
            if btn:
                btn.setMinimumSize(*btn_size)
    
    def load_settings(self):
        """加载设置"""
        settings_file = self.script_dir / "config" / "settings.json"
        default_settings = {
            'animation_speed': '中',
            'tab_animation': True,
            'theme': '深色主题',
            'accent_color': '#3498db',
            'font_family': 'Microsoft YaHei UI',
            'font_size': 12,
            'button_size': '适中',
            'spacing': 20,
            'radius': 8,
            'enable_preload': True,
            'batch_size': 50,
            'max_threads': 4,
            'last_excel_path': '',
            'last_source_folder': '',
            'last_name_column': '姓名',
            'last_id_column': '学号',
            'last_serial_column': '序号',
            'last_template': '{序号}-{学号}-{姓名}'
        }
        
        # 确保配置目录存在
        settings_file.parent.mkdir(exist_ok=True)
        
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # 合并设置，确保所有默认键都存在
                    for key in default_settings:
                        if key not in loaded:
                            loaded[key] = default_settings[key]
                    return loaded
            except Exception as e:
                print(f"加载设置失败: {e}")
                return default_settings
        else:
            return default_settings
            
    def save_settings(self):
        """保存设置"""
        # 更新最后使用的设置
        self.settings['last_excel_path'] = self.txt_excel_path.text()
        self.settings['last_source_folder'] = self.txt_source.text()
        self.settings['last_name_column'] = self.txt_name_col.text()
        self.settings['last_id_column'] = self.txt_id_col.text()
        self.settings['last_serial_column'] = self.txt_serial_col.text()
        self.settings['last_template'] = self.txt_template.text()
        
        settings_file = self.script_dir / "config" / "settings.json"
        settings_file.parent.mkdir(exist_ok=True)
        
        try:
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.log_message(f"保存设置失败: {str(e)}", "error")
            
    def log_message(self, message, level="info"):
        """记录日志消息"""
        timestamp = QDateTime.currentDateTime().toString("hh:mm:ss")
        
        # 定义日志级别
        levels = {
            "error": ("[错误]", "#e74c3c"),
            "warning": ("[警告]", "#f39c12"),
            "success": ("[成功]", "#2ecc71"),
            "info": ("[信息]", "#3498db")
        }
        
        prefix, color = levels.get(level, levels["info"])
        
        # 根据主题设置文本颜色
        theme = self.settings.get('theme', '深色主题')
        if theme == '深色主题':
            text_color = "#ffffff"
            bg_color = "rgba(255, 255, 255, 0.05)"
        else:
            text_color = "#333333"
            bg_color = "rgba(0, 0, 0, 0.03)"
        
        # 创建日志条目
        log_entry = f'''
        <div style="
            background-color: {bg_color};
            padding: 6px 10px;
            margin: 2px 0;
            border-radius: 4px;
            border-left: 4px solid {color};
        ">
            <span style="color:#7f8c8d; font-size:9pt;">[{timestamp}]</span>
            <span style="color:{color}; font-weight:bold; margin-left:5px;">{prefix}</span>
            <span style="color:{color}; margin-left:5px;">{message}</span>
        </div>
        '''
        
        # 添加到日志文本框
        self.log_text.append(log_entry)
        
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
        # 更新状态栏
        if level == "error":
            self.status_label.setText(f"错误: {message}")
        elif level == "warning":
            self.status_label.setText(f"警告: {message}")
        elif level == "success":
            self.status_label.setText(f"成功: {message}")
        else:
            self.status_label.setText(message)
            
    def update_status_bar(self):
        """更新状态栏信息"""
        # 更新文件计数
        excel_path = self.txt_excel_path.text()
        source_folder = self.txt_source.text()
        
        file_info = []
        
        if excel_path and os.path.exists(excel_path):
            try:
                file_size = os.path.getsize(excel_path) / (1024 * 1024)
                file_info.append(f"Excel: {os.path.basename(excel_path)} ({file_size:.1f}MB)")
            except:
                file_info.append(f"Excel: {os.path.basename(excel_path)}")
                
        if source_folder and os.path.exists(source_folder):
            try:
                file_count = len([f for f in os.listdir(source_folder) 
                                 if os.path.isfile(os.path.join(source_folder, f))])
                file_info.append(f"文件: {file_count}个")
            except:
                file_info.append("源文件夹")
                
        self.file_count_label.setText(" | ".join(file_info) if file_info else "")
        
        # 更新内存使用
        try:
            import psutil
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / (1024 * 1024)
            self.memory_label.setText(f"内存: {memory_mb:.1f}MB")
        except:
            self.memory_label.setText("")
            
    def on_excel_path_changed(self):
        """Excel路径改变"""
        self.update_status_bar()
        self.update_info_panel()
        
    def on_source_folder_changed(self):
        """源文件夹路径改变"""
        self.update_status_bar()
        self.update_info_panel()
        
    def update_info_panel(self):
        """更新信息面板"""
        excel_path = self.txt_excel_path.text()
        source_folder = self.txt_source.text()
        
        info_lines = []
        
        if excel_path and os.path.exists(excel_path):
            try:
                # 尝试读取Excel文件获取信息
                df = pd.read_excel(excel_path, nrows=5)  # 只读取前5行来获取列信息
                info_lines.append(f"📊 Excel文件: {os.path.basename(excel_path)}")
                info_lines.append(f"   行数: {len(df)}，列数: {len(df.columns)}")
                info_lines.append(f"   列名: {', '.join(df.columns.tolist()[:5])}" + 
                                 ("..." if len(df.columns) > 5 else ""))
            except Exception as e:
                info_lines.append(f"📊 Excel文件: {os.path.basename(excel_path)}")
                info_lines.append(f"   错误: 无法读取文件 ({str(e)})")
        else:
            info_lines.append("📊 Excel文件: 未选择")
            
        if source_folder and os.path.exists(source_folder):
            try:
                # 获取文件夹信息
                files = [f for f in os.listdir(source_folder) 
                        if os.path.isfile(os.path.join(source_folder, f))]
                folders = [f for f in os.listdir(source_folder) 
                          if os.path.isdir(os.path.join(source_folder, f))]
                
                info_lines.append(f"📁 源文件夹: {os.path.basename(source_folder)}")
                info_lines.append(f"   文件数: {len(files)}，文件夹数: {len(folders)}")
                
                # 显示前几个文件
                if files:
                    file_preview = ", ".join(files[:3])
                    if len(files) > 3:
                        file_preview += f" 等 {len(files)} 个文件"
                    info_lines.append(f"   文件: {file_preview}")
            except Exception as e:
                info_lines.append(f"📁 源文件夹: {os.path.basename(source_folder)}")
                info_lines.append(f"   错误: 无法读取文件夹 ({str(e)})")
        else:
            info_lines.append("📁 源文件夹: 未选择")
            
        self.file_info_label.setText("\n".join(info_lines))
        
    def browse_excel(self):
        """浏览Excel文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择Excel文件", 
            self.txt_excel_path.text() or str(self.script_dir),
            "Excel文件 (*.xlsx *.xls *.csv);;所有文件 (*.*)"
        )
        
        if file_path:
            self.txt_excel_path.setText(file_path)
            self.log_message(f"已选择Excel文件: {file_path}")
            
    def browse_source(self):
        """浏览源文件夹"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "选择源文件夹",
            self.txt_source.text() or str(self.script_dir)
        )
        
        if dir_path:
            self.txt_source.setText(dir_path)
            self.log_message(f"已选择源文件夹: {dir_path}")
            
    def preview_excel(self):
        """预览Excel数据"""
        excel_path = self.txt_excel_path.text()
        
        if not excel_path or not os.path.exists(excel_path):
            QMessageBox.warning(self, "错误", "请先选择有效的Excel文件！")
            return
            
        try:
            dialog = ExcelPreviewDialog(excel_path, self)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"预览Excel文件失败：{str(e)}")
            
    def validate_excel(self):
        """验证Excel格式"""
        excel_path = self.txt_excel_path.text()
        
        if not excel_path or not os.path.exists(excel_path):
            QMessageBox.warning(self, "错误", "请先选择有效的Excel文件！")
            return
            
        try:
            # 只读取列名
            df = pd.read_excel(excel_path, nrows=0)
            columns = df.columns.tolist()
            
            name_col = self.txt_name_col.text()
            id_col = self.txt_id_col.text()
            serial_col = self.txt_serial_col.text()
            
            missing_cols = []
            if name_col not in columns:
                missing_cols.append(f"姓名列: '{name_col}'")
            if id_col not in columns:
                missing_cols.append(f"学号列: '{id_col}'")
            if serial_col not in columns:
                missing_cols.append(f"序号列: '{serial_col}'")
                
            if missing_cols:
                msg = f"Excel文件中缺少以下列:\n\n" + "\n".join(missing_cols)
                QMessageBox.warning(self, "验证结果", msg)
            else:
                msg = f"✅ Excel格式验证通过！\n\n找到所有必要列:\n- 姓名列: '{name_col}'\n- 学号列: '{id_col}'\n- 序号列: '{serial_col}'"
                QMessageBox.information(self, "验证结果", msg)
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"验证Excel文件失败：{str(e)}")
            
    def on_preset_selected(self, template):
        """选择预设模板"""
        self.txt_template.setText(template)
        self.log_message(f"已选择模板: {template}")
        
    def insert_template_var(self, variable):
        """插入模板变量"""
        current = self.txt_template.text()
        cursor_pos = self.txt_template.cursorPosition()
        self.txt_template.setText(current[:cursor_pos] + variable + current[cursor_pos:])
        self.txt_template.setFocus()
        self.txt_template.setCursorPosition(cursor_pos + len(variable))
        
    def update_preview(self):
        """更新模板预览"""
        template = self.txt_template.text()
        
        # 替换变量
        preview = template.replace("{序号}", "01")\
                         .replace("{学号}", "20250001")\
                         .replace("{姓名}", "张三")
        
        # 添加示例扩展名
        preview += ".docx"
        
        self.lbl_preview.setText(f"示例：{preview}")
        
    def filter_log(self, level):
        """过滤日志"""
        # 获取当前日志文本框中的所有内容
        full_html = self.log_text.toHtml()
        
        if level == "全部":
            # 显示所有日志
            self.log_text.setHtml(full_html)
        else:
            # 根据级别过滤
            level_map = {
                "信息": "info",
                "成功": "success", 
                "警告": "warning",
                "错误": "error"
            }
            
            target_level = level_map.get(level)
            if target_level:
                # 这里可以实现按级别过滤的逻辑
                # 由于原日志是HTML格式，我们需要解析HTML来过滤
                self.filter_log_by_level(full_html, target_level)
    
    def filter_log_by_level(self, html_content, target_level):
        """根据级别过滤日志"""
        # 这里需要实现具体的HTML过滤逻辑
        # 由于原日志使用HTML格式，我们可以解析HTML并只显示特定级别的日志
        # 这是一个简化的实现，实际需要更复杂的HTML解析
        
        # 分割HTML为行
        lines = html_content.split('</div>')
        filtered_lines = []
        
        for line in lines:
            if target_level in line.lower():
                filtered_lines.append(line + '</div>')
        
        if filtered_lines:
            filtered_html = ''.join(filtered_lines)
            self.log_text.setHtml(filtered_html)
        else:
            self.log_text.setHtml('<div style="padding: 10px; color: #999;">没有匹配的日志记录</div>')
        
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
    def clear_log_only(self):
        """仅清空日志"""
        reply = QMessageBox.question(
            self, "确认",
            "确定要清空所有日志吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.log_text.clear()
            self.log_message("日志已清空")
            
    def clear_all(self):
        """清空日志和统计信息"""
        reply = QMessageBox.question(
            self, "确认",
            "确定要清空所有日志和统计信息吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.log_text.clear()
            self.stats_widget.reset_stats()
            self.log_message("日志和统计信息已清空")
            
    def copy_log(self):
        """复制日志到剪贴板"""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.log_text.toPlainText())
        self.status_label.setText("日志已复制到剪贴板")
        QTimer.singleShot(2000, lambda: self.status_label.setText("就绪"))
        
    def export_log(self):
        """导出日志"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出日志",
            f"重命名日志_{QDateTime.currentDateTime().toString('yyyyMMdd_hhmmss')}.txt",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("批量重命名日志\n")
                    f.write("生成时间: " + QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss") + "\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(self.log_text.toPlainText())
                    
                self.log_message(f"日志已导出到: {file_path}", "success")
                QMessageBox.information(self, "成功", f"日志已成功导出到：\n{file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出日志失败：{str(e)}")
                
    def undo(self):
        """执行撤销"""
        try:
            operation = self.undo_manager.undo()
            if operation:
                old_name = Path(operation['old_path']).name
                new_name = Path(operation['new_path']).name
                self.log_message(f"已撤销: {new_name} → {old_name}", "success")
                self.update_undo_redo_buttons()
                # 更新统计信息
                self.update_stats_from_undo()
            else:
                self.log_message("没有可撤销的操作", "info")
        except Exception as e:
            self.log_message(f"撤销失败: {str(e)}", "error")
            
    def redo(self):
        """执行重做"""
        try:
            operation = self.undo_manager.redo()
            if operation:
                old_name = Path(operation['old_path']).name
                new_name = Path(operation['new_path']).name
                self.log_message(f"已重做: {old_name} → {new_name}", "success")
                self.update_undo_redo_buttons()
                # 更新统计信息
                self.update_stats_from_undo()
            else:
                self.log_message("没有可重做的操作", "info")
        except Exception as e:
            self.log_message(f"重做失败: {str(e)}", "error")
            
    def update_stats_from_undo(self):
        """从撤销管理器更新统计信息"""
        # 这里可以添加逻辑来更新统计信息
        # 由于撤销操作改变了文件状态，需要重新计算
        pass
            
    def update_undo_redo_buttons(self):
        """更新撤销/重做按钮状态"""
        self.btn_undo.setEnabled(self.undo_manager.can_undo())
        self.btn_redo.setEnabled(self.undo_manager.can_redo())
        
    def start_renaming(self):
        """开始重命名"""
        if self.processing:
            return
            
        # 验证输入
        excel_path = self.txt_excel_path.text()
        source_folder = self.txt_source.text()
        
        if not excel_path:
            QMessageBox.warning(self, "错误", "请选择Excel文件！")
            return
            
        if not os.path.exists(excel_path):
            QMessageBox.warning(self, "错误", "Excel文件不存在！")
            return
            
        if not source_folder:
            QMessageBox.warning(self, "错误", "请选择源文件夹！")
            return
            
        if not os.path.exists(source_folder):
            QMessageBox.warning(self, "错误", "源文件夹不存在！")
            return
            
        # 获取参数
        name_col = self.txt_name_col.text()
        id_col = self.txt_id_col.text()
        serial_col = self.txt_serial_col.text()
        template = self.txt_template.text()
        
        # 检查模板
        if not any(var in template for var in ["{序号}", "{学号}", "{姓名}"]):
            reply = QMessageBox.question(
                self, "警告",
                "模板中没有包含任何变量（序号、学号、姓名）。\n"
                "这可能导致所有文件被重命名为相同的名称。\n\n"
                "是否继续？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
                
        # 获取支持的文件扩展名
        supported_extensions = self.filetype_widget.get_selected_extensions()
                
        if not supported_extensions:
            QMessageBox.warning(self, "错误", "请至少选择一种文件类型！")
            return
            
        # 保存设置
        self.save_settings()
        
        # 重置统计
        self.stats_widget.reset_stats()
        
        # 开始处理
        self.processing = True
        self.btn_start.setEnabled(False)
        self.btn_pause.setVisible(True)
        self.btn_pause.setText("⏸ 暂停")
        
        self.progress_bar.setVisible(True)
        self.progress_label.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.status_label.setText("正在处理文件...")
        
        # 记录开始时间
        self.start_time = time.time()
        
        # 创建工作线程
        self.rename_worker = RenameWorker(
            excel_path, source_folder,
            name_col, id_col, serial_col, template,
            supported_extensions, self.settings, self.undo_manager
        )
        
        # 连接信号
        self.rename_worker.progress_updated.connect(self.on_progress_updated)
        self.rename_worker.file_processed.connect(self.on_file_processed)
        self.rename_worker.log_message.connect(self.log_message)
        self.rename_worker.finished.connect(self.on_renaming_finished)
        self.rename_worker.error_occurred.connect(self.on_error_occurred)
        
        # 启动线程
        self.rename_worker.start()
        
        self.log_message("开始处理文件...")
        
    def on_error_occurred(self, error_msg, error_details):
        """处理错误"""
        EnhancedMessageBox.show_error(self, "错误", error_msg, error_details)
        
    def toggle_pause(self):
        """切换暂停状态"""
        if not self.rename_worker:
            return
            
        if self.rename_worker.is_paused:
            self.rename_worker.resume()
            self.btn_pause.setText("⏸ 暂停")
            self.status_label.setText("继续处理...")
            self.log_message("继续处理...")
        else:
            self.rename_worker.pause()
            self.btn_pause.setText("▶ 继续")
            self.status_label.setText("处理已暂停")
            self.log_message("处理已暂停", "warning")
            
    def on_progress_updated(self, progress, message):
        """进度更新"""
        self.progress_bar.setValue(progress)
        self.progress_label.setText(message)
        self.stats_widget.update_progress(progress, message)
        
    def on_file_processed(self, old_name, new_name, status):
        """文件处理完成"""
        # 更新统计
        if status == "success":
            self.stats_widget.update_stat("成功", int(self.stats_widget.stat_labels["成功"].text()) + 1)
        elif status == "failed":
            self.stats_widget.update_stat("失败", int(self.stats_widget.stat_labels["失败"].text()) + 1)
        elif status == "skipped":
            self.stats_widget.update_stat("跳过", int(self.stats_widget.stat_labels["跳过"].text()) + 1)
            
        # 更新已处理计数
        processed = int(self.stats_widget.stat_labels["已处理"].text()) + 1
        self.stats_widget.update_stat("已处理", processed)
        
    def on_renaming_finished(self, success, failed, skipped, total):
        """重命名完成"""
        self.processing = False
        self.btn_start.setEnabled(True)
        self.btn_pause.setVisible(False)
        
        self.progress_bar.setVisible(False)
        self.progress_label.setVisible(False)
        self.stats_widget.show_progress(False)
        
        # 计算耗时
        if self.start_time:
            elapsed_time = time.time() - self.start_time
            time_str = f"{elapsed_time:.1f}s"
        else:
            time_str = "0s"
        
        # 更新统计
        self.stats_widget.update_stat("成功", success)
        self.stats_widget.update_stat("失败", failed)
        self.stats_widget.update_stat("跳过", skipped)
        self.stats_widget.update_stat("总文件数", total)
        self.stats_widget.update_stat("耗时", time_str)
        
        # 更新撤销/重做按钮状态
        self.update_undo_redo_buttons()
        
        # 显示完成消息
        if success > 0:
            self.log_message(f"处理完成！成功处理 {success} 个文件", "success")
            self.status_label.setText(f"处理完成！成功: {success}, 失败: {failed}, 跳过: {skipped}")
            
            # 询问是否打开文件夹
            reply = QMessageBox.question(
                self, "完成",
                f"重命名完成！\n\n成功: {success}, 失败: {failed}, 跳过: {skipped}\n\n是否打开源文件夹？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                source_folder = self.txt_source.text()
                if os.path.exists(source_folder):
                    # 跨平台打开文件夹
                    system = platform.system()
                    if system == "Windows":
                        os.startfile(source_folder)
                    elif system == "Darwin":  # macOS
                        os.system(f'open "{source_folder}"')
                    else:  # Linux
                        os.system(f'xdg-open "{source_folder}"')
        else:
            self.log_message("处理完成，但没有成功重命名任何文件", "warning")
            self.status_label.setText("处理完成，没有成功重命名任何文件")
            
        # 清理工作线程
        self.rename_worker = None
        self.start_time = None
    
    def new_project(self):
        """新建项目"""
        reply = QMessageBox.question(
            self, "新建项目",
            "确定要清空所有输入并创建新项目吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 清空所有输入
            self.txt_excel_path.setText("")
            self.txt_source.setText("")
            self.txt_name_col.setText("姓名")
            self.txt_id_col.setText("学号")
            self.txt_serial_col.setText("序号")
            self.txt_template.setText("{序号}-{学号}-{姓名}")
            
            # 重置文件类型选择
            self.filetype_widget.select_all_filetypes()
            
            # 清空日志
            self.log_text.clear()
            
            # 重置统计
            self.stats_widget.reset_stats()
            
            # 清空撤销管理器
            self.undo_manager.clear()
            self.update_undo_redo_buttons()
            
            self.log_message("已创建新项目", "success")
            
    def open_file(self):
        """打开项目文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "打开项目文件",
            str(self.script_dir / "projects"),
            "项目文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            self.load_project(file_path)
            
    def load_project(self, file_path):
        """加载项目文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                project_data = json.load(f)
                
            # 应用项目设置
            if 'excel_path' in project_data:
                self.txt_excel_path.setText(project_data['excel_path'])
            if 'source_folder' in project_data:
                self.txt_source.setText(project_data['source_folder'])
            if 'name_col' in project_data:
                self.txt_name_col.setText(project_data['name_col'])
            if 'id_col' in project_data:
                self.txt_id_col.setText(project_data['id_col'])
            if 'serial_col' in project_data:
                self.txt_serial_col.setText(project_data['serial_col'])
            if 'template' in project_data:
                self.txt_template.setText(project_data['template'])
                
            # 加载文件类型设置
            if 'file_types' in project_data:
                self.filetype_widget.set_selected_extensions(project_data['file_types'])
                
            # 加载日志（如果有）
            if 'log_messages' in project_data:
                self.log_text.clear()
                for log_entry in project_data['log_messages']:
                    self.log_text.append(log_entry)
                    
            # 加载统计（如果有）
            if 'stats' in project_data:
                self.stats_widget.update_stats(project_data['stats'])
                
            self.log_message(f"已加载项目文件: {file_path}", "success")
            
            # 更新撤销/重做按钮状态
            self.update_undo_redo_buttons()
            
        except Exception as e:
            self.log_message(f"加载项目文件失败: {str(e)}", "error")
            
    def save_project(self):
        """保存项目文件"""
        # 确保项目目录存在
        projects_dir = self.script_dir / "projects"
        projects_dir.mkdir(exist_ok=True)
        
        default_name = f"项目_{QDateTime.currentDateTime().toString('yyyyMMdd_hhmmss')}.json"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存项目",
            str(projects_dir / default_name),
            "项目文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                project_data = {
                    'version': '2.3',
                    'created_at': QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss"),
                    'excel_path': self.txt_excel_path.text(),
                    'source_folder': self.txt_source.text(),
                    'name_col': self.txt_name_col.text(),
                    'id_col': self.txt_id_col.text(),
                    'serial_col': self.txt_serial_col.text(),
                    'template': self.txt_template.text(),
                    'file_types': self.filetype_widget.get_selected_extensions(),
                    'stats': self.stats_widget.get_all_stats(),
                    'undo_count': len(self.undo_manager.undo_stack),
                    'redo_count': len(self.undo_manager.redo_stack)
                }
                
                # 保存日志（最多保存最近的100条）
                log_html = self.log_text.toHtml()
                # 这里可以添加逻辑来提取和保存日志消息
                # 为了简化，我们只保存HTML
                project_data['log_html'] = log_html
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(project_data, f, ensure_ascii=False, indent=2)
                    
                self.log_message(f"项目已保存到: {file_path}", "success")
                QMessageBox.information(self, "成功", f"项目已成功保存到：\n{file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存项目失败：{str(e)}")
                
    def open_settings(self):
        """打开设置对话框"""
        dialog = CustomSettings(self)
        dialog.settings_changed.connect(self.apply_settings)
        
        if dialog.exec_():
            self.save_settings()
            self.log_message("个性化设置已应用", "success")
            
    def apply_settings(self, new_settings):
        """应用新设置"""
        self.settings = new_settings
        self.save_settings()
        self.apply_current_settings()
        
    def toggle_theme(self):
        """切换主题"""
        current = self.settings.get('theme', '深色主题')
        new_theme = '浅色主题' if current == '深色主题' else '深色主题'
        self.settings['theme'] = new_theme
        self.save_settings()
        self.apply_current_settings()
        self.log_message(f"已切换到{new_theme}")
        
    def create_test_environment(self):
        """创建测试环境"""
        # 让用户选择文件夹
        test_dir = QFileDialog.getExistingDirectory(
            self, "选择测试文件夹位置",
            str(self.script_dir)
        )
        
        if not test_dir:
            return
            
        try:
            test_dir = Path(test_dir) / "测试环境"
            test_dir.mkdir(exist_ok=True)
            
            # 创建测试Excel文件
            test_data = {
                '序号': ['01', '02', '03', '04', '05'],
                '学号': ['20250001', '20250002', '20250003', '20250004', '20250005'],
                '姓名': ['张三', '李四', '王五', '赵六', '钱七']
            }
            df = pd.DataFrame(test_data)
            excel_path = test_dir / "测试名单.xlsx"
            df.to_excel(excel_path, index=False)
            
            # 创建测试文件
            for name in test_data['姓名']:
                for ext in ['.docx', '.pdf', '.jpg']:
                    file_path = test_dir / f"{name}_作业{ext}"
                    try:
                        file_path.write_text(f"这是{name}的测试文件")
                    except:
                        # 对于图片等二进制文件，需要不同的处理方式
                        pass
                    
            # 更新UI
            self.txt_excel_path.setText(str(excel_path))
            self.txt_source.setText(str(test_dir))
            
            self.log_message("测试环境已创建完成！", "success")
            QMessageBox.information(
                self, "测试环境已创建",
                f"测试环境已创建完成！\n\n"
                f"Excel文件: {excel_path}\n"
                f"源文件夹: {test_dir}\n\n"
                f"包含5个测试文件和对应的Excel名单。"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"创建测试环境失败：{str(e)}")
                
    def check_for_updates(self):
        """检查更新"""
        self.log_message("正在检查更新...", "info")
        
        # 这里可以实现检查更新的逻辑
        # 现在只是模拟
        QTimer.singleShot(1000, lambda: QMessageBox.information(
            self, "检查更新",
            "当前已是最新版本 (v2.3)\n\n"
            "版本: 2.3\n"
            "发布日期: 2025.12.24\n"
            "作者: Mercury\n"
            "© 2025 保留所有权利"
        ))
        
    def show_help(self):
        """显示帮助"""
        dialog = HelpDialog(self)
        dialog.exec_()
        
    def show_about(self):
        """显示关于对话框"""
        dialog = AboutDialog(self)
        dialog.exec_()
        
    def clear_cache(self):
        """清理缓存"""
        reply = QMessageBox.question(
            self, "清理缓存",
            "确定要清理所有缓存数据吗？\n\n"
            "这将删除所有临时文件和缓存数据，但不会影响您的项目文件和设置。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # 清理临时文件
                temp_dir = self.script_dir / "temp"
                if temp_dir.exists():
                    import shutil
                    shutil.rmtree(temp_dir)
                    
                # 清理预览缓存
                preview_cache = self.script_dir / "preview_cache"
                if preview_cache.exists():
                    import shutil
                    shutil.rmtree(preview_cache)
                    
                self.log_message("缓存已清理", "success")
                QMessageBox.information(self, "成功", "缓存已成功清理！")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"清理缓存失败：{str(e)}")
        
    def closeEvent(self, event):
        """关闭事件"""
        # 停止状态栏定时器
        if hasattr(self, 'status_timer'):
            self.status_timer.stop()
            
        # 停止工作线程
        if self.rename_worker and self.rename_worker.isRunning():
            reply = QMessageBox.question(
                self, "确认",
                "当前有任务正在运行，是否强制退出？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.rename_worker.cancel()
                self.rename_worker.wait(2000)  # 等待2秒
            else:
                event.ignore()
                return
                
        # 保存设置
        self.save_settings()
        
        # 清理资源
        if hasattr(self, 'filetype_widget'):
            self.filetype_widget.deleteLater()
            
        if hasattr(self, 'stats_widget'):
            self.stats_widget.deleteLater()
            
        if hasattr(self, 'tab_widget'):
            self.tab_widget.deleteLater()
        
        event.accept()
        
    def keyPressEvent(self, event):
        """按键事件"""
        # 处理快捷键
        if event.key() == Qt.Key_F1:
            self.show_help()
        elif event.key() == Qt.Key_F5:
            self.start_renaming()
        elif event.key() == Qt.Key_Escape and self.processing:
            self.toggle_pause()
        else:
            super().keyPressEvent(event)
            
    def showEvent(self, event):
        """显示事件"""
        super().showEvent(event)
        
        # 窗口显示后，确保标签页滑块初始化
        if hasattr(self, 'tab_widget'):
            QTimer.singleShot(100, self.tab_widget.initialize_slider)
            
    def resizeEvent(self, event):
        """调整大小事件"""
        super().resizeEvent(event)
        
        # 保存窗口大小到设置
        self.settings['window_width'] = self.width()
        self.settings['window_height'] = self.height()
        
    def moveEvent(self, event):
        """移动事件"""
        super().moveEvent(event)
        
        # 保存窗口位置到设置
        self.settings['window_x'] = self.x()
        self.settings['window_y'] = self.y()
        
    def get_application_info(self):
        """
        获取应用程序信息
        
        Returns:
            dict: 应用程序信息
        """
        return {
            'name': '批量重命名文件工具',
            'version': '2.3',
            'author': 'Mercury',
            'release_date': '2025.12.24',
            'python_version': sys.version,
            'qt_version': self._get_qt_version(),
            'platform': platform.platform(),
            'settings_file': str(self.script_dir / "config" / "settings.json"),
            'projects_dir': str(self.script_dir / "projects"),
            'resources_dir': str(self.script_dir / "resources")
        }
        
    def _get_qt_version(self):
        """获取Qt版本"""
        try:
            from PyQt5.QtCore import QT_VERSION_STR
            return QT_VERSION_STR
        except:
            return "Unknown"
            
    def get_current_config(self):
        """
        获取当前配置
        
        Returns:
            dict: 当前配置
        """
        return {
            'excel_path': self.txt_excel_path.text(),
            'source_folder': self.txt_source.text(),
            'name_col': self.txt_name_col.text(),
            'id_col': self.txt_id_col.text(),
            'serial_col': self.txt_serial_col.text(),
            'template': self.txt_template.text(),
            'file_types': self.filetype_widget.get_selected_extensions(),
            'settings': self.settings.copy(),
            'stats': self.stats_widget.get_all_stats(),
            'undo_count': len(self.undo_manager.undo_stack),
            'redo_count': len(self.undo_manager.redo_stack)
        }
        
    def get_performance_info(self):
        """
        获取性能信息
        
        Returns:
            dict: 性能信息
        """
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            
            return {
                'memory_mb': process.memory_info().rss / (1024 * 1024),
                'cpu_percent': process.cpu_percent(),
                'thread_count': process.num_threads(),
                'create_time': process.create_time(),
                'is_running': process.is_running()
            }
        except:
            return {'error': '无法获取性能信息'}
            
    def export_config(self):
        """导出配置"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出配置",
            f"配置_{QDateTime.currentDateTime().toString('yyyyMMdd_hhmmss')}.json",
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                config_data = {
                    'application': self.get_application_info(),
                    'config': self.get_current_config(),
                    'performance': self.get_performance_info(),
                    'exported_at': QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm:ss")
                }
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, ensure_ascii=False, indent=2)
                    
                self.log_message(f"配置已导出到: {file_path}", "success")
                QMessageBox.information(self, "成功", f"配置已成功导出到：\n{file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出配置失败：{str(e)}")
                
    def import_config(self):
        """导入配置"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入配置",
            str(self.script_dir),
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    
                # 应用配置
                if 'config' in config_data:
                    config = config_data['config']
                    
                    if 'excel_path' in config:
                        self.txt_excel_path.setText(config['excel_path'])
                    if 'source_folder' in config:
                        self.txt_source.setText(config['source_folder'])
                    if 'name_col' in config:
                        self.txt_name_col.setText(config['name_col'])
                    if 'id_col' in config:
                        self.txt_id_col.setText(config['id_col'])
                    if 'serial_col' in config:
                        self.txt_serial_col.setText(config['serial_col'])
                    if 'template' in config:
                        self.txt_template.setText(config['template'])
                    if 'file_types' in config:
                        self.filetype_widget.set_selected_extensions(config['file_types'])
                        
                    # 合并设置
                    if 'settings' in config:
                        for key, value in config['settings'].items():
                            self.settings[key] = value
                        self.apply_current_settings()
                        
                self.log_message(f"配置已从 {file_path} 导入", "success")
                QMessageBox.information(self, "成功", "配置已成功导入！")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导入配置失败：{str(e)}")