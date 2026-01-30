"""
LaTeX 编译器封装模块

提供 LaTeX 文件的编译功能。
"""

import os
import re
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass

from .file_utils import FileUtils


@dataclass
class CompileOptions:
    """编译选项数据类"""
    output_pdf_name: Optional[str] = None
    topic: str = "选择题"
    author: str = "试卷生成器"
    show_topic: bool = True
    show_difficulty: bool = True
    difficulty: int = 2
    custom_date: Optional[str] = None
    theme_color: str = "#4e9b86"
    watermark_enabled: bool = False
    watermark_text: str = "内部资料"
    watermark_color: str = "gray"
    watermark_opacity: float = 0.1
    shuffle_questions: bool = True  # 是否随机打乱选项顺序
    separate_answers: bool = False  # 是否将答案分离到单独的 PDF（答案始终生成）
    answer_template: Optional[str] = None  # 答案模板文件路径


class LaTeXCompiler:
    """LaTeX 编译器类"""
    
    def __init__(self):
        self.original_dir = None
    
    def compile_to_pdf(
        self,
        tex_file_path: Path,
        output_dir: Path,
        options: CompileOptions
    ) -> Optional[str]:
        """
        使用 XeLaTeX 编译 TEX 文件生成 PDF
        
        Args:
            tex_file_path: TeX 模板文件路径
            output_dir: 输出目录
            options: 编译选项
            
        Returns:
            生成的 PDF 文件路径，失败返回 None
        """
        copied_resources = []
        try:
            # 确保输出目录存在
            FileUtils.ensure_directory(output_dir)
            
            # 获取 TeX 文件名和路径
            tex_path = Path(tex_file_path)
            tex_filename = tex_path.name
            
            # 复制模板目录下的资源文件（如底纹 PDF）到输出目录
            copied_resources = self._copy_template_resources(tex_path.parent, output_dir)
            
            # 创建一个临时的修改版 TeX 文件
            temp_tex_path = Path(output_dir) / f"temp_{tex_filename}"
            
            # 读取并修改 TeX 内容
            tex_content = self._read_and_modify_tex(tex_path, output_dir, options)
            
            # 写入修改后的 TeX 文件
            with open(temp_tex_path, 'w', encoding='utf-8') as f:
                f.write(tex_content)
            
            # 保存原始目录并切换到输出目录
            self.original_dir = os.getcwd()
            os.chdir(output_dir)
            
            # 运行 XeLaTeX 编译（两次以确保正确的引用）
            self._run_xelatex(temp_tex_path)
            
            # 生成的单页 PDF 文件路径
            single_page_pdf = Path(output_dir) / f"temp_{tex_path.stem}.pdf"
            
            # 确定最终 PDF 文件名
            final_pdf_file = self._get_final_pdf_path(
                output_dir, options.output_pdf_name, tex_path
            )
            
            # 重命名为最终文件名
            if single_page_pdf.exists():
                FileUtils.rename_file(single_page_pdf, final_pdf_file)
                self._restore_directory()
                # 清理临时复制的资源文件
                self._cleanup_copied_resources(copied_resources)
                return str(final_pdf_file)
            
            self._restore_directory()
            # 清理临时复制的资源文件
            self._cleanup_copied_resources(copied_resources)
            return None
            
        except Exception as e:
            print(f"编译 LaTeX 出错: {e}")
            self._restore_directory()
            # 清理临时复制的资源文件
            self._cleanup_copied_resources(copied_resources)
            return None
    
    def _read_and_modify_tex(
        self,
        tex_path: Path,
        output_dir: Path,
        options: CompileOptions
    ) -> str:
        """读取并修改 TeX 文件内容"""
        with open(tex_path, 'r', encoding='utf-8') as f:
            tex_content = f.read()
        
        # 设置标题
        title = options.output_pdf_name or options.topic
        title_clean = title[:-4] if title.endswith('.pdf') else title
        
        # 修改标题
        tex_content = self._replace_command(
            tex_content, r'\\newcommand{\\mytitle}',
            f'\\\\newcommand{{\\\\mytitle}}{{{title_clean}}}'
        )
        
        # 删除可能存在的条件重定义标题部分
        pattern_redefine = (
            r'\\ifthenelse{\\boolean{showtigan}}'
            r'{\\renewcommand{\\mytitle}{[^}]*}} '
            r'{\\renewcommand{\\mytitle}{[^}]*}}'
        )
        tex_content = re.sub(pattern_redefine, '', tex_content)
        
        # 设置题目主题和作者（使用正则匹配，支持任意默认值）
        tex_content = self._replace_command(
            tex_content, r'\\newcommand{\\mytopic}',
            f'\\\\newcommand{{\\\\mytopic}}{{{options.topic}}}'
        )
        tex_content = self._replace_command(
            tex_content, r'\\newcommand{\\myauthor}',
            f'\\\\newcommand{{\\\\myauthor}}{{{options.author}}}'
        )
        
        # 设置主题颜色
        hex_color = options.theme_color.replace('#', '')
        tex_content = self._replace_command(
            tex_content, r'\\definecolor{mycolor}{HTML}',
            f'\\\\definecolor{{mycolor}}{{HTML}}{{{hex_color}}}'
        )
        
        # 设置水印
        tex_content = self._add_watermark_settings(tex_content, options)
        
        # 如果提供了自定义日期
        if options.custom_date:
            tex_content = tex_content.replace(
                r'\newcommand{\mydate}{\number\year.\number\month.\number\day}',
                f'\\newcommand{{\\mydate}}{{{options.custom_date}}}'
            )
        
        # 设置显示选项和难度
        tex_content = self._add_display_settings(tex_content, options)
        
        # 修改 CSV 文件路径
        csv_rel_path = "temp_随机选择题.csv"
        tex_content = tex_content.replace(
            r'\newcommand{\mycsvfile}{随机选择题.csv}',
            f'\\newcommand{{\\mycsvfile}}{{{csv_rel_path}}}'
        )
        
        return tex_content
    
    def _replace_command(self, content: str, pattern_prefix: str, replacement: str) -> str:
        """替换 LaTeX 命令"""
        pattern = pattern_prefix + r'{[^}]*}'
        if re.search(pattern, content):
            return re.sub(pattern, replacement, content)
        return content
    
    def _add_watermark_settings(self, content: str, options: CompileOptions) -> str:
        """添加水印设置"""
        watermark_text = options.watermark_text.replace('\\', '\\\\')
        watermark_text = watermark_text.replace('{', '\\{').replace('}', '\\}')
        
        if options.watermark_enabled:
            watermark_update = (
                f'\\updateWatermarkSettings{{{watermark_text}}}'
                f'{{{options.watermark_color}}}{{{options.watermark_opacity}}}'
            )
        else:
            watermark_update = '\\updateWatermarkSettings{}{gray}{0.1}'
        
        return content.replace(
            r'% 设置随机数种子',
            f'{watermark_update}\n% 设置随机数种子'
        )
    
    def _add_display_settings(self, content: str, options: CompileOptions) -> str:
        """添加显示设置"""
        show_topic_str = "true" if options.show_topic else "false"
        show_difficulty_str = "true" if options.show_difficulty else "false"
        
        # 答案始终生成，只控制是否在同一个 PDF 中显示
        # 如果分离答案，则题目 PDF 中不显示答案页面
        show_answers_str = "false" if options.separate_answers else "true"
        
        shuffle_str = "true" if options.shuffle_questions else "false"
        
        # 始终写入答案文件（答案必须生成）
        write_answers_str = "true"
        
        update_settings = (
            f'\\updateSettings{{{show_topic_str}}}'
            f'{{{show_difficulty_str}}}{{{show_answers_str}}}'
            f'{{{options.difficulty}}}{{{shuffle_str}}}{{{write_answers_str}}}'
        )
        
        return content.replace(
            r'% 设置随机数种子',
            f'{update_settings}\n% 设置随机数种子'
        )
    
    def _run_xelatex(self, tex_path: Path):
        """运行 XeLaTeX 编译"""
        xelatex_cmd = ['xelatex', '-interaction=nonstopmode', str(tex_path)]
        subprocess.run(xelatex_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(xelatex_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    def _get_final_pdf_path(
        self,
        output_dir: Path,
        output_pdf_name: Optional[str],
        tex_path: Path
    ) -> Path:
        """获取最终 PDF 文件路径"""
        if output_pdf_name and output_pdf_name.strip():
            name = output_pdf_name if output_pdf_name.lower().endswith('.pdf') else f"{output_pdf_name}.pdf"
            return Path(output_dir) / name
        return Path(output_dir) / f"{tex_path.stem}.pdf"
    
    def _restore_directory(self):
        """恢复原始工作目录"""
        if self.original_dir:
            try:
                os.chdir(self.original_dir)
            except Exception:
                pass
    
    def _copy_template_resources(self, template_dir: Path, output_dir: Path) -> list:
        """
        复制模板目录下的资源文件到输出目录
        
        主要用于复制底纹 PDF 等 LaTeX 编译时需要的外部资源文件
        
        Returns:
            复制的文件路径列表（用于后续清理）
        """
        copied_files = []
        
        # 需要复制的资源文件扩展名
        resource_extensions = ['.pdf']
        
        # 排除的文件（临时文件等）
        exclude_prefixes = ['temp_']
        
        for ext in resource_extensions:
            for resource_file in template_dir.glob(f'*{ext}'):
                # 跳过排除的文件
                if any(resource_file.name.startswith(prefix) for prefix in exclude_prefixes):
                    continue
                
                # 目标路径
                target_path = output_dir / resource_file.name
                
                # 如果目标文件不存在，则复制并记录
                if not target_path.exists():
                    FileUtils.copy_file(resource_file, target_path)
                    copied_files.append(target_path)
        
        return copied_files
    
    def _cleanup_copied_resources(self, copied_files: list):
        """清理临时复制的资源文件"""
        for file_path in copied_files:
            FileUtils.safe_delete(file_path)
    
    def compile_answers_pdf(
        self,
        answer_template_path: Path,
        answers_file: Path,
        output_dir: Path,
        options: CompileOptions
    ) -> Optional[str]:
        """
        编译单独的答案 PDF
        
        Args:
            answer_template_path: 答案模板文件路径
            answers_file: 由题目模板生成的 .answers 文件
            output_dir: 输出目录
            options: 编译选项
            
        Returns:
            生成的答案 PDF 文件路径，失败返回 None
        """
        copied_resources = []
        try:
            if not answer_template_path.exists():
                print(f"答案模板不存在: {answer_template_path}")
                return None
            
            if not answers_file.exists():
                print(f"答案文件不存在: {answers_file}")
                return None
            
            # 确保输出目录存在
            FileUtils.ensure_directory(output_dir)
            
            # 复制模板目录下的资源文件（如底纹 PDF）到输出目录
            copied_resources = self._copy_template_resources(answer_template_path.parent, output_dir)
            
            # 读取答案模板
            with open(answer_template_path, 'r', encoding='utf-8') as f:
                tex_content = f.read()
            
            # 设置标题
            title = options.output_pdf_name or options.topic
            title_clean = title[:-4] if title.endswith('.pdf') else title
            
            # 修改模板中的变量
            tex_content = self._replace_command(
                tex_content, r'\\newcommand{\\mytitle}',
                f'\\\\newcommand{{\\\\mytitle}}{{{title_clean}}}'
            )
            tex_content = self._replace_command(
                tex_content, r'\\newcommand{\\myauthor}',
                f'\\\\newcommand{{\\\\myauthor}}{{{options.author}}}'
            )
            
            # 设置答案文件路径
            tex_content = self._replace_command(
                tex_content, r'\\newcommand{\\myanswersfile}',
                f'\\\\newcommand{{\\\\myanswersfile}}{{{answers_file.name}}}'
            )
            
            # 设置主题颜色
            hex_color = options.theme_color.replace('#', '')
            tex_content = self._replace_command(
                tex_content, r'\\definecolor{mycolor}{HTML}',
                f'\\\\definecolor{{mycolor}}{{HTML}}{{{hex_color}}}'
            )
            
            # 设置日期
            if options.custom_date:
                tex_content = tex_content.replace(
                    r'\newcommand{\mydate}{\number\year.\number\month.\number\day}',
                    f'\\newcommand{{\\mydate}}{{{options.custom_date}}}'
                )
            
            # 设置水印
            if options.watermark_enabled:
                watermark_text = options.watermark_text.replace('\\', '\\\\')
                watermark_text = watermark_text.replace('{', '\\{').replace('}', '\\}')
                watermark_update = (
                    f'\\updateWatermarkSettings{{{watermark_text}}}'
                    f'{{{options.watermark_color}}}{{{options.watermark_opacity}}}'
                )
            else:
                watermark_update = '\\updateWatermarkSettings{}{gray}{0.1}'
            
            # 在文档开始前插入水印设置
            tex_content = tex_content.replace(
                r'\begin{document}',
                f'{watermark_update}\n\\begin{{document}}'
            )
            
            # 写入临时 TeX 文件
            temp_tex_path = output_dir / "temp_answers.tex"
            with open(temp_tex_path, 'w', encoding='utf-8') as f:
                f.write(tex_content)
            
            # 保存原始目录并切换到输出目录
            self.original_dir = os.getcwd()
            os.chdir(output_dir)
            
            # 编译
            self._run_xelatex(temp_tex_path)
            
            # 生成的 PDF 文件路径
            temp_pdf = output_dir / "temp_answers.pdf"
            
            # 确定最终文件名
            answer_pdf_name = f"{title_clean}_参考答案.pdf"
            final_pdf = output_dir / answer_pdf_name
            
            if temp_pdf.exists():
                FileUtils.rename_file(temp_pdf, final_pdf)
                self._restore_directory()
                # 清理临时复制的资源文件
                self._cleanup_copied_resources(copied_resources)
                return str(final_pdf)
            
            self._restore_directory()
            # 清理临时复制的资源文件
            self._cleanup_copied_resources(copied_resources)
            return None
            
        except Exception as e:
            print(f"编译答案 PDF 出错: {e}")
            self._restore_directory()
            # 清理临时复制的资源文件
            self._cleanup_copied_resources(copied_resources)
            return None

