"""
日志输出面板组件

显示应用程序的运行日志信息。
"""

import customtkinter as ctk
from typing import Optional
from datetime import datetime

from ..styles import styles


class LogPanel(ctk.CTkFrame):
    """
    日志输出面板
    
    显示应用程序的运行日志，支持滚动和自动清理。
    """
    
    MAX_LINES = 1000  # 最大日志行数
    
    def __init__(self, master, height: int = 200, **kwargs):
        """
        初始化日志面板
        
        Args:
            master: 父容器
            height: 面板高度
        """
        frame_config = styles.get_frame_config('card')
        super().__init__(master, **frame_config, **kwargs)
        
        self._height = height
        self._line_count = 0
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 标题栏
        header_frame = ctk.CTkFrame(self, fg_color='transparent')
        header_frame.pack(fill=ctk.X, padx=styles.SPACING['md'], pady=(styles.SPACING['md'], 0))
        
        # 标题
        title_label = ctk.CTkLabel(
            header_frame,
            text="日志输出",
            **styles.get_label_config('subheading')
        )
        title_label.pack(side=ctk.LEFT)
        
        # 清除按钮
        clear_btn = ctk.CTkButton(
            header_frame,
            text="清除",
            width=60,
            height=28,
            **styles.get_button_config('text'),
            command=self.clear
        )
        clear_btn.pack(side=ctk.RIGHT)
        
        # 日志文本框
        self.log_textbox = ctk.CTkTextbox(
            self,
            **styles.get_textbox_config(),
            height=self._height,
            state='disabled',
            wrap='word'
        )
        self.log_textbox.pack(
            fill=ctk.BOTH, 
            expand=True, 
            padx=styles.SPACING['md'], 
            pady=styles.SPACING['md']
        )
    
    def log(self, message: str, level: str = 'info'):
        """
        添加日志消息
        
        Args:
            message: 日志消息
            level: 日志级别 ('info', 'warning', 'error', 'success')
        """
        # 获取时间戳
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        # 根据级别添加前缀
        prefix_map = {
            'info': '[INFO]',
            'warning': '[WARN]',
            'error': '[ERROR]',
            'success': '[OK]'
        }
        prefix = prefix_map.get(level, '[INFO]')
        
        # 格式化消息
        formatted_message = f"[{timestamp}] {prefix} {message}\n"
        
        # 添加到文本框
        self.log_textbox.configure(state='normal')
        self.log_textbox.insert('end', formatted_message)
        self.log_textbox.see('end')
        self.log_textbox.configure(state='disabled')
        
        self._line_count += 1
        
        # 自动清理过多的日志
        if self._line_count > self.MAX_LINES:
            self._trim_logs()
        
        self.update_idletasks()
    
    def _trim_logs(self):
        """清理过多的日志行"""
        self.log_textbox.configure(state='normal')
        
        # 删除前半部分的日志
        lines_to_delete = self.MAX_LINES // 2
        self.log_textbox.delete('1.0', f'{lines_to_delete}.0')
        self._line_count -= lines_to_delete
        
        self.log_textbox.configure(state='disabled')
    
    def clear(self):
        """清除所有日志"""
        self.log_textbox.configure(state='normal')
        self.log_textbox.delete('1.0', 'end')
        self.log_textbox.configure(state='disabled')
        self._line_count = 0
    
    def get_logs(self) -> str:
        """获取所有日志文本"""
        return self.log_textbox.get('1.0', 'end-1c')
    
    def info(self, message: str):
        """记录信息日志"""
        self.log(message, 'info')
    
    def warning(self, message: str):
        """记录警告日志"""
        self.log(message, 'warning')
    
    def error(self, message: str):
        """记录错误日志"""
        self.log(message, 'error')
    
    def success(self, message: str):
        """记录成功日志"""
        self.log(message, 'success')

