"""
颜色选择器组件

提供主题颜色选择功能，支持预设颜色和随机选择。
"""

import customtkinter as ctk
from typing import Dict, Callable, Optional

from ..styles import styles


class ColorPicker(ctk.CTkFrame):
    """
    颜色选择器组件
    
    显示预设的颜色选项，支持随机颜色选择。
    """
    
    def __init__(
        self,
        master,
        colors: Dict[str, str],
        default_color: str = "#4e9b86",
        on_change: Optional[Callable[[str], None]] = None,
        enable_random: bool = True,
        columns: int = 5,
        **kwargs
    ):
        """
        初始化颜色选择器
        
        Args:
            master: 父容器
            colors: 颜色字典 {名称: 颜色代码}
            default_color: 默认颜色
            on_change: 颜色改变回调
            enable_random: 是否启用随机颜色选项
            columns: 每行显示的颜色数量
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.colors = colors
        self._selected_color = default_color
        self._on_change = on_change
        self._enable_random = enable_random
        self._columns = columns
        self._use_random = False
        self._color_buttons: Dict[str, ctk.CTkButton] = {}
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 随机颜色选项
        if self._enable_random:
            random_frame = ctk.CTkFrame(self, fg_color='transparent')
            random_frame.pack(fill=ctk.X, pady=(0, styles.SPACING['sm']))
            
            self.random_var = ctk.BooleanVar(value=False)
            self.random_checkbox = ctk.CTkCheckBox(
                random_frame,
                text="使用随机颜色",
                variable=self.random_var,
                command=self._on_random_toggle,
                **styles.get_checkbox_config()
            )
            self.random_checkbox.pack(side=ctk.LEFT)
        
        # 颜色网格容器
        self.colors_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.colors_frame.pack(fill=ctk.X)
        
        # 创建颜色按钮
        self._create_color_buttons()
    
    def _create_color_buttons(self):
        """创建颜色按钮"""
        row_frame = None
        
        for i, (name, code) in enumerate(self.colors.items()):
            # 创建新行
            if i % self._columns == 0:
                row_frame = ctk.CTkFrame(self.colors_frame, fg_color='transparent')
                row_frame.pack(fill=ctk.X, pady=2)
            
            # 创建颜色按钮容器
            btn_container = ctk.CTkFrame(row_frame, fg_color='transparent')
            btn_container.pack(side=ctk.LEFT, padx=styles.SPACING['xs'])
            
            # 颜色预览块
            color_preview = ctk.CTkButton(
                btn_container,
                text="",
                width=24,
                height=24,
                corner_radius=4,
                fg_color=code,
                hover_color=code,
                border_width=2,
                border_color=styles.get_color('border'),
                command=lambda c=code: self._select_color(c)
            )
            color_preview.pack(side=ctk.LEFT)
            
            # 颜色名称
            name_label = ctk.CTkLabel(
                btn_container,
                text=name,
                font=styles.get_font('caption'),
                text_color=styles.get_color('text_secondary'),
                cursor='hand2'
            )
            name_label.pack(side=ctk.LEFT, padx=(4, 0))
            name_label.bind('<Button-1>', lambda e, c=code: self._select_color(c))
            
            # 保存引用
            self._color_buttons[code] = color_preview
        
        # 更新选中状态
        self._update_selection()
    
    def _select_color(self, color: str):
        """选择颜色"""
        if self._use_random:
            return  # 随机模式下不能手动选择
        
        self._selected_color = color
        self._update_selection()
        
        if self._on_change:
            self._on_change(color)
    
    def _update_selection(self):
        """更新选中状态的视觉效果"""
        for code, btn in self._color_buttons.items():
            if code == self._selected_color and not self._use_random:
                # 选中状态：加粗边框
                btn.configure(border_color=styles.get_color('accent'), border_width=3)
            else:
                # 未选中状态
                btn.configure(border_color=styles.get_color('border'), border_width=2)
    
    def _on_random_toggle(self):
        """随机颜色开关切换"""
        self._use_random = self.random_var.get()
        
        # 更新按钮状态
        state = 'disabled' if self._use_random else 'normal'
        for btn in self._color_buttons.values():
            btn.configure(state=state)
        
        self._update_selection()
        
        if self._on_change and self._use_random:
            self._on_change('random')
    
    def get_color(self) -> str:
        """获取当前选中的颜色"""
        return self._selected_color
    
    def set_color(self, color: str):
        """设置选中的颜色"""
        if color in self._color_buttons:
            self._selected_color = color
            self._update_selection()
    
    def is_random_enabled(self) -> bool:
        """是否启用了随机颜色"""
        return self._use_random
    
    def set_random_enabled(self, enabled: bool):
        """设置随机颜色开关"""
        if self._enable_random:
            self.random_var.set(enabled)
            self._on_random_toggle()

