"""
GUI 模块包

包含所有界面组件：
- main_window: 主窗口
- sidebar: 侧边栏导航
- tabs/: 各功能选项卡
- components/: 可复用的 UI 组件
- styles: 样式定义
"""

from .main_window import MainWindow
from .styles import AppStyles

__all__ = ['MainWindow', 'AppStyles']

