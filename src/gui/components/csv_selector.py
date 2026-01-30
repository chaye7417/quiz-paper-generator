"""
CSV 文件选择器组件

提供 CSV 文件的多选界面。
支持动态分类检测和按分类筛选。
"""

import customtkinter as ctk
from pathlib import Path
from typing import Dict, Callable, Optional, List, Set

from ..styles import styles


class CSVSelectorDialog(ctk.CTkToplevel):
    """
    CSV 文件选择对话框
    
    显示可用的 CSV 文件列表，支持全选、按分类选择等功能。
    自动检测文件分类（根据父目录名或文件名前缀）。
    """
    
    def __init__(
        self,
        master,
        csv_files: List[Path],
        csv_status: Dict[str, bool],
        on_update: Optional[Callable[[str, bool], None]] = None
    ):
        """
        初始化 CSV 选择器
        
        Args:
            master: 父窗口
            csv_files: CSV 文件路径列表
            csv_status: 当前选择状态字典
            on_update: 状态更新回调函数
        """
        super().__init__(master)
        
        self.csv_files = csv_files
        self.csv_status = csv_status
        self.on_update = on_update
        self.checkbox_vars: Dict[str, ctk.BooleanVar] = {}
        
        # 检测分类
        self.categories = self._detect_categories()
        
        self._setup_window()
        self._create_widgets()
    
    def _detect_categories(self) -> List[str]:
        """
        自动检测文件分类
        
        检测策略：
        1. 收集所有不同的父目录名
        2. 如果只有一个父目录，则尝试从文件名前缀提取
        
        Returns:
            分类名称列表
        """
        if not self.csv_files:
            return []
        
        # 收集父目录名
        parent_dirs: Set[str] = set()
        for file in self.csv_files:
            parent_name = file.parent.name
            if parent_name and parent_name != '.':
                parent_dirs.add(parent_name)
        
        # 如果有多个不同的父目录，使用目录名作为分类
        if len(parent_dirs) > 1:
            return sorted(parent_dirs)
        
        # 否则尝试从文件名提取分类（格式：分类_xxx.csv）
        prefixes: Set[str] = set()
        for file in self.csv_files:
            name = file.stem
            if '_' in name:
                prefix = name.split('_')[0]
                if len(prefix) >= 2:  # 至少2个字符
                    prefixes.add(prefix)
        
        if len(prefixes) > 1:
            return sorted(prefixes)
        
        return []
    
    def _setup_window(self):
        """设置窗口属性"""
        self.title("选择 CSV 题库文件")
        self.geometry("700x500")
        self.minsize(600, 400)
        
        # 设置为模态窗口
        self.transient(self.master)
        self.grab_set()
        
        # 居中显示
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 700) // 2
        y = (self.winfo_screenheight() - 500) // 2
        self.geometry(f"+{x}+{y}")
        
        # 设置背景色
        self.configure(fg_color=styles.get_color('background'))
    
    def _create_widgets(self):
        """创建界面元素"""
        # 标题
        title_label = ctk.CTkLabel(
            self,
            text="选择要加载的题库文件",
            **styles.get_label_config('heading')
        )
        title_label.pack(pady=(styles.SPACING['xl'], styles.SPACING['md']), padx=styles.SPACING['xl'], anchor='w')
        
        # 说明
        info_label = ctk.CTkLabel(
            self,
            text="选择您希望在生成题目时使用的 CSV 文件。默认全部选中。",
            **styles.get_label_config('caption')
        )
        info_label.pack(pady=(0, styles.SPACING['lg']), padx=styles.SPACING['xl'], anchor='w')
        
        # 快捷操作按钮
        self._create_action_buttons()
        
        # 文件列表
        self._create_file_list()
        
        # 底部按钮
        self._create_bottom_buttons()
    
    def _create_action_buttons(self):
        """创建快捷操作按钮"""
        action_frame = ctk.CTkFrame(self, fg_color='transparent')
        action_frame.pack(fill=ctk.X, padx=styles.SPACING['xl'], pady=(0, styles.SPACING['md']))
        
        # 基础按钮：全选、全不选
        buttons = [
            ("全选", lambda: self._select_all(True)),
            ("全不选", lambda: self._select_all(False)),
        ]
        
        # 动态添加分类按钮
        for category in self.categories:
            # 限制按钮文字长度
            btn_text = f"选中「{category[:6]}」" if len(category) > 6 else f"选中「{category}」"
            buttons.append((btn_text, lambda c=category: self._select_by_category(c)))
        
        for text, command in buttons:
            btn = ctk.CTkButton(
                action_frame,
                text=text,
                width=120,
                height=32,
                **styles.get_button_config('secondary'),
                command=command
            )
            btn.pack(side=ctk.LEFT, padx=(0, styles.SPACING['sm']))
    
    def _create_file_list(self):
        """创建文件列表"""
        # 滚动容器
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=styles.get_color('surface'),
            corner_radius=styles.CORNER_RADIUS['md']
        )
        self.scroll_frame.pack(
            fill=ctk.BOTH, 
            expand=True, 
            padx=styles.SPACING['xl'], 
            pady=(0, styles.SPACING['lg'])
        )
        
        # 为每个文件创建复选框
        for file_path in self.csv_files:
            path_str = str(file_path)
            
            # 创建变量
            var = ctk.BooleanVar(value=self.csv_status.get(path_str, True))
            self.checkbox_vars[path_str] = var
            
            # 创建复选框行
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color='transparent')
            row_frame.pack(fill=ctk.X, pady=2)
            
            checkbox = ctk.CTkCheckBox(
                row_frame,
                text="",
                variable=var,
                command=lambda p=path_str, v=var: self._on_checkbox_change(p, v),
                width=24,
                height=24,
                **styles.get_checkbox_config()
            )
            checkbox.configure(text="")  # 清除文本
            checkbox.pack(side=ctk.LEFT, padx=(styles.SPACING['sm'], styles.SPACING['xs']))
            
            # 文件名标签
            label = ctk.CTkLabel(
                row_frame,
                text=file_path.name,
                **styles.get_label_config('body'),
                anchor='w'
            )
            label.pack(side=ctk.LEFT, fill=ctk.X, expand=True)
            
            # 路径提示
            path_label = ctk.CTkLabel(
                row_frame,
                text=str(file_path.parent),
                text_color=styles.get_color('text_tertiary'),
                font=styles.get_font('caption'),
                anchor='e'
            )
            path_label.pack(side=ctk.RIGHT, padx=styles.SPACING['sm'])
    
    def _create_bottom_buttons(self):
        """创建底部按钮"""
        bottom_frame = ctk.CTkFrame(self, fg_color='transparent')
        bottom_frame.pack(fill=ctk.X, padx=styles.SPACING['xl'], pady=styles.SPACING['lg'])
        
        # 统计信息
        selected_count = sum(1 for v in self.checkbox_vars.values() if v.get())
        self.stats_label = ctk.CTkLabel(
            bottom_frame,
            text=f"已选择 {selected_count}/{len(self.csv_files)} 个文件",
            **styles.get_label_config('caption')
        )
        self.stats_label.pack(side=ctk.LEFT)
        
        # 确定按钮
        ok_btn = ctk.CTkButton(
            bottom_frame,
            text="确定",
            width=100,
            height=36,
            **styles.get_button_config('primary'),
            command=self._on_confirm
        )
        ok_btn.pack(side=ctk.RIGHT)
        
        # 取消按钮
        cancel_btn = ctk.CTkButton(
            bottom_frame,
            text="取消",
            width=100,
            height=36,
            **styles.get_button_config('secondary'),
            command=self.destroy
        )
        cancel_btn.pack(side=ctk.RIGHT, padx=(0, styles.SPACING['sm']))
    
    def _on_checkbox_change(self, path: str, var: ctk.BooleanVar):
        """复选框状态改变回调"""
        self.csv_status[path] = var.get()
        self._update_stats()
        
        if self.on_update:
            self.on_update(path, var.get())
    
    def _select_all(self, select: bool):
        """全选或全不选"""
        for path, var in self.checkbox_vars.items():
            var.set(select)
            self.csv_status[path] = select
        self._update_stats()
    
    def _select_by_category(self, category: str):
        """
        按分类选择文件
        
        匹配规则：
        1. 文件路径包含分类名
        2. 父目录名等于分类名
        3. 文件名以分类名开头
        """
        for path, var in self.checkbox_vars.items():
            file_path = Path(path)
            is_match = (
                category in path or  # 路径包含
                file_path.parent.name == category or  # 父目录匹配
                file_path.stem.startswith(category)  # 文件名前缀匹配
            )
            var.set(is_match)
            self.csv_status[path] = is_match
        self._update_stats()
    
    def _update_stats(self):
        """更新统计信息"""
        selected_count = sum(1 for v in self.checkbox_vars.values() if v.get())
        self.stats_label.configure(text=f"已选择 {selected_count}/{len(self.csv_files)} 个文件")
    
    def _on_confirm(self):
        """确认选择"""
        # 更新所有状态
        for path, var in self.checkbox_vars.items():
            self.csv_status[path] = var.get()
        self.destroy()
    
    def get_selected_files(self) -> List[str]:
        """获取选中的文件列表"""
        return [path for path, var in self.checkbox_vars.items() if var.get()]
