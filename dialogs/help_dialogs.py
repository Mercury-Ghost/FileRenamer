# -*- coding: utf-8 -*-
"""
帮助对话框
包含使用说明和关于对话框
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QDialogButtonBox, QWidget, QScrollArea,
    QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QFont, QDesktopServices, QTextCursor, QTextCharFormat

class HelpDialog(QDialog):
    """使用说明对话框"""
    
    def __init__(self, parent=None):
        """
        初始化帮助对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("使用说明")
        self.setMinimumSize(700, 600)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # 内容部件
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("📖 批量重命名文件工具 - 使用说明")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title_label)
        
        # 分割线
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setMaximumHeight(1)
        layout.addWidget(separator)
        
        # 帮助文本
        help_text = self._create_help_text()
        help_text_edit = QTextEdit()
        help_text_edit.setReadOnly(True)
        help_text_edit.setHtml(help_text)
        
        layout.addWidget(help_text_edit, 1)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        
        layout.addWidget(button_box)
        
        scroll_area.setWidget(content_widget)
        
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll_area)
        
        # 应用主题
        self.apply_theme()
        
    def apply_theme(self):
        """应用主题样式"""
        if self.parent and hasattr(self.parent, 'settings'):
            theme = self.parent.settings.get('theme', '深色主题')
            accent_color = self.parent.settings.get('accent_color', '#3498db')
        else:
            theme = '深色主题'
            accent_color = '#3498db'
        
        if theme == '深色主题':
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #2b2b2b;
                    color: #ffffff;
                }}
                QTextEdit {{
                    background-color: #3c3f41;
                    color: #ffffff;
                    border: 1px solid #555555;
                    border-radius: 6px;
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
                    background-color: {self._darken_color(accent_color)};
                }}
                QFrame {{
                    color: #555555;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #f5f5f5;
                    color: #333333;
                }}
                QTextEdit {{
                    background-color: white;
                    color: #333333;
                    border: 1px solid #dddddd;
                    border-radius: 6px;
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
                    background-color: {self._darken_color(accent_color)};
                }}
                QFrame {{
                    color: #dddddd;
                }}
            """)
    
    def _darken_color(self, hex_color, factor=15):
        """使颜色变暗"""
        color = QColor(hex_color)
        return color.darker(100 + factor).name()
    
    def _create_help_text(self):
        """创建帮助文本"""
        return """
        <h2>批量重命名文件工具 - 使用说明</h2>
        
        <h3>📊 数据准备</h3>
        <ol>
            <li>选择包含名单的Excel文件（支持.xlsx, .xls, .csv格式）</li>
            <li>选择包含待处理文件的源文件夹</li>
            <li>点击"预览Excel数据"查看文件内容</li>
            <li>点击"验证格式"检查Excel列名是否正确</li>
        </ol>
        
        <h3>⚙️ 参数设置</h3>
        <ol>
            <li>设置Excel中的列名（姓名、学号、序号）</li>
            <li>选择需要处理的文件类型</li>
            <li>使用快速选择按钮：全选、全不选、仅文档、仅图片、仅媒体、仅压缩等</li>
        </ol>
        
        <h3>🎨 模板设置</h3>
        <ol>
            <li>选择预设模板或自定义模板</li>
            <li>使用变量按钮插入 {序号}、{学号}、{姓名}</li>
            <li>使用分隔符按钮插入分隔符</li>
            <li>您也可以在模板中输入任意字符作为固定文本</li>
            <li>实时预览模板效果</li>
        </ol>
        
        <h3>🚀 执行与日志</h3>
        <ol>
            <li>点击"开始重命名"开始处理</li>
            <li>使用"暂停"按钮暂停处理</li>
            <li>使用"撤销"/"重做"按钮管理操作</li>
            <li>查看统计信息和操作日志</li>
            <li>导出日志或复制到剪贴板</li>
        </ol>
        
        <h3>🎬 个性化设置</h3>
        <ul>
            <li>设置动画速度和主题</li>
            <li>选择字体和字号</li>
            <li>调整控件大小和间距</li>
            <li>配置性能参数</li>
        </ul>
        
        <h3>💡 提示</h3>
        <ul>
            <li>文件名中必须包含学生姓名才能正确匹配</li>
            <li>如果Excel中没有序号列，程序会自动使用学号代替</li>
            <li>重名文件会自动添加序号（如：文件名_1.docx）</li>
            <li>支持撤销/重做操作（最多100步）</li>
            <li>自定义模板中除了变量外，可以输入任意字符作为固定文本</li>
            <li>支持多种文件类型：文档、表格、图片、媒体、压缩包等</li>
            <li>程序会自动跳过无法处理的文件并记录在日志中</li>
        </ul>
        
        <h3>❓ 常见问题</h3>
        <ul>
            <li><strong>Q: 为什么有些文件没有被重命名？</strong><br>
            A: 可能是因为文件名中没有找到对应的学生姓名，或者文件类型不在选择范围内。</li>
            
            <li><strong>Q: 如何处理重复的文件名？</strong><br>
            A: 程序会自动为重复的文件名添加序号，如：文件名_1.docx。</li>
            
            <li><strong>Q: 如何撤销操作？</strong><br>
            A: 使用菜单栏的"编辑→撤销"或工具栏的"↶ 撤销"按钮。</li>
            
            <li><strong>Q: 程序支持哪些文件格式？</strong><br>
            A: 支持常见的文档、图片、媒体、压缩包等格式，可以在"参数设置"标签页中查看和选择。</li>
        </ul>
        
        <h3>📞 技术支持</h3>
        <p>如果您遇到问题或有建议，请联系：</p>
        <ul>
            <li>Email: support@example.com</li>
            <li>GitHub: https://github.com/yourusername/file-renamer-tool</li>
        </ul>
        """

class AboutDialog(QDialog):
    """关于对话框"""
    
    def __init__(self, parent=None):
        """
        初始化关于对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.parent = parent
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("关于")
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 图标和标题
        header_layout = QHBoxLayout()
        
        # 标题
        title_label = QLabel("批量重命名文件工具")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # 版本信息
        version_label = QLabel("版本: 2.3")
        version_label.setStyleSheet("font-size: 14pt; color: #7f8c8d;")
        layout.addWidget(version_label)
        
        # 分割线
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setMaximumHeight(1)
        layout.addWidget(separator)
        
        # 关于文本
        about_text = self._create_about_text()
        about_text_edit = QTextEdit()
        about_text_edit.setReadOnly(True)
        about_text_edit.setHtml(about_text)
        
        layout.addWidget(about_text_edit, 1)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        
        layout.addWidget(button_box)
        
        # 应用主题
        self.apply_theme()
        
    def apply_theme(self):
        """应用主题样式"""
        if self.parent and hasattr(self.parent, 'settings'):
            theme = self.parent.settings.get('theme', '深色主题')
            accent_color = self.parent.settings.get('accent_color', '#3498db')
        else:
            theme = '深色主题'
            accent_color = '#3498db'
        
        if theme == '深色主题':
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #2b2b2b;
                    color: #ffffff;
                }}
                QTextEdit {{
                    background-color: #3c3f41;
                    color: #ffffff;
                    border: 1px solid #555555;
                    border-radius: 6px;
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
                    background-color: {self._darken_color(accent_color)};
                }}
                QFrame {{
                    color: #555555;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #f5f5f5;
                    color: #333333;
                }}
                QTextEdit {{
                    background-color: white;
                    color: #333333;
                    border: 1px solid #dddddd;
                    border-radius: 6px;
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
                    background-color: {self._darken_color(accent_color)};
                }}
                QFrame {{
                    color: #dddddd;
                }}
            """)
    
    def _darken_color(self, hex_color, factor=15):
        """使颜色变暗"""
        color = QColor(hex_color)
        return color.darker(100 + factor).name()
    
    def _create_about_text(self):
        """创建关于文本"""
        return """
        <h2>批量重命名文件工具</h2>
        
        <p><strong>版本:</strong> 2.3</p>
        <p><strong>作者:</strong> Mercury</p>
        <p><strong>发布日期:</strong> 2025.12.24</p>
        <p><strong>许可证:</strong> MIT License</p>
        
        <h3>主要功能:</h3>
        <ul>
            <li>根据Excel名单批量重命名文件</li>
            <li>支持原地重命名和模板自定义</li>
            <li>智能姓名匹配算法</li>
            <li>个性化主题和动画效果</li>
            <li>详细的处理日志和统计信息</li>
            <li>Excel数据预览和验证</li>
            <li>支持多种文件类型</li>
            <li>撤销/重做功能</li>
            <li>多线程处理，保持UI响应</li>
        </ul>
        
        <h3>技术特点:</h3>
        <ul>
            <li>基于PyQt5的现代化GUI界面</li>
            <li>支持深色/浅色主题切换</li>
            <li>流畅的动画效果</li>
            <li>高效的文件处理算法</li>
            <li>完善的错误处理和日志系统</li>
            <li>模块化设计，易于维护和扩展</li>
        </ul>
        
        <h3>依赖库:</h3>
        <ul>
            <li>PyQt5 >= 5.15.0</li>
            <li>pandas >= 1.3.0</li>
            <li>openpyxl >= 3.0.0</li>
            <li>xlrd >= 2.0.0</li>
            <li>psutil >= 5.8.0</li>
        </ul>
        
        <h3>系统要求:</h3>
        <ul>
            <li>Windows 7/8/10/11</li>
            <li>macOS 10.13+</li>
            <li>Linux with Qt5 support</li>
            <li>Python 3.7+</li>
        </ul>
        
        <p><strong>版权声明:</strong> © 2025 Mercury. 保留所有权利。</p>
        <p>本软件按"原样"提供，不提供任何明示或暗示的保证。</p>
        <p>使用本软件即表示您同意承担所有风险。</p>
        
        <h3>致谢:</h3>
        <p>感谢所有开源项目的贡献者，特别感谢：</p>
        <ul>
            <li>PyQt/PySide 开发团队</li>
            <li>pandas 数据科学库团队</li>
            <li>所有测试用户和反馈者</li>
        </ul>
        """