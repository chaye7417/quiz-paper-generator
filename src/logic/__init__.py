"""
业务逻辑模块包

包含核心业务处理逻辑：
- settings: 应用设置管理
- question_manager: 题目管理和选题逻辑
- pdf_generator: PDF 生成控制器
"""

from .settings import AppSettings, GenerationSettings
from .question_manager import QuestionManager
from .pdf_generator import PDFGenerator

__all__ = ['AppSettings', 'GenerationSettings', 'QuestionManager', 'PDFGenerator']

