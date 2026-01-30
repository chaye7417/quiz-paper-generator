"""
水印设置选项卡

包含水印启用、文本、颜色、透明度等设置。
"""

import customtkinter as ctk
from typing import Dict

from ..styles import styles
from ...logic.settings import AppSettings, ThemeSettings


class WatermarkTab(ctk.CTkFrame):
    """
    水印设置选项卡
    
    包含：
    - 水印启用开关
    - 水印文本设置
    - 水印颜色选择
    - 水印透明度调节
    """
    
    def __init__(self, master, settings: AppSettings, **kwargs):
        """
        初始化水印设置选项卡
        
        Args:
            master: 父容器
            settings: 应用设置对象
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.settings = settings
        self._watermark_colors = ThemeSettings().WATERMARK_COLORS
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 标题
        title_label = ctk.CTkLabel(
            self,
            text="水印设置",
            **styles.get_label_config('heading')
        )
        title_label.pack(anchor='w', pady=(0, styles.SPACING['lg']))
        
        # 启用水印
        self._create_enable_section()
        
        # 水印内容
        self._create_content_section()
        
        # 水印颜色
        self._create_color_section()
        
        # 水印透明度
        self._create_opacity_section()
        
        # 说明信息
        self._create_info_section()
    
    def _create_enable_section(self):
        """创建水印启用区域"""
        enable_frame = ctk.CTkFrame(self, fg_color='transparent')
        enable_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            enable_frame,
            text="水印功能:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 启用开关
        self.enable_var = ctk.BooleanVar(value=self.settings.generation.watermark.enabled)
        enable_switch = ctk.CTkSwitch(
            enable_frame,
            text="启用水印",
            variable=self.enable_var,
            command=self._on_enable_change,
            **styles.get_switch_config()
        )
        enable_switch.pack(side=ctk.LEFT)
    
    def _create_content_section(self):
        """创建水印内容设置区域"""
        content_frame = ctk.CTkFrame(self, fg_color='transparent')
        content_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            content_frame,
            text="水印内容:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 输入框
        self.text_entry = ctk.CTkEntry(
            content_frame,
            width=250,
            **styles.get_entry_config()
        )
        self.text_entry.pack(side=ctk.LEFT)
        self.text_entry.insert(0, self.settings.generation.watermark.text)
        self.text_entry.bind('<FocusOut>', self._on_text_change)
    
    def _create_color_section(self):
        """创建水印颜色选择区域"""
        color_frame = ctk.CTkFrame(self, fg_color='transparent')
        color_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            color_frame,
            text="水印颜色:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 颜色单选按钮
        self.color_var = ctk.StringVar(value=self.settings.generation.watermark.color)
        
        for name, code in self._watermark_colors.items():
            radio = ctk.CTkRadioButton(
                color_frame,
                text=name,
                variable=self.color_var,
                value=code,
                command=self._on_color_change,
                font=styles.get_font('body'),
                text_color=styles.get_color('text_primary'),
                fg_color=styles.get_color('accent'),
                hover_color=styles.get_color('accent_hover')
            )
            radio.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
    
    def _create_opacity_section(self):
        """创建水印透明度调节区域"""
        opacity_frame = ctk.CTkFrame(self, fg_color='transparent')
        opacity_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            opacity_frame,
            text="透明度:",
            width=120,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 当前值标签
        self.opacity_label = ctk.CTkLabel(
            opacity_frame,
            text=f"{self.settings.generation.watermark.opacity:.2f}",
            width=50,
            **styles.get_label_config('body')
        )
        self.opacity_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        # 滑块
        self.opacity_var = ctk.DoubleVar(value=self.settings.generation.watermark.opacity)
        opacity_slider = ctk.CTkSlider(
            opacity_frame,
            from_=0.05,
            to=0.5,
            variable=self.opacity_var,
            command=self._on_opacity_change,
            width=200,
            **styles.get_slider_config()
        )
        opacity_slider.pack(side=ctk.LEFT)
        
        # 说明
        desc_label = ctk.CTkLabel(
            opacity_frame,
            text="(0.05=很淡, 0.5=较深)",
            text_color=styles.get_color('text_secondary'),
            font=styles.get_font('caption')
        )
        desc_label.pack(side=ctk.LEFT, padx=styles.SPACING['md'])
    
    def _create_info_section(self):
        """创建说明信息区域"""
        # 分隔线
        separator = ctk.CTkFrame(self, height=1, fg_color=styles.get_color('border'))
        separator.pack(fill=ctk.X, pady=styles.SPACING['xl'])
        
        # 说明卡片
        info_frame = ctk.CTkFrame(self, **styles.get_frame_config('card'))
        info_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        info_content = ctk.CTkFrame(info_frame, fg_color='transparent')
        info_content.pack(fill=ctk.X, padx=styles.SPACING['lg'], pady=styles.SPACING['lg'])
        
        # 标题
        info_title = ctk.CTkLabel(
            info_content,
            text="水印说明",
            **styles.get_label_config('subheading')
        )
        info_title.pack(anchor='w', pady=(0, styles.SPACING['sm']))
        
        # 说明文字
        info_text = """• 水印将以密集的斜向排列方式显示在每一页上
• 水印文本可以自定义，如"内部资料"、"机密"等
• 透明度较低时水印几乎不可见，较高时会影响阅读
• 水印效果将在生成的 PDF 文件中显示
• 建议使用灰色或淡色水印，以免干扰正文阅读"""
        
        info_label = ctk.CTkLabel(
            info_content,
            text=info_text,
            text_color=styles.get_color('text_secondary'),
            font=styles.get_font('body'),
            anchor='w',
            justify='left'
        )
        info_label.pack(anchor='w')
    
    def _on_enable_change(self):
        """启用状态改变回调"""
        self.settings.generation.watermark.enabled = self.enable_var.get()
        self._update_controls_state()
    
    def _update_controls_state(self):
        """更新控件状态"""
        state = 'normal' if self.enable_var.get() else 'disabled'
        self.text_entry.configure(state=state)
    
    def _on_text_change(self, event=None):
        """水印文本改变回调"""
        self.settings.generation.watermark.text = self.text_entry.get()
    
    def _on_color_change(self):
        """水印颜色改变回调"""
        self.settings.generation.watermark.color = self.color_var.get()
    
    def _on_opacity_change(self, value):
        """透明度改变回调"""
        self.settings.generation.watermark.opacity = value
        self.opacity_label.configure(text=f"{value:.2f}")
    
    def sync_from_settings(self):
        """从设置同步到界面"""
        watermark = self.settings.generation.watermark
        
        self.enable_var.set(watermark.enabled)
        
        self.text_entry.delete(0, ctk.END)
        self.text_entry.insert(0, watermark.text)
        
        self.color_var.set(watermark.color)
        self.opacity_var.set(watermark.opacity)
        self.opacity_label.configure(text=f"{watermark.opacity:.2f}")
        
        self._update_controls_state()
    
    def sync_to_settings(self):
        """从界面同步到设置"""
        watermark = self.settings.generation.watermark
        
        watermark.enabled = self.enable_var.get()
        watermark.text = self.text_entry.get()
        watermark.color = self.color_var.get()
        watermark.opacity = self.opacity_var.get()

