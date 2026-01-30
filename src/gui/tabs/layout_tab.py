"""
页面设置选项卡

包含 LaTeX 模板、显示选项、水印设置、页面布局等所有输出相关设置。
"""

import customtkinter as ctk
from typing import Optional
from pathlib import Path

from ..styles import styles
from ..components.labeled_entry import LabeledEntry
from ..components.color_picker import ColorPicker
from ...logic.settings import AppSettings


class LayoutTab(ctk.CTkFrame):
    """
    页面设置选项卡
    
    包含：
    - LaTeX 模板选择
    - 显示选项（题源、难度、答案）
    - 主题颜色
    - 水印设置
    - 页面布局（日期）
    """
    
    def __init__(self, master, settings: AppSettings, **kwargs):
        """
        初始化页面设置选项卡
        
        Args:
            master: 父容器
            settings: 应用设置对象
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.settings = settings
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 使用滚动框架以容纳更多内容
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color='transparent'
        )
        self.scroll_frame.pack(fill=ctk.BOTH, expand=True)
        
        # 主题模式（深色/浅色）
        self._create_appearance_section()
        
        # LaTeX 模板（内置模板，不允许用户修改）
        # self._create_template_section()
        
        # 主题颜色
        self._create_color_section()
        
        # 水印设置
        self._create_watermark_section()
        
        # 页面布局
        self._create_layout_section()
    
    def _create_section_title(self, parent, title: str):
        """创建分区标题"""
        frame = ctk.CTkFrame(parent, fg_color='transparent')
        frame.pack(fill=ctk.X, pady=(styles.SPACING['lg'], styles.SPACING['sm']))
        
        label = ctk.CTkLabel(
            frame,
            text=title,
            font=styles.get_font('subheading', 'bold'),
            text_color=styles.get_color('text_primary')
        )
        label.pack(anchor='w')
        
        # 分隔线
        line = ctk.CTkFrame(
            frame,
            fg_color=styles.get_color('border'),
            height=1
        )
        line.pack(fill=ctk.X, pady=(styles.SPACING['xs'], 0))
        
        return frame
    
    def _create_appearance_section(self):
        """创建外观设置区域（深色/浅色模式）"""
        self._create_section_title(self.scroll_frame, "外观")
        
        appearance_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        appearance_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        ctk.CTkLabel(
            appearance_frame,
            text="主题模式:",
            **styles.get_label_config('body')
        ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 获取当前模式
        current_mode = ctk.get_appearance_mode()
        self.appearance_var = ctk.StringVar(value=current_mode)
        
        # 浅色模式按钮
        self.light_btn = ctk.CTkButton(
            appearance_frame,
            text="浅色",
            width=70,
            height=30,
            font=styles.get_font('body'),
            corner_radius=styles.CORNER_RADIUS['sm'],
            fg_color=styles.get_color('accent') if current_mode == "Light" else 'transparent',
            hover_color=styles.get_color('surface'),
            text_color='#FFFFFF' if current_mode == "Light" else styles.get_color('text_secondary'),
            border_width=1,
            border_color=styles.get_color('border'),
            command=lambda: self._set_appearance_mode("Light")
        )
        self.light_btn.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        # 深色模式按钮
        self.dark_btn = ctk.CTkButton(
            appearance_frame,
            text="深色",
            width=70,
            height=30,
            font=styles.get_font('body'),
            corner_radius=styles.CORNER_RADIUS['sm'],
            fg_color=styles.get_color('accent') if current_mode == "Dark" else 'transparent',
            hover_color=styles.get_color('surface'),
            text_color='#FFFFFF' if current_mode == "Dark" else styles.get_color('text_secondary'),
            border_width=1,
            border_color=styles.get_color('border'),
            command=lambda: self._set_appearance_mode("Dark")
        )
        self.dark_btn.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        # 自动模式按钮
        self.system_btn = ctk.CTkButton(
            appearance_frame,
            text="跟随系统",
            width=80,
            height=30,
            font=styles.get_font('body'),
            corner_radius=styles.CORNER_RADIUS['sm'],
            fg_color=styles.get_color('accent') if current_mode == "System" else 'transparent',
            hover_color=styles.get_color('surface'),
            text_color='#FFFFFF' if current_mode == "System" else styles.get_color('text_secondary'),
            border_width=1,
            border_color=styles.get_color('border'),
            command=lambda: self._set_appearance_mode("System")
        )
        self.system_btn.pack(side=ctk.LEFT)
    
    def _set_appearance_mode(self, mode: str):
        """设置外观模式"""
        ctk.set_appearance_mode(mode)
        self.appearance_var.set(mode)
        
        # 更新按钮状态
        for btn, btn_mode in [(self.light_btn, "Light"), (self.dark_btn, "Dark"), (self.system_btn, "System")]:
            if mode == btn_mode:
                btn.configure(
                    fg_color=styles.get_color('accent'),
                    text_color='#FFFFFF',
                    border_color=styles.get_color('accent')
                )
            else:
                btn.configure(
                    fg_color='transparent',
                    text_color=styles.get_color('text_secondary'),
                    border_color=styles.get_color('border')
                )
    
    def _create_template_section(self):
        """创建 LaTeX 模板选择区域"""
        self._create_section_title(self.scroll_frame, "LaTeX 模板")
        
        # 主模板
        self.template_entry = LabeledEntry(
            self.scroll_frame,
            label="排版模板:",
            default_value=str(self.settings.template_file),
            browse_mode='file',
            browse_title="选择 LaTeX 模板文件",
            browse_filetypes=[("LaTeX 文件", "*.tex"), ("所有文件", "*.*")],
            on_change=self._on_template_change
        )
        self.template_entry.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 答案模板
        self.answer_template_entry = LabeledEntry(
            self.scroll_frame,
            label="答案模板:",
            default_value=str(self.settings.answer_template),
            browse_mode='file',
            browse_title="选择答案 LaTeX 模板文件",
            browse_filetypes=[("LaTeX 文件", "*.tex"), ("所有文件", "*.*")],
            on_change=self._on_answer_template_change
        )
        self.answer_template_entry.pack(fill=ctk.X, pady=styles.SPACING['sm'])
    
    def _create_color_section(self):
        """创建主题颜色选择区域"""
        self._create_section_title(self.scroll_frame, "主题颜色")
        
        color_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        color_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        theme_settings = self.settings.generation.theme
        self.color_picker = ColorPicker(
            color_frame,
            colors=theme_settings.THEME_COLORS,
            default_color=theme_settings.theme_color,
            on_change=self._on_color_change,
            enable_random=True,
            columns=5
        )
        self.color_picker.pack(fill=ctk.X)
        
        self.color_picker.set_random_enabled(theme_settings.use_random_color)
    
    def _create_watermark_section(self):
        """创建水印设置区域"""
        self._create_section_title(self.scroll_frame, "水印设置")
        
        # 启用水印
        enable_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        enable_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        self.watermark_var = ctk.BooleanVar(value=self.settings.generation.watermark.enabled)
        watermark_cb = ctk.CTkCheckBox(
            enable_frame,
            text="启用水印",
            variable=self.watermark_var,
            command=self._on_watermark_toggle,
            **styles.get_checkbox_config()
        )
        watermark_cb.pack(side=ctk.LEFT)
        
        # 水印文字
        text_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        text_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        text_label = ctk.CTkLabel(
            text_frame,
            text="水印文字:",
            width=80,
            anchor='w',
            **styles.get_label_config('body')
        )
        text_label.pack(side=ctk.LEFT)
        
        self.watermark_text_var = ctk.StringVar(value=self.settings.generation.watermark.text)
        self.watermark_text_entry = ctk.CTkEntry(
            text_frame,
            width=200,
            textvariable=self.watermark_text_var,
            placeholder_text="内部资料",
            **styles.get_entry_config()
        )
        self.watermark_text_entry.pack(side=ctk.LEFT)
        
        # 水印颜色和透明度
        style_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        style_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        color_label = ctk.CTkLabel(
            style_frame,
            text="水印颜色:",
            width=80,
            anchor='w',
            **styles.get_label_config('body')
        )
        color_label.pack(side=ctk.LEFT)
        
        watermark_colors = self.settings.generation.theme.WATERMARK_COLORS
        self.watermark_color_var = ctk.StringVar(value=self.settings.generation.watermark.color)
        self.watermark_color_menu = ctk.CTkOptionMenu(
            style_frame,
            values=list(watermark_colors.keys()),
            variable=self.watermark_color_var,
            command=self._on_watermark_color_change,
            width=100,
            **styles.get_optionmenu_config()
        )
        # 设置初始值
        for name, value in watermark_colors.items():
            if value == self.settings.generation.watermark.color:
                self.watermark_color_var.set(name)
                break
        self.watermark_color_menu.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        opacity_label = ctk.CTkLabel(
            style_frame,
            text="透明度:",
            **styles.get_label_config('body')
        )
        opacity_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        self.opacity_var = ctk.DoubleVar(value=self.settings.generation.watermark.opacity)
        self.opacity_slider = ctk.CTkSlider(
            style_frame,
            from_=0.05,
            to=0.5,
            variable=self.opacity_var,
            command=self._on_opacity_change,
            width=120,
            **styles.get_slider_config()
        )
        self.opacity_slider.pack(side=ctk.LEFT)
        
        self.opacity_label = ctk.CTkLabel(
            style_frame,
            text=f"{self.opacity_var.get():.2f}",
            width=40,
            **styles.get_label_config('caption')
        )
        self.opacity_label.pack(side=ctk.LEFT)
        
        self._update_watermark_state()
    
    def _create_layout_section(self):
        """创建页面布局区域"""
        self._create_section_title(self.scroll_frame, "页面布局")
        
        layout_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        layout_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 使用当前日期
        self.use_date_var = ctk.BooleanVar(value=self.settings.generation.layout.use_current_date)
        date_cb = ctk.CTkCheckBox(
            layout_frame,
            text="使用当前日期",
            variable=self.use_date_var,
            command=self._on_date_toggle,
            **styles.get_checkbox_config()
        )
        date_cb.pack(side=ctk.LEFT)
        
        # 自定义日期
        date_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
        date_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        date_label = ctk.CTkLabel(
            date_frame,
            text="自定义日期:",
            width=80,
            anchor='w',
            **styles.get_label_config('body')
        )
        date_label.pack(side=ctk.LEFT)
        
        self.custom_date_var = ctk.StringVar(value=self.settings.generation.layout.custom_date or "")
        self.custom_date_entry = ctk.CTkEntry(
            date_frame,
            width=150,
            textvariable=self.custom_date_var,
            placeholder_text="2024.01.01",
            **styles.get_entry_config()
        )
        self.custom_date_entry.pack(side=ctk.LEFT)
        
        self._update_date_state()
    
    # ==================== 回调函数 ====================
    
    def _on_template_change(self, value: str):
        """模板改变回调"""
        self.settings.template_file = Path(value)
    
    def _on_answer_template_change(self, value: str):
        """答案模板改变回调"""
        self.settings.answer_template = Path(value)
    
    def _on_color_change(self, color: str):
        """颜色改变回调"""
        if color == 'random':
            self.settings.generation.theme.use_random_color = True
        else:
            self.settings.generation.theme.use_random_color = False
            self.settings.generation.theme.theme_color = color
    
    def _on_watermark_toggle(self):
        """水印开关切换"""
        self.settings.generation.watermark.enabled = self.watermark_var.get()
        self._update_watermark_state()
    
    def _update_watermark_state(self):
        """更新水印相关控件状态"""
        state = 'normal' if self.watermark_var.get() else 'disabled'
        self.watermark_text_entry.configure(state=state)
        self.watermark_color_menu.configure(state=state)
        self.opacity_slider.configure(state=state)
    
    def _on_watermark_color_change(self, value: str):
        """水印颜色改变回调"""
        watermark_colors = self.settings.generation.theme.WATERMARK_COLORS
        if value in watermark_colors:
            self.settings.generation.watermark.color = watermark_colors[value]
    
    def _on_opacity_change(self, value):
        """透明度改变回调"""
        self.settings.generation.watermark.opacity = value
        self.opacity_label.configure(text=f"{value:.2f}")
    
    def _on_date_toggle(self):
        """日期开关切换"""
        self.settings.generation.layout.use_current_date = self.use_date_var.get()
        self._update_date_state()
    
    def _update_date_state(self):
        """更新日期相关控件状态"""
        state = 'disabled' if self.use_date_var.get() else 'normal'
        self.custom_date_entry.configure(state=state)
    
    # ==================== 同步方法 ====================
    
    def sync_from_settings(self):
        """从设置同步到界面"""
        gen = self.settings.generation
        
        # 模板（内置，不可修改）
        # self.template_entry.set(str(self.settings.template_file))
        # self.answer_template_entry.set(str(self.settings.answer_template))
        
        # 颜色
        self.color_picker.set_color(gen.theme.theme_color)
        self.color_picker.set_random_enabled(gen.theme.use_random_color)
        
        # 水印
        self.watermark_var.set(gen.watermark.enabled)
        self.watermark_text_var.set(gen.watermark.text)
        self.opacity_var.set(gen.watermark.opacity)
        self.opacity_label.configure(text=f"{gen.watermark.opacity:.2f}")
        self._update_watermark_state()
        
        # 布局
        self.use_date_var.set(gen.layout.use_current_date)
        self.custom_date_var.set(gen.layout.custom_date or "")
        self._update_date_state()
    
    def sync_to_settings(self):
        """从界面同步到设置"""
        gen = self.settings.generation
        
        # 模板（内置，不可修改）
        # self.settings.template_file = Path(self.template_entry.get())
        # self.settings.answer_template = Path(self.answer_template_entry.get())
        
        # 颜色
        gen.theme.use_random_color = self.color_picker.is_random_enabled()
        if not gen.theme.use_random_color:
            gen.theme.theme_color = self.color_picker.get_color()
        
        # 水印
        gen.watermark.enabled = self.watermark_var.get()
        gen.watermark.text = self.watermark_text_var.get() or "内部资料"
        gen.watermark.opacity = self.opacity_var.get()
        
        watermark_colors = gen.theme.WATERMARK_COLORS
        color_name = self.watermark_color_var.get()
        if color_name in watermark_colors:
            gen.watermark.color = watermark_colors[color_name]
        
        # 布局
        gen.layout.use_current_date = self.use_date_var.get()
        gen.layout.custom_date = self.custom_date_var.get() if not self.use_date_var.get() else None
