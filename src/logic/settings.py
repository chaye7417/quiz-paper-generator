"""
应用设置模块

管理应用程序的所有配置和设置。
通用型设计，支持任意主题的选择题生成。
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Dict, Optional, Set
import datetime
import random

from ..utils.file_utils import get_resource_path, get_app_data_dir


@dataclass
class DisplaySettings:
    """显示相关设置"""
    show_topic: bool = False  # 显示题源
    show_difficulty: bool = False  # 显示难度
    difficulty: int = 2  # 难度等级
    shuffle_questions: bool = True  # 是否随机打乱选项顺序
    separate_answers: bool = False  # 是否将答案分离到单独的 PDF（答案始终生成）


@dataclass
class WatermarkSettings:
    """水印设置"""
    enabled: bool = False
    text: str = "内部资料"
    color: str = "gray"
    opacity: float = 0.1


@dataclass
class ThemeSettings:
    """主题设置"""
    use_random_color: bool = False
    theme_color: str = "#4e9b86"
    
    # 可用的主题颜色
    THEME_COLORS: Dict[str, str] = field(default_factory=lambda: {
        "深绿色": "#4e9b86",
        "深红色": "#d93025",
        "深蓝色": "#1a73e8",
        "深紫色": "#673ab7",
        "深橙色": "#ff5722",
        "深棕色": "#795548",
        "墨绿色": "#2e7d32",
        "深粉色": "#c2185b",
        "深青色": "#00838f",
        "深靛蓝": "#303f9f"
    })
    
    # 扩展颜色（用于随机选择）
    EXTENDED_COLORS: List[str] = field(default_factory=lambda: [
        "#ff5722", "#795548", "#2e7d32", "#c2185b", "#00838f",
        "#303f9f", "#6a1b9a", "#558b2f", "#0277bd", "#ad1457",
        "#283593", "#4527a0", "#00695c", "#bf360c"
    ])
    
    # 水印颜色选项
    WATERMARK_COLORS: Dict[str, str] = field(default_factory=lambda: {
        "灰色": "gray",
        "淡红色": "red!30",
        "淡蓝色": "blue!30",
        "淡绿色": "green!30",
        "淡紫色": "purple!30"
    })
    
    def get_random_color(self) -> str:
        """获取一个随机的主题色"""
        all_colors = list(self.THEME_COLORS.values()) + self.EXTENDED_COLORS
        all_colors = list(set(all_colors))  # 移除重复
        return random.choice(all_colors)
    
    def get_current_color(self) -> str:
        """获取当前应使用的颜色"""
        if self.use_random_color:
            return self.get_random_color()
        return self.theme_color


@dataclass
class CategorySettings:
    """
    分类选题设置
    
    支持动态分类，用户可以根据 CSV 文件的目录结构或文件名来定义分类。
    """
    enabled: bool = False  # 是否启用分类选题
    first_category_first: bool = True  # 第一分类的题目是否在前
    first_category_ratio: float = 0.5  # 第一分类的比例 0-1
    
    # 动态分类标签（由程序根据扫描结果自动填充）
    category_labels: List[str] = field(default_factory=list)
    
    # 选中的分类
    selected_categories: Set[str] = field(default_factory=set)
    
    def add_category(self, label: str):
        """添加分类标签"""
        if label not in self.category_labels:
            self.category_labels.append(label)
            self.selected_categories.add(label)
    
    def clear_categories(self):
        """清空分类"""
        self.category_labels.clear()
        self.selected_categories.clear()
    
    def is_category_selected(self, label: str) -> bool:
        """检查分类是否被选中"""
        return label in self.selected_categories
    
    def toggle_category(self, label: str, selected: bool):
        """切换分类选中状态"""
        if selected:
            self.selected_categories.add(label)
        else:
            self.selected_categories.discard(label)


@dataclass
class LayoutSettings:
    """页面布局设置"""
    use_current_date: bool = True
    custom_date: Optional[str] = None
    
    def get_date_string(self) -> Optional[str]:
        """获取日期字符串"""
        if self.use_current_date:
            return None  # 使用 LaTeX 默认的当前日期
        return self.custom_date


@dataclass
class MultiPaperSettings:
    """多份试卷设置"""
    enabled: bool = False
    count: int = 3
    no_duplicate: bool = True


@dataclass
class GenerationSettings:
    """
    生成设置的聚合类
    
    将所有生成相关的设置组织在一起，便于传递和管理。
    """
    # 基本设置
    num_questions: int = 100
    pdf_name: str = "选择题试卷"
    topic: str = "选择题"
    author: str = "试卷生成器"
    keep_csv: bool = False
    
    # 各类子设置
    display: DisplaySettings = field(default_factory=DisplaySettings)
    watermark: WatermarkSettings = field(default_factory=WatermarkSettings)
    theme: ThemeSettings = field(default_factory=ThemeSettings)
    category: CategorySettings = field(default_factory=CategorySettings)
    layout: LayoutSettings = field(default_factory=LayoutSettings)
    multi_paper: MultiPaperSettings = field(default_factory=MultiPaperSettings)
    
    # 单个 CSV 生成 PDF 模式
    individual_csv_pdf: bool = False


class AppSettings:
    """
    应用设置管理器
    
    管理应用程序的全局设置，包括路径配置和生成设置。
    支持观察者模式，当设置变更时通知监听者。
    """
    
    def __init__(self):
        # 路径设置
        # 题库目录：优先使用应用数据目录，如果不存在则使用内置示例
        app_data = get_app_data_dir()
        user_question_dir = app_data / "选择题题库"
        if user_question_dir.exists():
            self.question_dir = user_question_dir
        else:
            self.question_dir = get_resource_path("选择题题库")
        
        self.output_file = Path.home() / "Downloads" / "temp_随机选择题.csv"
        
        # 模板文件：使用内置模板（用户不可修改）
        self.template_file = get_resource_path("templates/question_paper.tex")
        self.answer_template = get_resource_path("templates/answer_sheet.tex")
        
        # 生成设置
        self.generation = GenerationSettings()
        
        # CSV 文件选择状态
        self.csv_files_status: Dict[str, bool] = {}
        
        # 设置变更监听器
        self._listeners: List[Callable] = []
    
    def add_listener(self, callback: Callable):
        """添加设置变更监听器"""
        if callback not in self._listeners:
            self._listeners.append(callback)
    
    def remove_listener(self, callback: Callable):
        """移除设置变更监听器"""
        if callback in self._listeners:
            self._listeners.remove(callback)
    
    def notify_change(self, setting_name: str = None):
        """通知所有监听器设置已变更"""
        for listener in self._listeners:
            try:
                listener(setting_name)
            except Exception as e:
                print(f"通知监听器出错: {e}")
    
    def update_csv_status(self, file_path: str, selected: bool):
        """更新 CSV 文件的选择状态"""
        self.csv_files_status[file_path] = selected
        self.notify_change("csv_status")
    
    def get_selected_csv_files(self) -> List[str]:
        """获取所有选中的 CSV 文件路径"""
        return [
            path for path, selected in self.csv_files_status.items()
            if selected
        ]
    
    def select_all_csv(self, select: bool = True):
        """全选或取消全选所有 CSV 文件"""
        for path in self.csv_files_status:
            self.csv_files_status[path] = select
        self.notify_change("csv_status")
    
    def select_csv_by_category(self, category: str):
        """按分类选择 CSV 文件"""
        for path in self.csv_files_status:
            self.csv_files_status[path] = category in path
        self.notify_change("csv_status")
    
    def validate(self) -> tuple[bool, str]:
        """
        验证当前设置是否有效
        
        Returns:
            (是否有效, 错误信息)
        """
        # 检查题库目录
        if not self.question_dir.exists() or not self.question_dir.is_dir():
            return False, "题库目录不存在！"
        
        # 检查模板文件
        if not self.template_file.exists():
            return False, "LaTeX 模板文件不存在！"
        
        # 检查答案模板（如果启用答案分离）
        if self.generation.display.separate_answers:
            if not self.answer_template.exists():
                return False, "答案模板文件不存在！"
        
        return True, ""
    
    def auto_detect_categories(self, csv_files: List[Path]):
        """
        根据 CSV 文件路径自动检测分类
        
        分类检测策略：
        1. 使用 CSV 文件的父目录名作为分类
        2. 如果所有文件在同一目录，则使用文件名前缀作为分类
        """
        self.generation.category.clear_categories()
        
        if not csv_files:
            return
        
        # 收集所有父目录名
        parent_dirs = set()
        for file in csv_files:
            parent_name = file.parent.name
            if parent_name and parent_name != '.':
                parent_dirs.add(parent_name)
        
        # 如果有多个不同的父目录，使用目录名作为分类
        if len(parent_dirs) > 1:
            for dir_name in sorted(parent_dirs):
                self.generation.category.add_category(dir_name)
        else:
            # 否则尝试从文件名提取分类（假设格式为：分类_xxx.csv）
            prefixes = set()
            for file in csv_files:
                name = file.stem
                if '_' in name:
                    prefix = name.split('_')[0]
                    prefixes.add(prefix)
            
            if len(prefixes) > 1:
                for prefix in sorted(prefixes):
                    self.generation.category.add_category(prefix)
