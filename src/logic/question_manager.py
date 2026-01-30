"""
题目管理模块

负责题目的加载、筛选和随机选择逻辑。
通用型设计，支持动态分类系统。
"""

import random
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set

from ..utils.csv_handler import CSVHandler
from ..utils.file_utils import FileUtils
from .settings import AppSettings, CategorySettings


class QuestionManager:
    """
    题目管理器
    
    负责：
    - 扫描和加载题库文件
    - 根据条件筛选题目
    - 动态分类检测
    - 随机选择题目
    - 生成多份不重复试卷
    """
    
    def __init__(self, settings: AppSettings):
        """
        初始化题目管理器
        
        Args:
            settings: 应用设置对象
        """
        self.settings = settings
        self.all_questions: List[Dict] = []
        self.csv_files: List[Path] = []
        
        # 分类到题目的映射
        self.questions_by_category: Dict[str, List[Dict]] = {}
    
    def scan_question_bank(self, topic_filter: str = "") -> Tuple[List[Path], Dict[str, int]]:
        """
        扫描题库目录，获取所有符合条件的 CSV 文件
        
        Args:
            topic_filter: 主题过滤关键词
            
        Returns:
            (CSV 文件列表, 每个文件的题目数量统计)
        """
        # 获取所有 CSV 文件
        all_csv_files = FileUtils.get_all_csv_files(self.settings.question_dir)
        
        if not all_csv_files:
            return [], {}
        
        # 筛选文件
        filtered_files = []
        file_stats = {}
        
        for file in all_csv_files:
            include_file = True
            
            # 主题过滤
            if topic_filter and topic_filter not in file.name:
                include_file = False
            
            if include_file:
                filtered_files.append(file)
                # 统计题目数量
                questions = CSVHandler.read_questions(file)
                file_stats[str(file)] = len(questions)
                
                # 初始化 CSV 文件选择状态
                if str(file) not in self.settings.csv_files_status:
                    self.settings.csv_files_status[str(file)] = True
        
        self.csv_files = filtered_files
        
        # 自动检测分类
        self.settings.auto_detect_categories(filtered_files)
        
        return filtered_files, file_stats
    
    def _detect_category(self, file_path: Path) -> str:
        """
        检测文件所属的分类
        
        Args:
            file_path: CSV 文件路径
            
        Returns:
            分类标签
        """
        category_labels = self.settings.generation.category.category_labels
        
        if not category_labels:
            return "默认"
        
        # 首先检查父目录名
        parent_name = file_path.parent.name
        if parent_name in category_labels:
            return parent_name
        
        # 检查文件名前缀
        file_stem = file_path.stem
        for label in category_labels:
            if file_stem.startswith(label) or label in str(file_path):
                return label
        
        return "其他"
    
    def load_questions(self, topic_filter: str = "") -> Tuple[int, Dict[str, int]]:
        """
        加载所有选中的题目
        
        Args:
            topic_filter: 主题过滤关键词
            
        Returns:
            (总题数, 各分类题目数量统计)
        """
        self.all_questions = []
        self.questions_by_category = {}
        
        category_stats: Dict[str, int] = {}
        topic_name = topic_filter if topic_filter else self.settings.generation.topic
        
        for file in self.csv_files:
            # 检查文件是否被选中
            if not self.settings.csv_files_status.get(str(file), True):
                continue
            
            questions = CSVHandler.read_questions(file)
            
            # 检测分类
            category = self._detect_category(file)
            
            # 为每个题目添加元数据
            for q in questions:
                q['题源'] = category
                q['来源文件'] = str(file)
            
            # 更新分类统计
            if category not in category_stats:
                category_stats[category] = 0
            category_stats[category] += len(questions)
            
            # 按分类组织题目
            if category not in self.questions_by_category:
                self.questions_by_category[category] = []
            self.questions_by_category[category].extend(questions)
            
            self.all_questions.extend(questions)
        
        return len(self.all_questions), category_stats
    
    def select_random_questions(
        self,
        num_questions: int,
        category_settings: Optional[CategorySettings] = None,
        exclude_ids: Optional[Set[int]] = None
    ) -> List[Dict]:
        """
        从所有题目中随机选择指定数量的题目
        
        Args:
            num_questions: 需要选择的题目数量
            category_settings: 分类选题设置
            exclude_ids: 要排除的题目 ID 集合（用于生成不重复试卷）
            
        Returns:
            选中的题目列表
        """
        if category_settings is None:
            category_settings = self.settings.generation.category
        
        # 过滤掉已使用的题目
        available_questions = self.all_questions
        if exclude_ids:
            available_questions = [
                q for q in self.all_questions
                if id(q) not in exclude_ids
            ]
        
        # 如果没有启用分类选题或只有一个分类
        if not category_settings.enabled or len(self.questions_by_category) <= 1:
            if len(available_questions) <= num_questions:
                return available_questions.copy()
            return random.sample(available_questions, num_questions)
        
        # 按分类分组选题
        categories = list(self.questions_by_category.keys())
        if len(categories) < 2:
            if len(available_questions) <= num_questions:
                return available_questions.copy()
            return random.sample(available_questions, num_questions)
        
        # 获取两个主要分类
        first_category = categories[0]
        
        first_questions = [
            q for q in available_questions
            if q.get('题源') == first_category
        ]
        other_questions = [
            q for q in available_questions
            if q.get('题源') != first_category
        ]
        
        # 计算每类题目数量
        first_count = int(num_questions * category_settings.first_category_ratio)
        other_count = num_questions - first_count
        
        # 确保不超过可用题目数
        first_count = min(first_count, len(first_questions))
        other_count = min(other_count, len(other_questions))
        
        # 随机选择题目
        selected_first = (
            random.sample(first_questions, first_count)
            if first_questions else []
        )
        selected_other = (
            random.sample(other_questions, other_count)
            if other_questions else []
        )
        
        # 根据顺序合并题目
        if category_settings.first_category_first:
            return selected_first + selected_other
        else:
            return selected_other + selected_first
    
    def generate_multiple_papers(
        self,
        num_questions: int,
        papers_count: int,
        no_duplicate: bool = True
    ) -> List[List[Dict]]:
        """
        生成多份试卷
        
        Args:
            num_questions: 每份试卷的题目数量
            papers_count: 试卷份数
            no_duplicate: 是否确保题目不重复
            
        Returns:
            试卷列表，每份试卷是一个题目列表
        """
        papers = []
        used_question_ids: Set[int] = set()
        
        # 检查是否有足够的题目
        total_needed = num_questions * papers_count if no_duplicate else num_questions
        if no_duplicate and len(self.all_questions) < total_needed:
            # 调整试卷数量
            papers_count = max(1, len(self.all_questions) // num_questions)
        
        category_settings = self.settings.generation.category
        
        for _ in range(papers_count):
            # 选择题目
            exclude_ids = used_question_ids if no_duplicate else None
            selected = self.select_random_questions(
                num_questions,
                category_settings,
                exclude_ids
            )
            
            if len(selected) < num_questions:
                break  # 题目不足，停止生成
            
            papers.append(selected)
            
            # 记录已使用的题目
            if no_duplicate:
                for q in selected:
                    used_question_ids.add(id(q))
        
        return papers
    
    def get_statistics(self) -> Dict[str, any]:
        """
        获取当前题库统计信息
        
        Returns:
            统计信息字典
        """
        category_stats = {}
        for category, questions in self.questions_by_category.items():
            category_stats[category] = len(questions)
        
        return {
            'total': len(self.all_questions),
            'categories': category_stats,
            'csv_files': len(self.csv_files),
            'selected_csv': sum(
                1 for selected in self.settings.csv_files_status.values()
                if selected
            )
        }
    
    def get_categories(self) -> List[str]:
        """获取所有分类标签"""
        return list(self.questions_by_category.keys())
