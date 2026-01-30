"""
主窗口模块

简化的应用程序主窗口：
- 选择 CSV 文件或文件夹
- CSV 文件 → 快速转换
- 文件夹 → 批量生成（含 CSV 选择、题目数量设置）
- 底部设置按钮切换页面设置
"""

import customtkinter as ctk
from pathlib import Path
from typing import Optional, List, Dict
import threading
import subprocess
import platform
from tkinter import filedialog

from .styles import styles, AppStyles
from .tabs.layout_tab import LayoutTab
from .components.progress_panel import ProgressPanel

from ..logic.settings import AppSettings
from ..logic.question_manager import QuestionManager
from ..logic.pdf_generator import PDFGenerator


class MainWindow(ctk.CTk):
    """
    主窗口类
    
    简化设计：
    - 主界面：文件/文件夹选择 + 快速设置
    - 选择文件夹后：显示批量生成配置（CSV选择、数量设置）
    - 底部设置按钮：切换到页面设置
    """
    
    def __init__(self):
        """初始化主窗口"""
        super().__init__()
        
        # 配置 CustomTkinter
        AppStyles.configure_ctk()
        
        # 初始化业务逻辑
        self.settings = AppSettings()
        self.question_manager = QuestionManager(self.settings)
        self.pdf_generator = PDFGenerator(self.settings, self.question_manager)
        
        # 设置回调
        self.pdf_generator.set_callbacks(
            progress_callback=self._on_progress,
            log_callback=lambda msg: print(msg)  # 简化：只打印到控制台
        )
        
        # 状态
        self._is_generating = False
        self._worker_thread: Optional[threading.Thread] = None
        self._selected_path: Optional[Path] = None
        self._is_folder_mode = False
        self._csv_checkboxes: Dict[str, ctk.BooleanVar] = {}  # CSV 文件选择状态
        self._is_settings_view = False  # 是否在设置界面
        
        # 设置窗口
        self._setup_window()
        
        # 创建界面
        self._create_layout()
    
    def _setup_window(self):
        """设置窗口属性"""
        self.title("选择题生成器")
        
        # 窗口尺寸
        self.default_width = 580
        self.expanded_width = 920  # 展开后的宽度
        self.window_height = 750
        
        self.geometry(f"{self.default_width}x{self.window_height}")
        self.resizable(False, False)
        
        self.configure(fg_color=styles.get_color('background'))
        
        # 居中显示
        self.update_idletasks()
        self._center_x = (self.winfo_screenwidth() - self.default_width) // 2
        self._center_y = (self.winfo_screenheight() - self.window_height) // 2
        self.geometry(f"{self.default_width}x{self.window_height}+{self._center_x}+{self._center_y}")
    
    def _create_layout(self):
        """创建主布局"""
        # 主容器（水平布局：左侧主内容 + 右侧批量配置）
        self.main_container = ctk.CTkFrame(self, fg_color='transparent')
        self.main_container.pack(fill=ctk.BOTH, expand=True)
        
        # 左侧主内容区
        self.left_panel = ctk.CTkFrame(self.main_container, fg_color='transparent')
        self.left_panel.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True)
        
        # 右侧批量配置区（初始隐藏）
        self.right_panel = ctk.CTkFrame(
            self.main_container,
            fg_color=styles.get_color('surface'),
            corner_radius=0,
            width=320
        )
        # 初始不显示
        
        # 初始化选项卡
        self.tabs = {}
        self._current_tab = None
        
        # 内容区域（在左侧面板中）
        self._create_content_area()
        
        # 批量配置区域（在右侧面板中）
        self._create_batch_panel()
        
        # 底部区域（进度条 + 设置按钮）
        self._create_bottom_area()
    
    def _create_content_area(self):
        """创建内容区域"""
        # 内容容器（在左侧面板中）
        self.content_frame = ctk.CTkFrame(
            self.left_panel,
            fg_color='transparent'
        )
        self.content_frame.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['xl'], pady=styles.SPACING['lg'])
        
        # 创建选项卡
        self._create_tabs()
    
    def _create_tabs(self):
        """创建选项卡"""
        # 主界面（生成试卷）
        self.tabs['main'] = self._create_main_tab()
        
        # 页面设置
        self.tabs['layout'] = LayoutTab(
            self.content_frame,
            self.settings
        )
        
        # 使用 place 布局所有选项卡（堆叠在同一位置）
        for tab in self.tabs.values():
            tab.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        # 默认显示主界面
        self._current_tab = 'main'
        self.tabs['main'].lift()
    
    def _create_main_tab(self) -> ctk.CTkFrame:
        """创建主界面"""
        tab = ctk.CTkFrame(self.content_frame, fg_color='transparent')
        
        # 标题
        header = ctk.CTkFrame(tab, fg_color='transparent')
        header.pack(fill=ctk.X, pady=(0, styles.SPACING['md']))
        
        title = ctk.CTkLabel(
            header,
            text="CSV 转 PDF 试卷",
            font=styles.get_font('heading', 'bold'),
            text_color=styles.get_color('text_primary')
        )
        title.pack(anchor='w')
        
        desc = ctk.CTkLabel(
            header,
            text="选择 CSV 文件进行快速转换，或选择文件夹进行批量生成",
            font=styles.get_font('body'),
            text_color=styles.get_color('text_secondary')
        )
        desc.pack(anchor='w', pady=(styles.SPACING['xs'], 0))
        
        # 文件选择区域
        self._create_file_zone(tab)
        
        # 快速设置
        self._create_settings_section(tab)
        
        return tab
    
    def _create_file_zone(self, parent):
        """创建文件选择区域"""
        zone = ctk.CTkFrame(
            parent,
            fg_color=styles.get_color('surface'),
            corner_radius=styles.CORNER_RADIUS['lg'],
            border_width=2,
            border_color=styles.get_color('border')
        )
        zone.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        inner = ctk.CTkFrame(zone, fg_color='transparent')
        inner.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['xl'], pady=styles.SPACING['xl'])
        
        # 提示
        self.file_hint = ctk.CTkLabel(
            inner,
            text="点击下方按钮选择文件或文件夹",
            font=styles.get_font('subheading'),
            text_color=styles.get_color('text_secondary')
        )
        self.file_hint.pack(pady=(styles.SPACING['md'], styles.SPACING['sm']))
        
        # 已选择的路径显示
        self.path_label = ctk.CTkLabel(
            inner,
            text="",
            font=styles.get_font('body', 'bold'),
            text_color=styles.get_color('accent')
        )
        self.path_label.pack(pady=styles.SPACING['sm'])
        
        # 模式提示
        self.mode_label = ctk.CTkLabel(
            inner,
            text="",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_tertiary')
        )
        self.mode_label.pack(pady=(0, styles.SPACING['md']))
        
        # 按钮区域
        btn_frame = ctk.CTkFrame(inner, fg_color='transparent')
        btn_frame.pack(pady=styles.SPACING['md'])
        
        # 选择文件按钮
        file_btn = ctk.CTkButton(
            btn_frame,
            text="选择 CSV 文件",
            width=140,
            height=38,
            **styles.get_button_config('primary'),
            command=self._on_select_file
        )
        file_btn.pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 选择文件夹按钮
        folder_btn = ctk.CTkButton(
            btn_frame,
            text="选择文件夹",
            width=140,
            height=38,
            **styles.get_button_config('primary'),
            command=self._on_select_folder
        )
        folder_btn.pack(side=ctk.LEFT)
        
        self.file_zone = zone
    
    def _create_batch_panel(self):
        """创建右侧批量配置面板"""
        # 分隔线
        separator = ctk.CTkFrame(
            self.right_panel,
            fg_color=styles.get_color('border'),
            width=1
        )
        separator.pack(side=ctk.LEFT, fill=ctk.Y)
        
        # 内容区
        inner = ctk.CTkFrame(self.right_panel, fg_color='transparent')
        inner.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['lg'], pady=styles.SPACING['lg'])
        
        # 标题行
        title_row = ctk.CTkFrame(inner, fg_color='transparent')
        title_row.pack(fill=ctk.X, pady=(0, styles.SPACING['md']))
        
        ctk.CTkLabel(
            title_row,
            text="批量生成配置",
            font=styles.get_font('subheading', 'bold'),
            text_color=styles.get_color('text_primary')
        ).pack(side=ctk.LEFT)
        
        # 扫描/刷新按钮
        ctk.CTkButton(
            title_row,
            text="扫描题库",
            width=80,
            height=28,
            **styles.get_button_config('secondary'),
            command=self._on_scan_questions
        ).pack(side=ctk.RIGHT)
        
        # CSV 文件列表区域
        csv_label_row = ctk.CTkFrame(inner, fg_color='transparent')
        csv_label_row.pack(fill=ctk.X, pady=(0, styles.SPACING['sm']))
        
        ctk.CTkLabel(
            csv_label_row,
            text="选择要使用的 CSV 文件:",
            **styles.get_label_config('body')
        ).pack(side=ctk.LEFT)
        
        # 全选/取消全选按钮
        ctk.CTkButton(
            csv_label_row,
            text="全选",
            width=50,
            height=24,
            **styles.get_button_config('secondary'),
            command=lambda: self._toggle_all_csv(True)
        ).pack(side=ctk.RIGHT, padx=(styles.SPACING['xs'], 0))
        
        ctk.CTkButton(
            csv_label_row,
            text="取消全选",
            width=60,
            height=24,
            **styles.get_button_config('secondary'),
            command=lambda: self._toggle_all_csv(False)
        ).pack(side=ctk.RIGHT)
        
        # CSV 文件滚动列表
        self.csv_list_frame = ctk.CTkScrollableFrame(
            inner,
            height=120,
            fg_color=styles.get_color('background'),
            corner_radius=styles.CORNER_RADIUS['sm'],
            scrollbar_button_color=styles.get_color('border'),
            scrollbar_button_hover_color=styles.get_color('text_tertiary')
        )
        self.csv_list_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 占位提示
        self.csv_placeholder = ctk.CTkLabel(
            self.csv_list_frame,
            text="点击「扫描题库」按钮加载 CSV 文件列表",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_tertiary')
        )
        self.csv_placeholder.pack(pady=styles.SPACING['md'])
        
        # 题目数量设置
        count_row = ctk.CTkFrame(inner, fg_color='transparent')
        count_row.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        ctk.CTkLabel(
            count_row,
            text="每份试卷题目数:",
            **styles.get_label_config('body')
        ).pack(side=ctk.LEFT)
        
        self.question_count_var = ctk.IntVar(value=self.settings.generation.num_questions)
        ctk.CTkEntry(
            count_row,
            width=60,
            textvariable=self.question_count_var,
            **styles.get_entry_config()
        ).pack(side=ctk.LEFT, padx=(styles.SPACING['sm'], styles.SPACING['lg']))
        
        ctk.CTkLabel(
            count_row,
            text="生成份数:",
            **styles.get_label_config('body')
        ).pack(side=ctk.LEFT)
        
        self.paper_count_var = ctk.IntVar(value=self.settings.generation.multi_paper.count)
        ctk.CTkEntry(
            count_row,
            width=60,
            textvariable=self.paper_count_var,
            **styles.get_entry_config()
        ).pack(side=ctk.LEFT, padx=(styles.SPACING['sm'], 0))
        
        # 不重复选项
        self.no_duplicate_var = ctk.BooleanVar(value=self.settings.generation.multi_paper.no_duplicate)
        ctk.CTkCheckBox(
            count_row,
            text="题目不重复",
            variable=self.no_duplicate_var,
            **styles.get_checkbox_config()
        ).pack(side=ctk.RIGHT)
        
        # 第三行：生成模式选项
        mode_row = ctk.CTkFrame(inner, fg_color='transparent')
        mode_row.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 每个 CSV 单独生成 PDF
        self.individual_var = ctk.BooleanVar(value=self.settings.generation.individual_csv_pdf)
        ctk.CTkCheckBox(
            mode_row,
            text="每个 CSV 单独生成 PDF",
            variable=self.individual_var,
            command=self._on_individual_mode_change,
            **styles.get_checkbox_config()
        ).pack(side=ctk.LEFT)
        
        # 统计信息
        self.batch_stats_label = ctk.CTkLabel(
            inner,
            text="",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_secondary')
        )
        self.batch_stats_label.pack(anchor='w', pady=(styles.SPACING['sm'], 0))
    
    def _on_scan_questions(self):
        """扫描题库"""
        if not self._selected_path or not self._is_folder_mode:
            return
        
        # 清空现有列表
        for widget in self.csv_list_frame.winfo_children():
            widget.destroy()
        self._csv_checkboxes.clear()
        
        # 扫描
        csv_files, file_stats = self.question_manager.scan_question_bank()
        
        if not csv_files:
            ctk.CTkLabel(
                self.csv_list_frame,
                text="未找到 CSV 文件",
                font=styles.get_font('caption'),
                text_color=styles.get_color('text_tertiary')
            ).pack(pady=styles.SPACING['md'])
            self.batch_stats_label.configure(text="")
            return
        
        # 创建复选框列表
        for file in csv_files:
            file_path = str(file)
            var = ctk.BooleanVar(value=self.settings.csv_files_status.get(file_path, True))
            self._csv_checkboxes[file_path] = var
            
            row = ctk.CTkFrame(self.csv_list_frame, fg_color='transparent')
            row.pack(fill=ctk.X, pady=2)
            
            cb = ctk.CTkCheckBox(
                row,
                text=file.name,
                variable=var,
                command=lambda fp=file_path, v=var: self._on_csv_toggle(fp, v),
                **styles.get_checkbox_config()
            )
            cb.pack(side=ctk.LEFT)
            
            # 题目数量
            count = file_stats.get(file_path, 0)
            ctk.CTkLabel(
                row,
                text=f"({count} 题)",
                font=styles.get_font('caption'),
                text_color=styles.get_color('text_tertiary')
            ).pack(side=ctk.RIGHT, padx=styles.SPACING['sm'])
        
        # 更新统计
        self._update_batch_stats()
    
    def _on_csv_toggle(self, file_path: str, var: ctk.BooleanVar):
        """CSV 文件选择切换"""
        self.settings.csv_files_status[file_path] = var.get()
        self._update_batch_stats()
    
    def _toggle_all_csv(self, select: bool):
        """全选/取消全选"""
        for file_path, var in self._csv_checkboxes.items():
            var.set(select)
            self.settings.csv_files_status[file_path] = select
        self._update_batch_stats()
    
    def _update_batch_stats(self):
        """更新批量统计信息"""
        selected_count = sum(1 for v in self._csv_checkboxes.values() if v.get())
        total_count = len(self._csv_checkboxes)
        
        if total_count > 0:
            self.batch_stats_label.configure(
                text=f"已选择 {selected_count}/{total_count} 个文件"
            )
        else:
            self.batch_stats_label.configure(text="")
    
    def _on_individual_mode_change(self):
        """当"每个 CSV 单独生成 PDF"选项改变时"""
        # 当选择单独生成模式时，可以提示用户每个 CSV 会生成一个 PDF
        if self.individual_var.get():
            self.batch_stats_label.configure(
                text="模式: 每个 CSV 文件将生成一个同名 PDF"
            )
        else:
            self._update_batch_stats()
    
    def _create_settings_section(self, parent):
        """创建快速设置区域"""
        frame = ctk.CTkFrame(parent, fg_color='transparent')
        frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 输出目录行
        row0 = ctk.CTkFrame(frame, fg_color='transparent')
        row0.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        dir_label = ctk.CTkLabel(
            row0, text="输出目录:", width=90, anchor='w',
            **styles.get_label_config('body')
        )
        dir_label.pack(side=ctk.LEFT)
        
        self.output_dir_var = ctk.StringVar(value="")
        self.output_dir_entry = ctk.CTkEntry(
            row0, width=300, textvariable=self.output_dir_var,
            placeholder_text="默认与源文件同目录",
            **styles.get_entry_config()
        )
        self.output_dir_entry.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        browse_btn = ctk.CTkButton(
            row0,
            text="浏览",
            width=60,
            height=32,
            **styles.get_button_config('secondary'),
            command=self._on_browse_output_dir
        )
        browse_btn.pack(side=ctk.LEFT)
        
        # 第一行：输出文件名 + 试卷标题
        row1 = ctk.CTkFrame(frame, fg_color='transparent')
        row1.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        name_label = ctk.CTkLabel(
            row1, text="输出文件名:", width=90, anchor='w',
            **styles.get_label_config('body')
        )
        name_label.pack(side=ctk.LEFT)
        
        self.filename_var = ctk.StringVar(value=self.settings.generation.pdf_name)
        ctk.CTkEntry(
            row1, width=150, textvariable=self.filename_var,
            placeholder_text="自动使用文件名", **styles.get_entry_config()
        ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        topic_label = ctk.CTkLabel(
            row1, text="试卷标题:", **styles.get_label_config('body')
        )
        topic_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        self.topic_var = ctk.StringVar(value=self.settings.generation.topic)
        ctk.CTkEntry(
            row1, width=120, textvariable=self.topic_var,
            placeholder_text="选择题", **styles.get_entry_config()
        ).pack(side=ctk.LEFT)
        
        # 第二行：命题人 + 选项设置
        row2 = ctk.CTkFrame(frame, fg_color='transparent')
        row2.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        author_label = ctk.CTkLabel(
            row2, text="命题人:", width=90, anchor='w',
            **styles.get_label_config('body')
        )
        author_label.pack(side=ctk.LEFT)
        
        self.author_var = ctk.StringVar(value=self.settings.generation.author)
        ctk.CTkEntry(
            row2, width=120, textvariable=self.author_var,
            placeholder_text="试卷生成器", **styles.get_entry_config()
        ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 随机选项
        self.shuffle_var = ctk.BooleanVar(value=self.settings.generation.display.shuffle_questions)
        ctk.CTkCheckBox(
            row2, text="随机打乱选项",
            variable=self.shuffle_var,
            **styles.get_checkbox_config()
        ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['md']))
        
        # 答案分离
        self.separate_var = ctk.BooleanVar(value=self.settings.generation.display.separate_answers)
        ctk.CTkCheckBox(
            row2, text="答案分离",
            variable=self.separate_var,
            **styles.get_checkbox_config()
        ).pack(side=ctk.LEFT)
    
    def _create_bottom_area(self):
        """创建底部区域"""
        bottom = ctk.CTkFrame(self.left_panel, fg_color='transparent')
        bottom.pack(fill=ctk.X, padx=styles.SPACING['xl'], pady=styles.SPACING['lg'])
        
        # 状态提示
        self.status_label = ctk.CTkLabel(
            bottom,
            text="请先选择 CSV 文件或文件夹",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_tertiary')
        )
        self.status_label.pack(pady=(0, styles.SPACING['sm']))
        
        # 进度条
        self.progress_panel = ProgressPanel(bottom)
        self.progress_panel.pack(fill=ctk.X, pady=(0, styles.SPACING['md']))
        
        # 底部工具栏
        toolbar = ctk.CTkFrame(bottom, fg_color='transparent')
        toolbar.pack(fill=ctk.X)
        
        # 左侧：设置按钮
        left_frame = ctk.CTkFrame(toolbar, fg_color='transparent')
        left_frame.pack(side=ctk.LEFT)
        
        # 设置按钮（齿轮图标 + 文字）
        self.settings_btn = ctk.CTkButton(
            left_frame,
            text="⚙ 设置",
            width=90,
            height=36,
            font=styles.get_font('body'),
            corner_radius=styles.CORNER_RADIUS['sm'],
            fg_color='transparent',
            hover_color=styles.get_color('surface'),
            text_color=styles.get_color('text_secondary'),
            border_width=1,
            border_color=styles.get_color('border'),
            command=self._toggle_settings
        )
        self.settings_btn.pack(side=ctk.LEFT)
        
        # 右侧：生成按钮
        right_frame = ctk.CTkFrame(toolbar, fg_color='transparent')
        right_frame.pack(side=ctk.RIGHT)
        
        self.generate_btn = ctk.CTkButton(
            right_frame,
            text="生成 PDF",
            width=140,
            height=40,
            font=styles.get_font('subheading', 'bold'),
            corner_radius=styles.CORNER_RADIUS['md'],
            fg_color=styles.get_color('accent'),
            hover_color=styles.get_color('accent_hover'),
            text_color='#FFFFFF',
            command=self._on_generate,
            state='disabled'
        )
        self.generate_btn.pack(side=ctk.RIGHT)
    
    def _toggle_settings(self):
        """切换设置界面"""
        self._is_settings_view = not self._is_settings_view
        
        if self._is_settings_view:
            # 进入设置界面
            self.tabs['layout'].lift()
            self._current_tab = 'layout'
            # 更新按钮状态（按下状态）
            self.settings_btn.configure(
                fg_color=styles.get_color('accent'),
                text_color='#FFFFFF',
                border_color=styles.get_color('accent'),
                text="⚙ 返回"
            )
        else:
            # 返回主界面
            self.tabs['main'].lift()
            self._current_tab = 'main'
            # 恢复按钮状态
            self.settings_btn.configure(
                fg_color='transparent',
                text_color=styles.get_color('text_secondary'),
                border_color=styles.get_color('border'),
                text="⚙ 设置"
            )
    
    def _on_select_file(self):
        """选择 CSV 文件"""
        file_path = filedialog.askopenfilename(
            title="选择 CSV 题库文件",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")]
        )
        if file_path:
            self._set_selected_path(Path(file_path), is_folder=False)
    
    def _on_select_folder(self):
        """选择文件夹"""
        folder_path = filedialog.askdirectory(title="选择题库文件夹")
        if folder_path:
            self._set_selected_path(Path(folder_path), is_folder=True)
    
    def _on_browse_output_dir(self):
        """浏览输出目录"""
        dir_path = filedialog.askdirectory(title="选择输出目录")
        if dir_path:
            self.output_dir_var.set(dir_path)
    
    def _set_selected_path(self, path: Path, is_folder: bool):
        """设置选中的路径"""
        self._selected_path = path
        self._is_folder_mode = is_folder
        
        # 更新界面
        self.path_label.configure(text=path.name)
        
        if is_folder:
            # 统计文件夹中的 CSV 文件数量
            csv_count = len(list(path.rglob("*.csv")))
            self.mode_label.configure(text=f"批量模式：找到 {csv_count} 个 CSV 文件")
            self.file_hint.configure(text="已选择文件夹")
            # 更新设置
            self.settings.question_dir = path
            # 展开窗口，显示右侧批量配置面板
            self._expand_window()
            # 自动扫描
            self._on_scan_questions()
        else:
            self.mode_label.configure(text="快速转换模式")
            self.file_hint.configure(text="已选择文件")
            # 自动设置文件名
            if not self.filename_var.get() or self.filename_var.get() == self.settings.generation.pdf_name:
                self.filename_var.set(path.stem)
            # 收缩窗口，隐藏右侧批量配置面板
            self._collapse_window()
        
        # 启用生成按钮
        self.generate_btn.configure(state='normal')
        self.status_label.configure(
            text="已就绪，点击生成 PDF",
            text_color=styles.get_color('success')
        )
        
        # 高亮
        self.file_zone.configure(border_color=styles.get_color('accent'))
    
    def _expand_window(self):
        """展开窗口显示右侧批量配置面板"""
        # 显示右侧面板
        self.right_panel.pack(side=ctk.RIGHT, fill=ctk.Y)
        # 调整窗口大小
        new_x = self._center_x - (self.expanded_width - self.default_width) // 2
        self.geometry(f"{self.expanded_width}x{self.window_height}+{new_x}+{self._center_y}")
    
    def _collapse_window(self):
        """收缩窗口隐藏右侧批量配置面板"""
        # 隐藏右侧面板
        self.right_panel.pack_forget()
        # 恢复窗口大小
        self.geometry(f"{self.default_width}x{self.window_height}+{self._center_x}+{self._center_y}")
    
    def _on_generate(self):
        """生成 PDF"""
        if self._is_generating:
            return
        
        if not self._selected_path:
            self._show_error("请先选择 CSV 文件或文件夹")
            return
        
        # 同步设置
        self._sync_settings()
        
        # 验证模板
        if not self.settings.template_file.exists():
            self._show_error("LaTeX 模板文件不存在，请在「页面设置」中检查")
            return
        
        # 开始生成
        self._is_generating = True
        self.generate_btn.configure(state='disabled')
        self.status_label.configure(
            text="正在生成...",
            text_color=styles.get_color('text_secondary')
        )
        
        # 启动工作线程
        self._worker_thread = threading.Thread(
            target=self._generation_worker
        )
        self._worker_thread.daemon = True
        self._worker_thread.start()
    
    def _sync_settings(self):
        """同步设置"""
        gen = self.settings.generation
        
        # 保存主界面的设置值
        main_shuffle = self.shuffle_var.get()
        main_separate = self.separate_var.get()
        
        # 同步页面设置（这会更新其他设置如模板路径等）
        if 'layout' in self.tabs and hasattr(self.tabs['layout'], 'sync_to_settings'):
            self.tabs['layout'].sync_to_settings()
        
        # 主界面的设置优先（覆盖页面设置中的值）
        gen.pdf_name = self.filename_var.get() or "选择题试卷"
        gen.topic = self.topic_var.get() or "选择题"
        gen.author = self.author_var.get() or "试卷生成器"
        gen.display.shuffle_questions = main_shuffle
        gen.display.separate_answers = main_separate
        
        # 输出目录设置
        output_dir_str = self.output_dir_var.get().strip()
        if output_dir_str:
            self.settings.output_file = Path(output_dir_str) / f"{gen.pdf_name}.pdf"
        elif self._selected_path:
            if self._is_folder_mode:
                self.settings.output_file = self._selected_path / f"{gen.pdf_name}.pdf"
            else:
                self.settings.output_file = self._selected_path.parent / f"{gen.pdf_name}.pdf"
        
        # 批量模式的设置
        if self._is_folder_mode:
            gen.num_questions = self.question_count_var.get()
            gen.multi_paper.count = self.paper_count_var.get()
            gen.multi_paper.no_duplicate = self.no_duplicate_var.get()
            gen.multi_paper.enabled = self.paper_count_var.get() > 1
            gen.individual_csv_pdf = self.individual_var.get()
    
    def _generation_worker(self):
        """生成工作线程"""
        try:
            # 获取输出目录
            output_dir = self.settings.output_file.parent
            print(f"[DEBUG] 输出目录: {output_dir}")
            
            if self._is_folder_mode:
                # 批量模式
                gen = self.settings.generation
                print(f"[DEBUG] 批量生成模式")
                print(f"[DEBUG] 题库目录: {self.settings.question_dir}")
                print(f"[DEBUG] 每份题目数: {gen.num_questions}")
                print(f"[DEBUG] 生成份数: {gen.multi_paper.count}")
                print(f"[DEBUG] multi_paper.enabled: {gen.multi_paper.enabled}")
                print(f"[DEBUG] 不重复: {gen.multi_paper.no_duplicate}")
                
                result = self.pdf_generator.generate("")
            else:
                # 单文件模式
                print(f"[DEBUG] 单文件模式: {self._selected_path}")
                result = self.pdf_generator.generate_from_csv(
                    self._selected_path,
                    output_dir
                )
            
            self.after(0, lambda: self._on_complete(result))
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.after(0, lambda: self._on_error(str(e)))
    
    def _on_complete(self, result):
        """生成完成"""
        self._is_generating = False
        self.generate_btn.configure(state='normal')
        
        if result.success:
            self.status_label.configure(
                text="生成成功",
                text_color=styles.get_color('success')
            )
            self._show_success_dialog(result.pdf_files)
        else:
            self.status_label.configure(
                text="生成失败",
                text_color=styles.get_color('error')
            )
            self._show_error(result.message)
    
    def _on_error(self, error: str):
        """生成出错"""
        self._is_generating = False
        self.generate_btn.configure(state='normal')
        self.status_label.configure(
            text="生成出错",
            text_color=styles.get_color('error')
        )
        self._show_error(f"生成出错: {error}")
    
    def _on_progress(self, value: float, status: str):
        """进度更新"""
        self.after(0, lambda: self.progress_panel.update_progress(value, status))
    
    def _show_success_dialog(self, pdf_files: List[str]):
        """显示成功对话框"""
        if not pdf_files:
            return
        
        pdf_path = Path(pdf_files[0])
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("生成成功")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # 居中
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 400) // 2
        y = self.winfo_y() + (self.winfo_height() - 200) // 2
        dialog.geometry(f"+{x}+{y}")
        
        dialog.configure(fg_color=styles.get_color('background'))
        
        content = ctk.CTkFrame(dialog, fg_color='transparent')
        content.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['xl'], pady=styles.SPACING['lg'])
        
        # 标题
        ctk.CTkLabel(
            content,
            text="PDF 生成成功",
            font=styles.get_font('heading', 'bold'),
            text_color=styles.get_color('success')
        ).pack(pady=(0, styles.SPACING['md']))
        
        # 信息
        if len(pdf_files) == 1:
            ctk.CTkLabel(
                content, text=f"文件: {pdf_path.name}",
                **styles.get_label_config('body')
            ).pack()
        else:
            ctk.CTkLabel(
                content, text=f"共生成 {len(pdf_files)} 个 PDF 文件",
                **styles.get_label_config('body')
            ).pack()
        
        ctk.CTkLabel(
            content, text=f"位置: {pdf_path.parent}",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_secondary')
        ).pack(pady=(styles.SPACING['xs'], styles.SPACING['md']))
        
        # 按钮
        btn_frame = ctk.CTkFrame(content, fg_color='transparent')
        btn_frame.pack()
        
        if len(pdf_files) == 1:
            ctk.CTkButton(
                btn_frame, text="打开 PDF", width=100, height=36,
                **styles.get_button_config('primary'),
                command=lambda: self._open_file(pdf_path)
            ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        ctk.CTkButton(
            btn_frame, text="显示文件夹", width=100, height=36,
            **styles.get_button_config('secondary'),
            command=lambda: self._show_in_folder(pdf_path)
        ).pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        ctk.CTkButton(
            btn_frame, text="关闭", width=80, height=36,
            **styles.get_button_config('secondary'),
            command=dialog.destroy
        ).pack(side=ctk.LEFT)
    
    def _open_file(self, path: Path):
        """打开文件"""
        try:
            if platform.system() == 'Darwin':
                subprocess.run(['open', str(path)])
            elif platform.system() == 'Windows':
                subprocess.run(['start', '', str(path)], shell=True)
            else:
                subprocess.run(['xdg-open', str(path)])
        except Exception as e:
            print(f"打开文件失败: {e}")
    
    def _show_in_folder(self, path: Path):
        """显示文件夹"""
        try:
            if platform.system() == 'Darwin':
                subprocess.run(['open', '-R', str(path)])
            elif platform.system() == 'Windows':
                subprocess.run(['explorer', '/select,', str(path)])
            else:
                subprocess.run(['xdg-open', str(path.parent)])
        except Exception as e:
            print(f"打开文件夹失败: {e}")
    
    def _show_error(self, message: str):
        """显示错误对话框"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("错误")
        dialog.geometry("350x150")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 350) // 2
        y = self.winfo_y() + (self.winfo_height() - 150) // 2
        dialog.geometry(f"+{x}+{y}")
        
        dialog.configure(fg_color=styles.get_color('background'))
        
        content = ctk.CTkFrame(dialog, fg_color='transparent')
        content.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['xl'], pady=styles.SPACING['lg'])
        
        ctk.CTkLabel(
            content, text="错误",
            font=styles.get_font('subheading', 'bold'),
            text_color=styles.get_color('error')
        ).pack(pady=(0, styles.SPACING['sm']))
        
        ctk.CTkLabel(
            content, text=message,
            **styles.get_label_config('body'),
            wraplength=300
        ).pack()
        
        ctk.CTkButton(
            content, text="确定", width=80, height=36,
            **styles.get_button_config('primary'),
            command=dialog.destroy
        ).pack(pady=(styles.SPACING['md'], 0))
