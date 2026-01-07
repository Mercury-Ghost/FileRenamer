# -*- coding: utf-8 -*-
"""
撤销/重做管理器
支持文件重命名操作的撤销和重做
"""

import time
import threading
from pathlib import Path

class UndoManager:
    """撤销/重做管理器"""
    
    def __init__(self, max_size=100):
        """
        初始化撤销管理器
        
        Args:
            max_size: 最大操作栈大小
        """
        self.undo_stack = []
        self.redo_stack = []
        self.max_size = max_size
        self.lock = threading.Lock()
        
    def add_operation(self, operation_type, old_path, new_path, metadata=None):
        """
        添加操作到撤销栈
        
        Args:
            operation_type: 操作类型
            old_path: 原文件路径
            new_path: 新文件路径
            metadata: 附加元数据
        """
        with self.lock:
            operation = {
                'type': operation_type,
                'old_path': str(old_path),
                'new_path': str(new_path),
                'timestamp': time.time(),
                'metadata': metadata or {}
            }
            
            self.undo_stack.append(operation)
            
            # 限制栈大小
            if len(self.undo_stack) > self.max_size:
                self.undo_stack.pop(0)
            
            # 清空重做栈
            self.redo_stack.clear()
            
    def can_undo(self):
        """
        是否可以撤销
        
        Returns:
            bool: 是否可以撤销
        """
        return len(self.undo_stack) > 0
        
    def can_redo(self):
        """
        是否可以重做
        
        Returns:
            bool: 是否可以重做
        """
        return len(self.redo_stack) > 0
        
    def undo(self):
        """
        执行撤销
        
        Returns:
            dict or None: 撤销的操作信息，如果失败则返回None
        """
        if not self.can_undo():
            return None
            
        with self.lock:
            operation = self.undo_stack.pop()
            
            # 检查文件是否存在
            old_path = Path(operation['old_path'])
            new_path = Path(operation['new_path'])
            
            if new_path.exists():
                try:
                    new_path.rename(old_path)
                    self.redo_stack.append(operation)
                    return operation
                except Exception as e:
                    # 恢复操作到栈中
                    self.undo_stack.append(operation)
                    raise e
                    
        return None
        
    def redo(self):
        """
        执行重做
        
        Returns:
            dict or None: 重做的操作信息，如果失败则返回None
        """
        if not self.can_redo():
            return None
            
        with self.lock:
            operation = self.redo_stack.pop()
            
            old_path = Path(operation['old_path'])
            new_path = Path(operation['new_path'])
            
            if old_path.exists():
                try:
                    old_path.rename(new_path)
                    self.undo_stack.append(operation)
                    return operation
                except Exception as e:
                    # 恢复操作到栈中
                    self.redo_stack.append(operation)
                    raise e
                    
        return None
        
    def clear(self):
        """清空所有操作"""
        with self.lock:
            self.undo_stack.clear()
            self.redo_stack.clear()
            
    def get_undo_info(self):
        """
        获取撤销信息
        
        Returns:
            str or None: 撤销信息，如果无操作则返回None
        """
        if not self.undo_stack:
            return None
            
        operation = self.undo_stack[-1]
        return f"撤销: {Path(operation['new_path']).name} → {Path(operation['old_path']).name}"
        
    def get_redo_info(self):
        """
        获取重做信息
        
        Returns:
            str or None: 重做信息，如果无操作则返回None
        """
        if not self.redo_stack:
            return None
            
        operation = self.redo_stack[-1]
        return f"重做: {Path(operation['old_path']).name} → {Path(operation['new_path']).name}"
    
    def get_stats(self):
        """
        获取撤销管理器统计信息
        
        Returns:
            dict: 统计信息
        """
        return {
            'undo_count': len(self.undo_stack),
            'redo_count': len(self.redo_stack),
            'max_size': self.max_size
        }