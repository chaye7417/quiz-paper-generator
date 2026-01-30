"""
选项卡模块包

包含各功能选项卡：
- basic_tab: 基本设置
- advanced_tab: 高级设置
- display_tab: 显示设置
- layout_tab: 页面设置
- watermark_tab: 水印设置
"""

from .basic_tab import BasicTab
from .advanced_tab import AdvancedTab
from .display_tab import DisplayTab
from .layout_tab import LayoutTab
from .watermark_tab import WatermarkTab

__all__ = [
    'BasicTab',
    'AdvancedTab',
    'DisplayTab',
    'LayoutTab',
    'WatermarkTab'
]

