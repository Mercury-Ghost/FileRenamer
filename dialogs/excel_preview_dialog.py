# -*- coding: utf-8 -*-
"""
Excel预览对话框
支持Excel文件预览、搜索和导出
"""

import os
import time
import pandas as pd
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QAbstractItemView,
    QHeaderView, QMessageBox, QFileDialog, QWidget, QFrame,
    QScrollArea, QTextEdit
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QIcon, QTextCursor

class ExcelPreviewDialog(QDialog):
    """Excel预览对话框，自动适配主题"""
    
    def __init__(self, excel_path, parent=None):
        """
        初始化Excel预览对话框
        
        Args:
            excel_path: Excel文件路径
            parent: 父窗口
        """
        super().__init__(parent)
        self.excel_path = excel_path
        self.parent = parent
        self.df = None
        self.current_page = 0
        self.page_size = 100
        self.filtered_df = None
        self.total_pages = 1
        self.total_rows = 0
        self.init_ui()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle(f"Excel预览 - {os.path.basename(self.excel_path)}")
        self.setMinimumSize(1200, 800)
        
        # 应用主题
        self.apply_theme()
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # 控制面板
        control_layout = QHBoxLayout()
        control_layout.setSpacing(10)
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入关键词搜索...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setMinimumWidth(200)
        self.search_input.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_input)
        control_layout.addLayout(search_layout)
        
        control_layout.addStretch()
        
        # 导出按钮
        self.export_btn = QPushButton("导出为CSV")
        self.export_btn.clicked.connect(self.export_to_csv)
        self.export_btn.setMinimumWidth(100)
        control_layout.addWidget(self.export_btn)
        
        layout.addLayout(control_layout)
        
        # 表格部件
        self.table_widget = QTableWidget()
        self.table_widget.setAlternatingRowColors(True)
        self.table_widget.setSortingEnabled(True)
        self.table_widget.verticalHeader().setVisible(False)
        self.table_widget.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table_widget.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table_widget.horizontalHeader().setStretchLastSection(True)
        
        layout.addWidget(self.table_widget, 1)
        
        # 分页控制
        page_layout = QHBoxLayout()
        page_layout.setSpacing(10)
        
        self.prev_btn = QPushButton("◀ 上一页")
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setEnabled(False)
        
        self.page_label = QLabel("")
        self.page_label.setAlignment(Qt.AlignCenter)
        
        self.next_btn = QPushButton("下一页 ▶")
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setEnabled(False)
        
        page_layout.addWidget(self.prev_btn)
        page_layout.addWidget(self.page_label, 1)
        page_layout.addWidget(self.next_btn)
        
        layout.addLayout(page_layout)
        
        # 状态信息
        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        close_btn.setMinimumWidth(100)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        # 加载数据
        self.load_excel_data()
        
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
                QTableWidget {{
                    background-color: #3c3f41;
                    color: #ffffff;
                    gridline-color: #555555;
                    alternate-background-color: #2f2f2f;
                }}
                QTableWidget::item {{
                    padding: 8px;
                    border-bottom: 1px solid #555555;
                }}
                QTableWidget::item:selected {{
                    background-color: {accent_color};
                    color: white;
                }}
                QHeaderView::section {{
                    background-color: #2b2b2b;
                    color: #ffffff;
                    padding: 10px;
                    border: 1px solid #555555;
                    font-weight: bold;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-size: 11pt;
                }}
                QPushButton:hover {{
                    background-color: {self._darken_color(accent_color)};
                }}
                QPushButton:disabled {{
                    background-color: #555555;
                    color: #999999;
                }}
                QLineEdit {{
                    border: 2px solid #555555;
                    border-radius: 6px;
                    padding: 8px;
                    background: #3c3f41;
                    color: white;
                    min-height: 45px;
                }}
                QLabel {{
                    color: #ffffff;
                }}
                QWidget {{
                    background-color: #2b2b2b;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QDialog {{
                    background-color: #f5f5f5;
                    color: #333333;
                }}
                QTableWidget {{
                    background-color: white;
                    color: #333333;
                    gridline-color: #dddddd;
                    alternate-background-color: #f9f9f9;
                }}
                QTableWidget::item {{
                    padding: 8px;
                    border-bottom: 1px solid #eeeeee;
                }}
                QTableWidget::item:selected {{
                    background-color: {accent_color};
                    color: white;
                }}
                QHeaderView::section {{
                    background-color: #f0f0f0;
                    color: #333333;
                    padding: 10px;
                    border: 1px solid #dddddd;
                    font-weight: bold;
                }}
                QPushButton {{
                    background-color: {accent_color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-size: 11pt;
                }}
                QPushButton:hover {{
                    background-color: {self._darken_color(accent_color)};
                }}
                QPushButton:disabled {{
                    background-color: #cccccc;
                    color: #999999;
                }}
                QLineEdit {{
                    border: 2px solid #dddddd;
                    border-radius: 6px;
                    padding: 8px;
                    background: white;
                    color: #333333;
                    min-height: 45px;
                }}
                QLabel {{
                    color: #333333;
                }}
                QWidget {{
                    background-color: #f5f5f5;
                }}
            """)
            
    def _darken_color(self, hex_color, factor=15):
        """使颜色变暗"""
        color = QColor(hex_color)
        return color.darker(100 + factor).name()
        
    def load_excel_data(self):
        """加载Excel数据"""
        try:
            start_time = time.time()
            
            # 显示加载提示
            self.info_label.setText("正在加载Excel数据...")
            QApplication.processEvents()
            
            # 读取Excel文件
            self.df = pd.read_excel(self.excel_path)
            
            # 重置过滤数据
            self.filtered_df = None
            
            load_time = time.time() - start_time
            
            # 更新表格
            self.table_widget.setColumnCount(len(self.df.columns))
            self.table_widget.setHorizontalHeaderLabels(self.df.columns)
            
            # 更新分页信息
            self.total_rows = len(self.df)
            self.total_pages = max(1, (self.total_rows + self.page_size - 1) // self.page_size)
            
            # 显示第一页
            self.current_page = 0
            self.update_page()
            
            self.info_label.setText(
                f"数据加载完成，共 {self.total_rows} 行 × {len(self.df.columns)} 列，耗时 {load_time:.2f}秒"
            )
            
        except Exception as e:
            error_msg = f"读取Excel文件失败：{str(e)}"
            self.info_label.setText(error_msg)
            QMessageBox.critical(self, "错误", error_msg)
            self.close()
            
    def update_page(self):
        """更新当前页数据"""
        if self.df is None:
            return
            
        # 确定要显示的数据
        display_df = self.filtered_df if self.filtered_df is not None else self.df
        total_rows = len(display_df)
        
        # 计算实际的总页数
        actual_total_pages = max(1, (total_rows + self.page_size - 1) // self.page_size)
        
        # 确保当前页在有效范围内
        if self.current_page >= actual_total_pages:
            self.current_page = max(0, actual_total_pages - 1)
        
        start_row = self.current_page * self.page_size
        end_row = min((self.current_page + 1) * self.page_size, total_rows)
        
        if total_rows == 0:
            page_df = pd.DataFrame()
        else:
            page_df = display_df.iloc[start_row:end_row]
        
        # 清空表格
        self.table_widget.setRowCount(0)
        
        # 设置行数
        self.table_widget.setRowCount(len(page_df))
        
        # 填充数据
        for i in range(len(page_df)):
            for j in range(len(page_df.columns)):
                value = page_df.iat[i, j]
                item = QTableWidgetItem(str(value) if not pd.isna(value) else "")
                
                # 设置文本居中
                item.setTextAlignment(Qt.AlignCenter)
                    
                self.table_widget.setItem(i, j, item)
        
        # 更新分页控制
        self.page_label.setText(f"第 {self.current_page + 1} 页 / 共 {actual_total_pages} 页")
        self.prev_btn.setEnabled(self.current_page > 0)
        self.next_btn.setEnabled(self.current_page < actual_total_pages - 1 and total_rows > 0)
        
        # 自动调整列宽
        if len(page_df) > 0:
            self.table_widget.resizeColumnsToContents()
        
        # 设置行高
        for i in range(self.table_widget.rowCount()):
            self.table_widget.setRowHeight(i, 35)
            
    def prev_page(self):
        """上一页"""
        if self.current_page > 0:
            self.current_page -= 1
            self.update_page()
            
    def next_page(self):
        """下一页"""
        if self.df is not None:
            display_df = self.filtered_df if self.filtered_df is not None else self.df
            total_rows = len(display_df)
            total_pages = max(1, (total_rows + self.page_size - 1) // self.page_size)
            
            if self.current_page < total_pages - 1:
                self.current_page += 1
                self.update_page()
            
    def on_search_changed(self):
        """搜索文本改变"""
        search_text = self.search_input.text().strip().lower()
        
        if not search_text or self.df is None:
            self.filtered_df = None
            self.current_page = 0
            self.update_page()
            self.info_label.setText("已清除搜索")
            return
            
        # 搜索数据
        try:
            mask = self.df.applymap(
                lambda x: search_text in str(x).lower() if not pd.isna(x) else False
            ).any(axis=1)
            
            self.filtered_df = self.df[mask]
            filtered_count = len(self.filtered_df)
            
            # 更新分页信息
            self.total_pages = max(1, (filtered_count + self.page_size - 1) // self.page_size)
            self.current_page = 0
            
            self.update_page()
            
            if filtered_count > 0:
                self.info_label.setText(f"找到 {filtered_count} 条匹配记录")
            else:
                self.info_label.setText(f"未找到包含 '{search_text}' 的记录")
            
        except Exception as e:
            self.info_label.setText(f"搜索时发生错误: {str(e)}")
            
    def export_to_csv(self):
        """导出为CSV"""
        if self.df is None:
            return
            
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出为CSV", 
            f"{os.path.splitext(self.excel_path)[0]}.csv",
            "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                # 如果有关键字过滤，导出过滤后的数据
                export_df = self.filtered_df if self.filtered_df is not None else self.df
                export_df.to_csv(file_path, index=False, encoding='utf-8-sig')
                
                QMessageBox.information(self, "成功", f"数据已成功导出到：\n{file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败：{str(e)}")
    
    def closeEvent(self, event):
        """关闭事件"""
        # 清理资源
        self.df = None
        self.filtered_df = None
        event.accept()