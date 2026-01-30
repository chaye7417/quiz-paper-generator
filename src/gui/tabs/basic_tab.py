"""
快速转换选项卡

核心功能：单个 CSV 文件快速转换为 PDF。
"""

import customtkinter as ctk
from tkinter import filedialog
from typing import Callable, Optional
from pathlib import Path

from ..styles import styles
from ...logic.settings import AppSettings


class BasicTab(ctk.CTkFrame):
    """
    快速转换选项卡
    
    核心功能：
    - CSV 文件选择区域（主要入口）
    - 快速生成 PDF
    - 基本输出选项
    """
    
    def __init__(
        self,
        master,
        settings: AppSettings,
        on_scan: Optional[Callable] = None,
        on_generate: Optional[Callable[[Path], None]] = None,
        **kwargs
    ):
        """
        初始化快速转换选项卡
        
        Args:
            master: 父容器
            settings: 应用设置对象
            on_scan: 扫描题库回调函数
            on_generate: 生成 PDF 回调函数（传入 CSV 文件路径）
        """
        super().__init__(master, fg_color='transparent', **kwargs)
        
        self.settings = settings
        self._on_scan = on_scan
        self._on_generate = on_generate
        self._selected_csv: Optional[Path] = None
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 顶部标题说明
        self._create_header()
        
        # CSV 文件选择区域（核心功能）
        self._create_file_drop_zone()
        
        # 快速设置区域
        self._create_quick_settings()
        
        # 生成按钮
        self._create_generate_button()
    
    def _create_header(self):
        """创建顶部标题"""
        header_frame = ctk.CTkFrame(self, fg_color='transparent')
        header_frame.pack(fill=ctk.X, pady=(0, styles.SPACING['lg']))
        
        title = ctk.CTkLabel(
            header_frame,
            text="CSV 转 PDF",
            font=styles.get_font('heading', 'bold'),
            text_color=styles.get_color('text_primary')
        )
        title.pack(anchor='w')
        
        desc = ctk.CTkLabel(
            header_frame,
            text="选择 CSV 题库文件，一键生成排版精美的 PDF 试卷",
            font=styles.get_font('body'),
            text_color=styles.get_color('text_secondary')
        )
        desc.pack(anchor='w', pady=(styles.SPACING['xs'], 0))
    
    def _create_file_drop_zone(self):
        """创建文件选择区域"""
        # 拖拽区域容器
        self.drop_zone = ctk.CTkFrame(
            self,
            fg_color=styles.get_color('surface'),
            corner_radius=styles.CORNER_RADIUS['lg'],
            border_width=2,
            border_color=styles.get_color('border')
        )
        self.drop_zone.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 内部内容
        inner_frame = ctk.CTkFrame(self.drop_zone, fg_color='transparent')
        inner_frame.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['xl'], pady=styles.SPACING['xl'])
        
        # 提示文字
        self.drop_label = ctk.CTkLabel(
            inner_frame,
            text="点击选择 CSV 文件",
            font=styles.get_font('subheading'),
            text_color=styles.get_color('text_secondary')
        )
        self.drop_label.pack(pady=(styles.SPACING['lg'], styles.SPACING['sm']))
        
        # 已选文件显示
        self.file_label = ctk.CTkLabel(
            inner_frame,
            text="",
            font=styles.get_font('body', 'bold'),
            text_color=styles.get_color('accent')
        )
        self.file_label.pack(pady=styles.SPACING['sm'])
        
        # 选择按钮
        select_btn = ctk.CTkButton(
            inner_frame,
            text="选择文件",
            width=140,
            height=38,
            **styles.get_button_config('primary'),
            command=self._on_select_file
        )
        select_btn.pack(pady=(styles.SPACING['md'], styles.SPACING['lg']))
        
        # 绑定整个区域的点击事件
        self.drop_zone.bind('<Button-1>', lambda e: self._on_select_file())
        inner_frame.bind('<Button-1>', lambda e: self._on_select_file())
        self.drop_label.bind('<Button-1>', lambda e: self._on_select_file())
        
        # 尝试绑定拖拽事件（如果系统支持）
        try:
            self.drop_zone.drop_target_register('DND_Files')
            self.drop_zone.dnd_bind('<<Drop>>', self._on_file_drop)
        except Exception:
            pass
    
    def _create_quick_settings(self):
        """创建快速设置区域"""
        settings_frame = ctk.CTkFrame(self, fg_color='transparent')
        settings_frame.pack(fill=ctk.X, pady=styles.SPACING['md'])
        
        # 第一行：输出目录
        row0 = ctk.CTkFrame(settings_frame, fg_color='transparent')
        row0.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        dir_label = ctk.CTkLabel(
            row0,
            text="输出目录:",
            width=90,
            anchor='w',
            **styles.get_label_config('body')
        )
        dir_label.pack(side=ctk.LEFT)
        
        self.output_dir_var = ctk.StringVar(value="")
        self.output_dir_entry = ctk.CTkEntry(
            row0,
            width=280,
            textvariable=self.output_dir_var,
            placeholder_text="默认与 CSV 文件同目录",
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
        
        # 第二行：PDF 文件名 + 显示答案
        row1 = ctk.CTkFrame(settings_frame, fg_color='transparent')
        row1.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        name_label = ctk.CTkLabel(
            row1,
            text="输出文件名:",
            width=90,
            anchor='w',
            **styles.get_label_config('body')
        )
        name_label.pack(side=ctk.LEFT)
        
        self.filename_var = ctk.StringVar(value=self.settings.generation.pdf_name)
        filename_entry = ctk.CTkEntry(
            row1,
            width=200,
            textvariable=self.filename_var,
            placeholder_text="自动使用 CSV 文件名",
            **styles.get_entry_config()
        )
        filename_entry.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 显示答案
        self.show_answers_var = ctk.BooleanVar(value=self.settings.generation.display.show_answers)
        answers_cb = ctk.CTkCheckBox(
            row1,
            text="显示答案",
            variable=self.show_answers_var,
            command=self._on_settings_change,
            **styles.get_checkbox_config()
        )
        answers_cb.pack(side=ctk.LEFT)
        
        # 第三行：试卷标题 + 命题人
        row2 = ctk.CTkFrame(settings_frame, fg_color='transparent')
        row2.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        # 试卷标题
        topic_label = ctk.CTkLabel(
            row2,
            text="试卷标题:",
            width=90,
            anchor='w',
            **styles.get_label_config('body')
        )
        topic_label.pack(side=ctk.LEFT)
        
        self.topic_var = ctk.StringVar(value=self.settings.generation.topic)
        topic_entry = ctk.CTkEntry(
            row2,
            width=140,
            textvariable=self.topic_var,
            placeholder_text="选择题",
            **styles.get_entry_config()
        )
        topic_entry.pack(side=ctk.LEFT, padx=(0, styles.SPACING['lg']))
        
        # 命题人
        author_label = ctk.CTkLabel(
            row2,
            text="命题人:",
            **styles.get_label_config('body')
        )
        author_label.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
        
        self.author_var = ctk.StringVar(value=self.settings.generation.author)
        author_entry = ctk.CTkEntry(
            row2,
            width=140,
            textvariable=self.author_var,
            placeholder_text="试卷生成器",
            **styles.get_entry_config()
        )
        author_entry.pack(side=ctk.LEFT)
    
    def _create_generate_button(self):
        """创建生成按钮"""
        btn_frame = ctk.CTkFrame(self, fg_color='transparent')
        btn_frame.pack(fill=ctk.X, pady=styles.SPACING['lg'])
        
        self.generate_btn = ctk.CTkButton(
            btn_frame,
            text="生成 PDF",
            width=180,
            height=46,
            font=styles.get_font('subheading', 'bold'),
            corner_radius=styles.CORNER_RADIUS['md'],
            fg_color=styles.get_color('accent'),
            hover_color=styles.get_color('accent_hover'),
            text_color='#FFFFFF',
            command=self._on_generate_click,
            state='disabled'
        )
        self.generate_btn.pack()
        
        # 状态提示
        self.status_label = ctk.CTkLabel(
            btn_frame,
            text="请先选择 CSV 文件",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_tertiary')
        )
        self.status_label.pack(pady=(styles.SPACING['sm'], 0))
        
        # 提示信息
        hint_label = ctk.CTkLabel(
            btn_frame,
            text="更多选项请前往「页面设置」",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_tertiary')
        )
        hint_label.pack(pady=(styles.SPACING['lg'], 0))
    
    def _on_select_file(self):
        """选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择 CSV 题库文件",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if file_path:
            self._set_selected_file(Path(file_path))
    
    def _on_file_drop(self, event):
        """文件拖入回调"""
        try:
            file_path = event.data
            file_path = file_path.strip('{}')
            
            if file_path.lower().endswith('.csv'):
                self._set_selected_file(Path(file_path))
            else:
                self.status_label.configure(
                    text="请选择 CSV 格式的文件",
                    text_color=styles.get_color('warning')
                )
        except Exception as e:
            print(f"拖拽处理出错: {e}")
    
    def _set_selected_file(self, file_path: Path):
        """设置选中的文件"""
        self._selected_csv = file_path
        
        # 更新界面
        self.file_label.configure(text=f"已选择: {file_path.name}")
        self.drop_label.configure(text="点击可重新选择")
        
        # 更新文件名默认值
        if not self.filename_var.get() or self.filename_var.get() == self.settings.generation.pdf_name:
            self.filename_var.set(file_path.stem)
        
        # 启用生成按钮
        self.generate_btn.configure(state='normal')
        self.status_label.configure(
            text="已就绪",
            text_color=styles.get_color('success')
        )
        
        # 高亮显示拖拽区域
        self.drop_zone.configure(border_color=styles.get_color('accent'))
    
    def _on_generate_click(self):
        """生成按钮点击"""
        if not self._selected_csv or not self._selected_csv.exists():
            self.status_label.configure(
                text="请先选择有效的 CSV 文件",
                text_color=styles.get_color('error')
            )
            return
        
        # 同步设置
        self.sync_to_settings()
        
        # 调用生成回调
        if self._on_generate:
            self._on_generate(self._selected_csv)
    
    def _on_browse_output_dir(self):
        """浏览输出目录"""
        dir_path = filedialog.askdirectory(
            title="选择输出目录"
        )
        if dir_path:
            self.output_dir_var.set(dir_path)
    
    def _on_settings_change(self):
        """设置改变回调"""
        self.settings.generation.display.show_answers = self.show_answers_var.get()
    
    def get_output_dir(self) -> Optional[Path]:
        """获取输出目录"""
        output_dir = self.output_dir_var.get().strip()
        if output_dir:
            return Path(output_dir)
        elif self._selected_csv:
            return self._selected_csv.parent
        return None
    
    def update_status(self, text: str, status: str = 'info'):
        """更新状态标签"""
        color_map = {
            'info': 'text_tertiary',
            'success': 'success',
            'warning': 'warning',
            'error': 'error'
        }
        self.status_label.configure(
            text=text,
            text_color=styles.get_color(color_map.get(status, 'text_tertiary'))
        )
    
    def get_selected_csv(self) -> Optional[Path]:
        """获取选中的 CSV 文件路径"""
        return self._selected_csv
    
    def sync_from_settings(self):
        """从设置同步到界面"""
        gen = self.settings.generation
        
        self.show_answers_var.set(gen.display.show_answers)
        self.filename_var.set(gen.pdf_name)
        self.topic_var.set(gen.topic)
        self.author_var.set(gen.author)
    
    def sync_to_settings(self):
        """从界面同步到设置"""
        gen = self.settings.generation
        
        gen.display.show_answers = self.show_answers_var.get()
        gen.pdf_name = self.filename_var.get() or "选择题试卷"
        gen.topic = self.topic_var.get() or "选择题"
        gen.author = self.author_var.get() or "试卷生成器"
