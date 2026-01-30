"""
带标签的输入框组件

提供统一风格的带标签输入框，可选浏览按钮。
"""

import customtkinter as ctk
from typing import Optional, Callable
from tkinter import filedialog

from ..styles import styles


class LabeledEntry(ctk.CTkFrame):
    """
    带标签的输入框组件
    
    包含标签、输入框和可选的浏览按钮。
    """
    
    def __init__(
        self,
        master,
        label: str,
        placeholder: str = "",
        default_value: str = "",
        browse_mode: Optional[str] = None,
        browse_title: str = "",
        browse_filetypes: list = None,
        on_change: Optional[Callable[[str], None]] = None,
        label_width: int = 120,
        **kwargs
    ):
        """
        初始化带标签的输入框
        
        Args:
            master: 父容器
            label: 标签文本
            placeholder: 占位符文本
            default_value: 默认值
            browse_mode: 浏览模式 ('file', 'directory', 'save', None)
            browse_title: 浏览对话框标题
            browse_filetypes: 文件类型过滤器
            on_change: 值改变回调函数
            label_width: 标签宽度
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self._browse_mode = browse_mode
        self._browse_title = browse_title
        self._browse_filetypes = browse_filetypes or [("所有文件", "*.*")]
        self._on_change = on_change
        self._label_width = label_width
        
        self._create_widgets(label, placeholder, default_value)
    
    def _create_widgets(self, label: str, placeholder: str, default_value: str):
        """创建界面元素"""
        # 标签
        self.label = ctk.CTkLabel(
            self,
            text=label,
            width=self._label_width,
            anchor='w',
            **styles.get_label_config('body')
        )
        self.label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        # 输入框
        entry_config = styles.get_entry_config()
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            **entry_config
        )
        self.entry.pack(side=ctk.LEFT, fill=ctk.X, expand=True)
        
        if default_value:
            self.entry.insert(0, default_value)
        
        # 绑定变化事件
        self.entry.bind('<KeyRelease>', self._on_entry_change)
        
        # 浏览按钮（如果需要）
        if self._browse_mode:
            self.browse_btn = ctk.CTkButton(
                self,
                text="浏览...",
                width=70,
                height=36,
                **styles.get_button_config('secondary'),
                command=self._browse
            )
            self.browse_btn.pack(side=ctk.RIGHT, padx=(styles.SPACING['sm'], 0))
    
    def _browse(self):
        """打开浏览对话框"""
        result = None
        
        if self._browse_mode == 'file':
            result = filedialog.askopenfilename(
                title=self._browse_title,
                filetypes=self._browse_filetypes
            )
        elif self._browse_mode == 'directory':
            result = filedialog.askdirectory(
                title=self._browse_title
            )
        elif self._browse_mode == 'save':
            result = filedialog.asksaveasfilename(
                title=self._browse_title,
                filetypes=self._browse_filetypes
            )
        
        if result:
            self.set(result)
    
    def _on_entry_change(self, event=None):
        """输入框内容改变回调"""
        if self._on_change:
            self._on_change(self.get())
    
    def get(self) -> str:
        """获取输入框的值"""
        return self.entry.get()
    
    def set(self, value: str):
        """设置输入框的值"""
        self.entry.delete(0, ctk.END)
        self.entry.insert(0, value)
        self._on_entry_change()
    
    def clear(self):
        """清空输入框"""
        self.entry.delete(0, ctk.END)
        self._on_entry_change()
    
    def set_state(self, state: str):
        """
        设置输入框状态
        
        Args:
            state: 'normal', 'disabled', 'readonly'
        """
        self.entry.configure(state=state)
        
        if hasattr(self, 'browse_btn'):
            btn_state = 'normal' if state == 'normal' else 'disabled'
            self.browse_btn.configure(state=btn_state)

