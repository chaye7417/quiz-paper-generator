"""
文件和目录操作工具模块

提供文件扫描、清理等通用功能。
"""

import os
import sys
import shutil
from pathlib import Path
from typing import List, Optional


def get_resource_path(relative_path: str) -> Path:
    """
    获取资源文件的绝对路径
    
    在开发模式下返回项目目录中的路径
    在打包模式下返回应用包内的路径
    
    Args:
        relative_path: 相对于项目根目录的路径
        
    Returns:
        资源文件的绝对路径
    """
    if getattr(sys, 'frozen', False):
        # PyInstaller 打包后的路径
        base_path = Path(sys._MEIPASS)
    else:
        # 开发模式：从 src/utils/file_utils.py 向上两级到项目根目录
        base_path = Path(__file__).parent.parent.parent
    
    return base_path / relative_path


def get_app_data_dir() -> Path:
    """
    获取应用数据目录（用于存放用户数据）
    
    Returns:
        应用数据目录路径
    """
    if sys.platform == 'darwin':
        # macOS: ~/Library/Application Support/选择题生成器
        app_data = Path.home() / 'Library' / 'Application Support' / '选择题生成器'
    elif sys.platform == 'win32':
        # Windows: %APPDATA%/选择题生成器
        app_data = Path(os.environ.get('APPDATA', '')) / '选择题生成器'
    else:
        # Linux: ~/.config/选择题生成器
        app_data = Path.home() / '.config' / '选择题生成器'
    
    app_data.mkdir(parents=True, exist_ok=True)
    return app_data


class FileUtils:
    """文件操作工具类"""
    
    @staticmethod
    def get_all_csv_files(base_dir: Path) -> List[Path]:
        """
        递归获取指定目录及其子目录下所有 CSV 文件
        
        Args:
            base_dir: 基础目录路径
            
        Returns:
            CSV 文件路径列表
        """
        csv_files = []
        base_path = Path(base_dir)
        
        if base_path.exists() and base_path.is_dir():
            # 递归查找所有 CSV 文件
            for file in base_path.glob("**/*.csv"):
                csv_files.append(file)
        
        return csv_files
    
    @staticmethod
    def clean_temp_files(output_dir: Path, extensions: Optional[List[str]] = None):
        """
        清理生成的临时文件
        
        Args:
            output_dir: 输出目录
            extensions: 要清理的文件扩展名列表，默认为 LaTeX 临时文件
        """
        if extensions is None:
            extensions = ['.aux', '.log', '.out', '.toc']
        
        # 清理所有临时文件
        for ext in extensions:
            for temp_file in Path(output_dir).glob(f"*{ext}"):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass
        
        # 清理临时 TeX 文件
        for temp_file in Path(output_dir).glob("temp_*.tex"):
            try:
                os.remove(temp_file)
            except Exception:
                pass
    
    @staticmethod
    def clean_directory(directory: Path, pattern: str = "*"):
        """
        清理目录中匹配模式的所有文件
        
        Args:
            directory: 目录路径
            pattern: 文件匹配模式
        """
        if directory.exists() and directory.is_dir():
            for file in directory.glob(pattern):
                if file.is_file():
                    try:
                        file.unlink()
                    except Exception as e:
                        print(f"删除文件失败: {e}")
    
    @staticmethod
    def ensure_directory(directory: Path):
        """
        确保目录存在，如果不存在则创建
        
        Args:
            directory: 目录路径
        """
        directory.mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def copy_file(src: Path, dst: Path) -> bool:
        """
        复制文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            
        Returns:
            是否复制成功
        """
        try:
            if dst.exists():
                dst.unlink()
            shutil.copy2(src, dst)
            return True
        except Exception as e:
            print(f"复制文件失败: {e}")
            return False
    
    @staticmethod
    def safe_delete(file_path: Path) -> bool:
        """
        安全删除文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        try:
            if file_path.exists():
                file_path.unlink()
            return True
        except Exception as e:
            print(f"删除文件失败: {e}")
            return False
    
    @staticmethod
    def rename_file(src: Path, dst: Path) -> bool:
        """
        重命名文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            
        Returns:
            是否重命名成功
        """
        try:
            if dst.exists():
                dst.unlink()
            os.rename(src, dst)
            return True
        except Exception as e:
            print(f"重命名文件失败: {e}")
            return False

