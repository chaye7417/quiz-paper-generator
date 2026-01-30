"""
批量生成选项卡

支持从题库目录批量生成试卷，包括随机选题、多份试卷等高级功能。
"""

import customtkinter as ctk
from typing import Optional, Callable
from pathlib import Path

from ..styles import styles
from ..components.labeled_entry import LabeledEntry
from ...logic.settings import AppSettings


class AdvancedTab(ctk.CTkFrame):
    """
    批量生成选项卡
    
    功能：
    - 题库目录扫描
    - 随机选题配置
    - 多份试卷生成
    - 分类选题设置
    """
    
    def __init__(
        self,
        master,
        settings: AppSettings,
        on_scan: Optional[Callable] = None,
        on_generate: Optional[Callable] = None,
        **kwargs
    ):
        """
        初始化批量生成选项卡
        
        Args:
            master: 父容器
            settings: 应用设置对象
            on_scan: 扫描回调
            on_generate: 生成回调
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.settings = settings
        self._on_scan = on_scan
        self._on_generate = on_generate
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 标题
        self._create_header()
        
        # 题库目录
        self._create_directory_section()
        
        # 选题设置
        self._create_selection_section()
        
        # 多份试卷
        self._create_multi_paper_section()
        
        # 分类选题
        self._create_category_section()
        
        # 输出设置
        self._create_output_section()
    
    def _create_header(self):
        """创建标题"""
        header_frame = ctk.CTkFrame(self, fg_color='transparent')
        header_frame.pack(fill=ctk.X, pady=(0, styles.SPACING['lg']))
        
        title = ctk.CTkLabel(
            header_frame,
            text="批量生成试卷",
            font=styles.get_font('heading', 'bold'),
            text_color=styles.get_color('text_primary')
        )
        title.pack(anchor='w')
        
        desc = ctk.CTkLabel(
            header_frame,
            text="从题库目录中随机选题，支持生成多份不重复的试卷",
            font=styles.get_font('body'),
            text_color=styles.get_color('text_secondary')
        )
        desc.pack(anchor='w', pady=(styles.SPACING['xs'], 0))
    
    def _create_directory_section(self):
        """创建题库目录选择区域"""
        self.dir_entry = LabeledEntry(
            self,
            label="题库目录:",
            default_value=str(self.settings.question_dir),
            browse_mode='directory',
            browse_title="选择题库目录",
            on_change=self._on_dir_change
        )
        self.dir_entry.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 扫描按钮和状态
        scan_frame = ctk.CTkFrame(self, fg_color='transparent')
        scan_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        scan_btn = ctk.CTkButton(
            scan_frame,
            text="扫描题库",
            width=100,
            height=32,
            **styles.get_button_config('secondary'),
            command=self._on_scan_click
        )
        scan_btn.pack(side=ctk.LEFT)
        
        self.scan_status = ctk.CTkLabel(
            scan_frame,
            text="",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_secondary')
        )
        self.scan_status.pack(side=ctk.LEFT, padx=styles.SPACING['md'])
    
    def _create_selection_section(self):
        """创建选题设置区域"""
        section_frame = ctk.CTkFrame(self, fg_color='transparent')
        section_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            section_frame,
            text="选题设置:",
            width=100,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 题目数量
        num_label = ctk.CTkLabel(
            section_frame,
            text="每份试卷题数:",
            **styles.get_label_config('body')
        )
        num_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['xs']))
        
        self.num_var = ctk.IntVar(value=self.settings.generation.num_questions)
        num_entry = ctk.CTkEntry(
            section_frame,
            width=60,
            textvariable=self.num_var,
            **styles.get_entry_config()
        )
        num_entry.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 文件名过滤
        filter_label = ctk.CTkLabel(
            section_frame,
            text="文件名过滤:",
            **styles.get_label_config('body')
        )
        filter_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['xs']))
        
        self.filter_var = ctk.StringVar()
        filter_entry = ctk.CTkEntry(
            section_frame,
            width=120,
            textvariable=self.filter_var,
            placeholder_text="关键词",
            **styles.get_entry_config()
        )
        filter_entry.pack(side=ctk.LEFT)
    
    def _create_multi_paper_section(self):
        """创建多份试卷设置区域"""
        multi_frame = ctk.CTkFrame(self, fg_color='transparent')
        multi_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            multi_frame,
            text="多份试卷:",
            width=100,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 启用多份试卷
        self.multi_var = ctk.BooleanVar(value=self.settings.generation.multi_paper.enabled)
        multi_cb = ctk.CTkCheckBox(
            multi_frame,
            text="生成多份试卷",
            variable=self.multi_var,
            command=self._on_multi_toggle,
            **styles.get_checkbox_config()
        )
        multi_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 份数
        count_label = ctk.CTkLabel(
            multi_frame,
            text="份数:",
            **styles.get_label_config('body')
        )
        count_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['xs']))
        
        self.count_var = ctk.IntVar(value=self.settings.generation.multi_paper.count)
        self.count_entry = ctk.CTkEntry(
            multi_frame,
            width=50,
            textvariable=self.count_var,
            **styles.get_entry_config()
        )
        self.count_entry.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 不重复
        self.no_dup_var = ctk.BooleanVar(value=self.settings.generation.multi_paper.no_duplicate)
        self.no_dup_cb = ctk.CTkCheckBox(
            multi_frame,
            text="确保题目不重复",
            variable=self.no_dup_var,
            **styles.get_checkbox_config()
        )
        self.no_dup_cb.pack(side=ctk.LEFT)
        
        self._update_multi_state()
    
    def _create_category_section(self):
        """创建分类选题区域"""
        cat_frame = ctk.CTkFrame(self, fg_color='transparent')
        cat_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            cat_frame,
            text="分类选题:",
            width=100,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 启用分类
        self.category_var = ctk.BooleanVar(value=self.settings.generation.category.enabled)
        category_cb = ctk.CTkCheckBox(
            cat_frame,
            text="按分类选题",
            variable=self.category_var,
            command=self._on_category_toggle,
            **styles.get_checkbox_config()
        )
        category_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 第一分类在前
        self.first_first_var = ctk.BooleanVar(value=self.settings.generation.category.first_category_first)
        self.first_first_cb = ctk.CTkCheckBox(
            cat_frame,
            text="第一分类在前",
            variable=self.first_first_var,
            **styles.get_checkbox_config()
        )
        self.first_first_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 比例
        ratio_label = ctk.CTkLabel(
            cat_frame,
            text="比例(%):",
            **styles.get_label_config('body')
        )
        ratio_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['xs']))
        
        self.ratio_var = ctk.IntVar(value=int(self.settings.generation.category.first_category_ratio * 100))
        self.ratio_entry = ctk.CTkEntry(
            cat_frame,
            width=50,
            textvariable=self.ratio_var,
            **styles.get_entry_config()
        )
        self.ratio_entry.pack(side=ctk.LEFT)
        
        self._update_category_state()
    
    def _create_output_section(self):
        """创建输出设置区域"""
        output_frame = ctk.CTkFrame(self, fg_color='transparent')
        output_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 标签
        label = ctk.CTkLabel(
            output_frame,
            text="输出选项:",
            width=100,
            anchor='w',
            **styles.get_label_config('body')
        )
        label.pack(side=ctk.LEFT)
        
        # 显示答案
        self.show_answers_var = ctk.BooleanVar(value=self.settings.generation.display.show_answers)
        answers_cb = ctk.CTkCheckBox(
            output_frame,
            text="显示答案",
            variable=self.show_answers_var,
            **styles.get_checkbox_config()
        )
        answers_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 保留 CSV
        self.keep_csv_var = ctk.BooleanVar(value=self.settings.generation.keep_csv)
        csv_cb = ctk.CTkCheckBox(
            output_frame,
            text="保留 CSV",
            variable=self.keep_csv_var,
            **styles.get_checkbox_config()
        )
        csv_cb.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 为每个 CSV 单独生成
        self.individual_var = ctk.BooleanVar(value=self.settings.generation.individual_csv_pdf)
        individual_cb = ctk.CTkCheckBox(
            output_frame,
            text="每个 CSV 单独生成 PDF",
            variable=self.individual_var,
            **styles.get_checkbox_config()
        )
        individual_cb.pack(side=ctk.LEFT)
        
        # PDF 文件名
        name_frame = ctk.CTkFrame(self, fg_color='transparent')
        name_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        name_label = ctk.CTkLabel(
            name_frame,
            text="PDF 文件名:",
            width=100,
            anchor='w',
            **styles.get_label_config('body')
        )
        name_label.pack(side=ctk.LEFT)
        
        self.filename_var = ctk.StringVar(value=self.settings.generation.pdf_name)
        filename_entry = ctk.CTkEntry(
            name_frame,
            width=200,
            textvariable=self.filename_var,
            placeholder_text="选择题试卷",
            **styles.get_entry_config()
        )
        filename_entry.pack(side=ctk.LEFT)
        
        # 批量生成按钮
        self._create_generate_section()
    
    def _create_generate_section(self):
        """创建生成按钮区域"""
        btn_frame = ctk.CTkFrame(self, fg_color='transparent')
        btn_frame.pack(fill=ctk.X, pady=styles.SPACING['lg'])
        
        self.generate_btn = ctk.CTkButton(
            btn_frame,
            text="批量生成",
            width=160,
            height=44,
            font=styles.get_font('subheading', 'bold'),
            corner_radius=styles.CORNER_RADIUS['md'],
            fg_color=styles.get_color('accent'),
            hover_color=styles.get_color('accent_hover'),
            text_color='#FFFFFF',
            command=self._on_generate_click
        )
        self.generate_btn.pack()
    
    def _on_generate_click(self):
        """生成按钮点击"""
        # 同步设置
        self.sync_to_settings()
        
        # 调用生成回调
        if self._on_generate:
            self._on_generate()
    
    def _on_dir_change(self, value: str):
        """目录改变回调"""
        self.settings.question_dir = Path(value)
    
    def _on_scan_click(self):
        """扫描按钮点击"""
        if self._on_scan:
            self._on_scan()
    
    def _on_multi_toggle(self):
        """多份试卷开关切换"""
        self._update_multi_state()
    
    def _update_multi_state(self):
        """更新多份试卷控件状态"""
        state = 'normal' if self.multi_var.get() else 'disabled'
        self.count_entry.configure(state=state)
        self.no_dup_cb.configure(state=state)
    
    def _on_category_toggle(self):
        """分类选题开关切换"""
        self._update_category_state()
    
    def _update_category_state(self):
        """更新分类选题控件状态"""
        state = 'normal' if self.category_var.get() else 'disabled'
        self.first_first_cb.configure(state=state)
        self.ratio_entry.configure(state=state)
    
    def update_scan_status(self, text: str):
        """更新扫描状态"""
        self.scan_status.configure(text=text)
    
    def get_topic_filter(self) -> str:
        """获取文件名过滤关键词"""
        return self.filter_var.get()
    
    def sync_from_settings(self):
        """从设置同步到界面"""
        gen = self.settings.generation
        
        self.dir_entry.set(str(self.settings.question_dir))
        self.num_var.set(gen.num_questions)
        self.multi_var.set(gen.multi_paper.enabled)
        self.count_var.set(gen.multi_paper.count)
        self.no_dup_var.set(gen.multi_paper.no_duplicate)
        self.category_var.set(gen.category.enabled)
        self.first_first_var.set(gen.category.first_category_first)
        self.ratio_var.set(int(gen.category.first_category_ratio * 100))
        self.show_answers_var.set(gen.display.show_answers)
        self.keep_csv_var.set(gen.keep_csv)
        self.individual_var.set(gen.individual_csv_pdf)
        self.filename_var.set(gen.pdf_name)
        
        self._update_multi_state()
        self._update_category_state()
    
    def sync_to_settings(self):
        """从界面同步到设置"""
        gen = self.settings.generation
        
        self.settings.question_dir = Path(self.dir_entry.get())
        gen.num_questions = self.num_var.get()
        gen.multi_paper.enabled = self.multi_var.get()
        gen.multi_paper.count = self.count_var.get()
        gen.multi_paper.no_duplicate = self.no_dup_var.get()
        gen.category.enabled = self.category_var.get()
        gen.category.first_category_first = self.first_first_var.get()
        gen.category.first_category_ratio = self.ratio_var.get() / 100.0
        gen.display.show_answers = self.show_answers_var.get()
        gen.keep_csv = self.keep_csv_var.get()
        gen.individual_csv_pdf = self.individual_var.get()
        gen.pdf_name = self.filename_var.get() or "选择题试卷"
