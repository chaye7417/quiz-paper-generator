#!/usr/bin/env python3
"""
通用选择题生成器 - 程序入口

启动 GUI 应用程序。

功能特性：
- 支持任意主题的 CSV 题库
- 自动检测分类（根据目录结构或文件名）
- 支持分类选题和比例配置
- 生成专业排版的 LaTeX/PDF 试卷
- macOS 原生风格界面
"""

import sys
from pathlib import Path


def setup_environment():
    """
    设置运行环境
    
    确保项目根目录在 Python 路径中
    """
    # 获取项目根目录
    project_root = Path(__file__).parent.parent
    
    # 添加到 Python 路径
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))


def main():
    """
    主函数 - 启动应用程序
    """
    # 设置环境
    setup_environment()
    
    # 导入并创建主窗口
    from src.gui.main_window import MainWindow
    
    # 创建并运行应用
    app = MainWindow()
    
    try:
        app.mainloop()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"程序运行出错: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
