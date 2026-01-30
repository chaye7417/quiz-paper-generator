"""
侧边栏导航组件

提供 macOS 风格的侧边栏导航。
"""

import customtkinter as ctk
from typing import Callable, Optional, List, Dict

from .styles import styles


class SidebarItem:
    """侧边栏项目数据类"""
    def __init__(self, id: str, title: str, icon: str = ""):
        self.id = id
        self.title = title
        self.icon = icon


class Sidebar(ctk.CTkFrame):
    """
    侧边栏导航组件
    
    提供 macOS 风格的侧边栏，支持多个导航项目的切换。
    """
    
    def __init__(
        self,
        master,
        items: List[SidebarItem],
        on_select: Optional[Callable[[str], None]] = None,
        width: int = 200,
        **kwargs
    ):
        """
        初始化侧边栏
        
        Args:
            master: 父容器
            items: 导航项目列表
            on_select: 选择回调函数
            width: 侧边栏宽度
        """
        super().__init__(
            master,
            width=width,
            corner_radius=0,
            fg_color=styles.get_color('sidebar'),
            **kwargs
        )
        
        self.items = items
        self._on_select = on_select
        self._width = width
        self._selected_id: Optional[str] = None
        self._buttons: Dict[str, ctk.CTkButton] = {}
        
        # 防止自动调整大小
        self.pack_propagate(False)
        
        self._create_widgets()
        
        # 注意：不在初始化时自动选中，由主窗口在所有组件创建完成后调用 select()
    
    def _create_widgets(self):
        """创建界面元素"""
        # 应用标题
        title_frame = ctk.CTkFrame(self, fg_color='transparent')
        title_frame.pack(fill=ctk.X, padx=styles.SPACING['md'], pady=styles.SPACING['lg'])
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="选择题生成器",
            font=styles.get_font('subheading', 'bold'),
            text_color=styles.get_color('text_primary')
        )
        title_label.pack(anchor='w')
        
        # 分隔线
        separator = ctk.CTkFrame(self, height=1, fg_color=styles.get_color('border'))
        separator.pack(fill=ctk.X, padx=styles.SPACING['md'], pady=styles.SPACING['sm'])
        
        # 导航项目
        nav_frame = ctk.CTkFrame(self, fg_color='transparent')
        nav_frame.pack(fill=ctk.BOTH, expand=True, padx=styles.SPACING['sm'], pady=styles.SPACING['sm'])
        
        for item in self.items:
            btn = self._create_nav_button(nav_frame, item)
            self._buttons[item.id] = btn
            btn.pack(fill=ctk.X, pady=2)
        
        # 底部区域
        self._create_footer()
    
    def _create_nav_button(self, parent, item: SidebarItem) -> ctk.CTkButton:
        """创建导航按钮"""
        text = item.title
        
        btn = ctk.CTkButton(
            parent,
            text=text,
            anchor='w',
            height=36,
            corner_radius=styles.CORNER_RADIUS['sm'],
            fg_color='transparent',
            hover_color=styles.get_color('sidebar_selected'),
            text_color=styles.get_color('text_primary'),
            font=styles.get_font('body'),
            command=lambda: self.select(item.id)
        )
        
        return btn
    
    def _create_footer(self):
        """创建底部区域"""
        footer_frame = ctk.CTkFrame(self, fg_color='transparent')
        footer_frame.pack(fill=ctk.X, side=ctk.BOTTOM, padx=styles.SPACING['md'], pady=styles.SPACING['md'])
        
        # 主题切换
        theme_frame = ctk.CTkFrame(footer_frame, fg_color='transparent')
        theme_frame.pack(fill=ctk.X, pady=styles.SPACING['sm'])
        
        theme_label = ctk.CTkLabel(
            theme_frame,
            text="主题模式",
            font=styles.get_font('caption'),
            text_color=styles.get_color('text_secondary')
        )
        theme_label.pack(side=ctk.LEFT)
        
        # 主题选择器
        self.theme_var = ctk.StringVar(value=ctk.get_appearance_mode())
        theme_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["System", "Light", "Dark"],
            variable=self.theme_var,
            command=self._on_theme_change,
            width=80,
            height=28,
            font=styles.get_font('caption')
        )
        theme_menu.pack(side=ctk.RIGHT)
        
        # 版本信息
        version_label = ctk.CTkLabel(
            footer_frame,
            text="v2.0.0",
            font=styles.get_font('small'),
            text_color=styles.get_color('text_tertiary')
        )
        version_label.pack(anchor='w', pady=(styles.SPACING['sm'], 0))
    
    def _on_theme_change(self, value: str):
        """主题改变回调"""
        ctk.set_appearance_mode(value)
    
    def select(self, item_id: str):
        """
        选中指定的导航项
        
        Args:
            item_id: 项目 ID
        """
        if item_id not in self._buttons:
            return
        
        # 更新按钮样式
        for id, btn in self._buttons.items():
            if id == item_id:
                btn.configure(
                    fg_color=styles.get_color('sidebar_selected'),
                    text_color=styles.get_color('accent')
                )
            else:
                btn.configure(
                    fg_color='transparent',
                    text_color=styles.get_color('text_primary')
                )
        
        self._selected_id = item_id
        
        # 触发回调
        if self._on_select:
            self._on_select(item_id)
    
    @property
    def selected_id(self) -> Optional[str]:
        """获取当前选中的项目 ID"""
        return self._selected_id

