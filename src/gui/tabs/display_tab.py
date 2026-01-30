"""
显示设置选项卡

包含显示选项、难度设置、主题颜色等显示相关设置。
"""

import customtkinter as ctk
from typing import Optional

from ..styles import styles
from ..components.color_picker import ColorPicker
from ...logic.settings import AppSettings, ThemeSettings


class DisplayTab(ctk.CTkFrame):
    """
    显示设置选项卡
    
    包含：
    - 显示选项（题源、难度）
    - 难度等级设置
    - 主题颜色选择
    """
    
    def __init__(self, master, settings: AppSettings, **kwargs):
        """
        初始化显示设置选项卡
        
        Args:
            master: 父容器
            settings: 应用设置对象
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.settings = settings
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 显示选项
        self._create_display_options()
        
        # 难度设置
        self._create_difficulty_section()
        
        # 主题颜色
        self._create_color_section()
    
    def _create_display_options(self):
        """创建显示选项区域"""
        display_frame = ctk.CTkFrame(self, fg_color='transparent')
        display_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            display_frame,
            text="显示选项:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 显示题源
        self.show_topic_var = ctk.BooleanVar(value=self.settings.generation.display.show_topic)
        topic_cb = ctk.CTkCheckBox(
            display_frame,
            text="显示题源",
            variable=self.show_topic_var,
            command=self._on_display_change,
            **styles.get_checkbox_config()
        )
        topic_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 显示难度
        self.show_diff_var = ctk.BooleanVar(value=self.settings.generation.display.show_difficulty)
        diff_cb = ctk.CTkCheckBox(
            display_frame,
            text="显示难度",
            variable=self.show_diff_var,
            command=self._on_display_change,
            **styles.get_checkbox_config()
        )
        diff_cb.pack(side=ctk.LEFT)
    
    def _create_difficulty_section(self):
        """创建难度设置区域"""
        diff_frame = ctk.CTkFrame(self, fg_color='transparent')
        diff_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            diff_frame,
            text="难度等级:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 难度滑块
        self.diff_var = ctk.IntVar(value=self.settings.generation.display.difficulty)
        
        # 难度值标签
        self.diff_label = ctk.CTkLabel(
            diff_frame,
            text=f"{self.diff_var.get()}",
            width=30,
            **styles.get_label_config('body')
        )
        self.diff_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        # 滑块
        diff_slider = ctk.CTkSlider(
            diff_frame,
            from_=1,
            to=5,
            number_of_steps=4,
            variable=self.diff_var,
            command=self._on_difficulty_change,
            width=200,
            **styles.get_slider_config()
        )
        diff_slider.pack(side=ctk.LEFT)
        
        # 难度说明
        desc_label = ctk.CTkLabel(
            diff_frame,
            text="(1=简单, 5=困难)",
            text_color=styles.get_color('text_secondary'),
            font=styles.get_font('caption')
        )
        desc_label.pack(side=ctk.LEFT, padx=styles.SPACING['md'])
    
    def _create_color_section(self):
        """创建主题颜色选择区域"""
        color_frame = ctk.CTkFrame(self, fg_color='transparent')
        color_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            color_frame,
            text="主题颜色:",
            width=120,
            anchor='nw',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT, anchor='n')
        
        # 颜色选择器容器
        picker_container = ctk.CTkFrame(color_frame, fg_color='transparent')
        picker_container.pack(side=ctk.LEFT, fill=ctk.X, expand=True)
        
        # 颜色选择器
        theme_settings = self.settings.generation.theme
        self.color_picker = ColorPicker(
            picker_container,
            colors=theme_settings.THEME_COLORS,
            default_color=theme_settings.theme_color,
            on_change=self._on_color_change,
            enable_random=True,
            columns=5
        )
        self.color_picker.pack(fill=ctk.X)
        
        # 同步随机颜色状态
        self.color_picker.set_random_enabled(theme_settings.use_random_color)
    
    def _on_display_change(self):
        """显示选项改变回调"""
        self.settings.generation.display.show_topic = self.show_topic_var.get()
        self.settings.generation.display.show_difficulty = self.show_diff_var.get()
    
    def _on_difficulty_change(self, value):
        """难度改变回调"""
        int_value = int(value)
        self.settings.generation.display.difficulty = int_value
        self.diff_label.configure(text=f"{int_value}")
    
    def _on_color_change(self, color: str):
        """颜色改变回调"""
        if color == 'random':
            self.settings.generation.theme.use_random_color = True
        else:
            self.settings.generation.theme.use_random_color = False
            self.settings.generation.theme.theme_color = color
    
    def sync_from_settings(self):
        """从设置同步到界面"""
        display = self.settings.generation.display
        theme = self.settings.generation.theme
        
        self.show_topic_var.set(display.show_topic)
        self.show_diff_var.set(display.show_difficulty)
        self.diff_var.set(display.difficulty)
        self.diff_label.configure(text=f"{display.difficulty}")
        
        self.color_picker.set_color(theme.theme_color)
        self.color_picker.set_random_enabled(theme.use_random_color)
    
    def sync_to_settings(self):
        """从界面同步到设置"""
        display = self.settings.generation.display
        theme = self.settings.generation.theme
        
        display.show_topic = self.show_topic_var.get()
        display.show_difficulty = self.show_diff_var.get()
        display.difficulty = self.diff_var.get()
        
        theme.use_random_color = self.color_picker.is_random_enabled()
        if not theme.use_random_color:
            theme.theme_color = self.color_picker.get_color()
