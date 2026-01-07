# -*- coding: utf-8 -*-
"""
重命名工作线程
处理文件重命名的后台任务
"""

import os
import re
import threading
import pandas as pd
from pathlib import Path
from collections import defaultdict
from PyQt5.QtCore import QThread, pyqtSignal

class RenameWorker(QThread):
    """重命名工作线程"""
    
    # 定义信号
    progress_updated = pyqtSignal(int, str)  # 进度更新 (百分比, 消息)
    file_processed = pyqtSignal(str, str, str)  # 文件处理 (旧文件名, 新文件名, 状态)
    log_message = pyqtSignal(str, str)  # 日志消息 (消息, 级别)
    finished = pyqtSignal(int, int, int, int)  # 完成信号 (成功, 失败, 跳过, 总数)
    error_occurred = pyqtSignal(str, str)  # 错误发生 (错误消息, 详细信息)
    
    def __init__(self, excel_path, source_folder, name_col, id_col, serial_col, 
                 template, supported_extensions, settings, undo_manager):
        """
        初始化重命名工作线程
        
        Args:
            excel_path: Excel文件路径
            source_folder: 源文件夹路径
            name_col: 姓名列名
            id_col: 学号列名
            serial_col: 序号列名
            template: 模板字符串
            supported_extensions: 支持的文件扩展名列表
            settings: 设置字典
            undo_manager: 撤销管理器
        """
        super().__init__()
        self.excel_path = excel_path
        self.source_folder = source_folder
        self.name_col = name_col
        self.id_col = id_col
        self.serial_col = serial_col
        self.template = template
        self.supported_extensions = supported_extensions
        self.settings = settings
        self.undo_manager = undo_manager
        
        self.is_paused = False
        self.is_cancelled = False
        self.lock = threading.Lock()
        
        # 统计数据
        self.success_count = 0
        self.failed_count = 0
        self.skipped_count = 0
        self.total_count = 0
        
    def pause(self):
        """暂停处理"""
        with self.lock:
            self.is_paused = True
            self.log_message.emit("处理已暂停", "warning")
            
    def resume(self):
        """恢复处理"""
        with self.lock:
            self.is_paused = False
            self.log_message.emit("继续处理...", "info")
            
    def cancel(self):
        """取消处理"""
        with self.lock:
            self.is_cancelled = True
            self.log_message.emit("处理已被用户取消", "info")
            
    def wait_if_paused(self):
        """如果暂停则等待"""
        while True:
            with self.lock:
                if not self.is_paused or self.is_cancelled:
                    break
            self.msleep(100)  # 休眠100毫秒
            self.progress_updated.emit(0, "处理已暂停...")
            
    def run(self):
        """运行线程"""
        try:
            # 重置统计数据
            self.success_count = 0
            self.failed_count = 0
            self.skipped_count = 0
            self.total_count = 0
            
            # 读取Excel数据
            self.log_message.emit("正在读取Excel数据...", "info")
            df = self._read_excel_data()
            
            if df is None:
                self.error_occurred.emit("读取Excel数据失败", "请检查Excel文件格式和路径")
                self.finished.emit(0, 0, 0, 0)
                return
            
            # 处理序号列
            has_serial = self.serial_col in df.columns
            if not has_serial:
                self.log_message.emit(f"未找到序号列 '{self.serial_col}'，将使用学号代替", "warning")
                df[self.serial_col] = df[self.id_col]
                
            # 创建姓名到信息的映射（处理重复姓名）
            name_to_records = self._create_name_mapping(df)
            
            # 获取文件列表
            all_files = self._get_file_list()
            self.total_count = len(all_files)
            
            if self.total_count == 0:
                self.log_message.emit("没有找到符合条件的文件", "warning")
                self.finished.emit(0, 0, 0, 0)
                return
                
            self.log_message.emit(f"找到 {self.total_count} 个需要处理的文件", "info")
            
            # 处理文件
            self._process_files(all_files, name_to_records)
            
            # 发送完成信号
            self.finished.emit(self.success_count, self.failed_count, self.skipped_count, self.total_count)
            
        except Exception as e:
            error_msg = f"处理过程中发生错误: {str(e)}"
            error_details = traceback.format_exc()
            self.error_occurred.emit(error_msg, error_details)
            self.log_message.emit(error_msg, "error")
            self.finished.emit(0, 0, 0, 0)
    
    def _read_excel_data(self):
        """读取Excel数据"""
        try:
            df = pd.read_excel(self.excel_path)
            
            # 检查必要列
            required_columns = [self.name_col, self.id_col]
            missing_columns = []
            for col in required_columns:
                if col not in df.columns:
                    missing_columns.append(col)
            
            if missing_columns:
                error_msg = f"Excel文件中缺少必要的列: {', '.join(missing_columns)}"
                self.log_message.emit(error_msg, "error")
                return None
                
            return df
            
        except Exception as e:
            self.log_message.emit(f"读取Excel文件失败：{str(e)}", "error")
            return None
    
    def _create_name_mapping(self, df):
        """创建姓名到信息的映射"""
        name_to_records = defaultdict(list)
        
        for idx, row in df.iterrows():
            name = str(row[self.name_col]).strip()
            student_id = str(row[self.id_col]).strip()
            serial = str(row[self.serial_col]).strip()
            
            record = {
                'index': idx,
                '序号': serial,
                '学号': student_id,
                '姓名': name
            }
            
            name_to_records[name].append(record)
            
        # 记录重复姓名
        duplicate_names = [name for name, records in name_to_records.items() if len(records) > 1]
        if duplicate_names:
            self.log_message.emit(f"发现 {len(duplicate_names)} 个重复姓名，将使用第一条记录", "warning")
            
        return name_to_records
    
    def _get_file_list(self):
        """获取文件列表"""
        source_path = Path(self.source_folder)
        all_files = []
        processed_set = set()  # 用于跟踪已处理的文件
        
        for ext in self.supported_extensions:
            # 只搜索小写扩展名，避免大小写不同导致的重复
            pattern = f"*{ext.lower()}"
            try:
                for file_path in source_path.glob(pattern):
                    file_name_lower = file_path.name.lower()
                    if file_name_lower not in processed_set:
                        processed_set.add(file_name_lower)
                        all_files.append((file_path.parent, file_path.name, file_path))
            except Exception as e:
                self.log_message.emit(f"搜索文件时出错: {str(e)}", "warning")
        
        return all_files
    
    def _process_files(self, all_files, name_to_records):
        """处理文件"""
        total_files = len(all_files)
        
        for i, (parent, name, file_path) in enumerate(all_files):
            # 检查是否取消
            if self.is_cancelled:
                self.log_message.emit("处理已被用户取消", "info")
                break
                
            # 检查是否暂停
            self.wait_if_paused()
            if self.is_cancelled:
                break
                
            # 更新进度
            progress = int((i + 1) / total_files * 100)
            self.progress_updated.emit(progress, f"处理中... ({i + 1}/{total_files})")
            
            try:
                old_filename = file_path.name
                old_stem = file_path.stem
                
                # 提取姓名
                extracted_name = self._extract_name(old_stem, name_to_records)
                
                if not extracted_name:
                    self.skipped_count += 1
                    self.file_processed.emit(old_filename, "", "skipped")
                    self.log_message.emit(f"无法从 '{old_filename}' 中提取姓名，跳过", "warning")
                    continue
                    
                # 获取学生信息（如果有多个记录，使用第一个）
                records = name_to_records.get(extracted_name)
                if not records:
                    self.skipped_count += 1
                    self.file_processed.emit(old_filename, "", "skipped")
                    self.log_message.emit(f"未找到 '{extracted_name}' 的信息，跳过", "warning")
                    continue
                    
                info = records[0]  # 使用第一个记录
                
                # 生成新文件名
                new_filename = self._generate_new_filename(info, file_path.suffix)
                
                # 检查是否与旧文件名相同
                if new_filename == old_filename:
                    self.skipped_count += 1
                    self.file_processed.emit(old_filename, "", "skipped")
                    self.log_message.emit(f"文件名未变化，跳过: {old_filename}", "warning")
                    continue
                    
                # 执行重命名
                if self._rename_file(file_path, new_filename):
                    self.success_count += 1
                    self.file_processed.emit(old_filename, new_filename, "success")
                    self.log_message.emit(f"{old_filename} → {new_filename}", "success")
                else:
                    self.failed_count += 1
                    self.file_processed.emit(old_filename, "", "failed")
                    
            except Exception as e:
                self.failed_count += 1
                self.file_processed.emit(old_filename if 'old_filename' in locals() else "未知文件", "", "failed")
                self.log_message.emit(f"处理文件时出错: {str(e)}", "error")
    
    def _extract_name(self, filename, name_to_records):
        """从文件名中提取姓名"""
        extracted_name = None
        
        # 策略1：完全匹配
        for name_key in name_to_records.keys():
            if name_key in filename:
                extracted_name = name_key
                break
                
        # 策略2：部分匹配（前2个字符）
        if not extracted_name:
            for name_key in name_to_records.keys():
                if len(name_key) >= 2 and name_key[:2] in filename:
                    extracted_name = name_key
                    break
                    
        return extracted_name
    
    def _generate_new_filename(self, info, suffix):
        """生成新文件名"""
        new_filename = self.template
        
        # 替换变量
        for var in ["序号", "学号", "姓名"]:
            if f"{{{var}}}" in new_filename and var in info:
                new_filename = new_filename.replace(f"{{{var}}}", str(info[var]))
                
        # 添加扩展名
        new_filename += suffix
        
        # 清理非法字符
        illegal_chars = r'[<>:"/\\|?*]'
        new_filename = re.sub(illegal_chars, '_', new_filename)
        new_filename = re.sub(r'\s+', ' ', new_filename).strip()
        
        return new_filename
    
    def _rename_file(self, file_path, new_filename):
        """重命名文件"""
        try:
            source_path = Path(self.source_folder)
            new_file_path = source_path / new_filename
            
            # 处理重名文件
            counter = 1
            original_new_filename = new_filename
            
            while new_file_path.exists() and new_file_path != file_path:
                name_part, ext_part = os.path.splitext(original_new_filename)
                new_filename = f"{name_part}_{counter}{ext_part}"
                new_file_path = source_path / new_filename
                counter += 1
                
            # 执行重命名
            file_path.rename(new_file_path)
            
            # 记录撤销操作
            self.undo_manager.add_operation('rename', file_path, new_file_path)
            
            return True
            
        except Exception as e:
            self.log_message.emit(f"重命名失败: {file_path.name} → {str(e)}", "error")
            return False
    
    def get_stats(self):
        """
        获取处理统计
        
        Returns:
            dict: 统计信息
        """
        return {
            'success': self.success_count,
            'failed': self.failed_count,
            'skipped': self.skipped_count,
            'total': self.total_count
        }