"""
进度显示面板组件

显示任务执行进度和状态信息。
"""

import customtkinter as ctk
from typing import Optional

from ..styles import styles


class ProgressPanel(ctk.CTkFrame):
    """
    进度显示面板
    
    包含进度条和状态标签，用于显示任务执行进度。
    """
    
    def __init__(self, master, **kwargs):
        """
        初始化进度面板
        
        Args:
            master: 父容器
        """
        super().__init__(master, **styles.get_frame_config(), **kwargs)
        
        self._progress_value = 0.0
        self._status_text = "就绪"
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 进度条
        self.progress_bar = ctk.CTkProgressBar(
            self,
            **styles.get_progressbar_config(),
            width=400
        )
        self.progress_bar.pack(fill=ctk.X, padx=styles.SPACING['md'], pady=(styles.SPACING['md'], styles.SPACING['sm']))
        self.progress_bar.set(0)
        
        # 状态标签
        self.status_label = ctk.CTkLabel(
            self,
            text=self._status_text,
            **styles.get_label_config('caption'),
            anchor='e'
        )
        self.status_label.pack(fill=ctk.X, padx=styles.SPACING['md'], pady=(0, styles.SPACING['md']))
    
    def update_progress(self, value: float, status: Optional[str] = None):
        """
        更新进度
        
        Args:
            value: 进度值 (0-100)
            status: 状态文本
        """
        self._progress_value = value / 100.0
        self.progress_bar.set(self._progress_value)
        
        if status:
            self._status_text = status
            self.status_label.configure(text=status)
        
        self.update_idletasks()
    
    def reset(self):
        """重置进度"""
        self.update_progress(0, "就绪")
    
    @property
    def progress(self) -> float:
        """获取当前进度值 (0-100)"""
        return self._progress_value * 100
    
    @property
    def status(self) -> str:
        """获取当前状态文本"""
        return self._status_text

