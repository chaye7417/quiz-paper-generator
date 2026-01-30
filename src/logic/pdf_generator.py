"""
PDF 生成控制器模块

协调题目管理器和 LaTeX 编译器，完成 PDF 文件的生成流程。
支持单份试卷、多份试卷和单个 CSV 文件生成 PDF 三种模式。
通用型设计，支持任意主题的选择题生成。
"""

from pathlib import Path
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field

from ..utils.csv_handler import CSVHandler
from ..utils.file_utils import FileUtils
from ..utils.latex_compiler import LaTeXCompiler, CompileOptions
from .settings import AppSettings
from .question_manager import QuestionManager


@dataclass
class GenerationResult:
    """
    生成结果数据类
    
    支持动态分类统计。
    """
    success: bool
    pdf_files: List[str]
    message: str
    total_questions: int = 0
    category_stats: Dict[str, int] = field(default_factory=dict)


class PDFGenerator:
    """
    PDF 生成控制器
    
    负责协调整个 PDF 生成流程，包括：
    - 题目选择和 CSV 生成
    - LaTeX 编译
    - 临时文件清理
    - 进度回调通知
    """
    
    def __init__(self, settings: AppSettings, question_manager: QuestionManager):
        """
        初始化 PDF 生成控制器
        
        Args:
            settings: 应用设置
            question_manager: 题目管理器
        """
        self.settings = settings
        self.question_manager = question_manager
        self.compiler = LaTeXCompiler()
        
        # 进度和日志回调
        self.progress_callback: Optional[Callable[[float, str], None]] = None
        self.log_callback: Optional[Callable[[str], None]] = None
    
    def set_callbacks(
        self,
        progress_callback: Callable[[float, str], None] = None,
        log_callback: Callable[[str], None] = None
    ):
        """
        设置回调函数
        
        Args:
            progress_callback: 进度回调 (progress: 0-100, status: str)
            log_callback: 日志回调 (message: str)
        """
        self.progress_callback = progress_callback
        self.log_callback = log_callback
    
    def _update_progress(self, value: float, status: str):
        """更新进度"""
        if self.progress_callback:
            self.progress_callback(value, status)
    
    def _log(self, message: str):
        """记录日志"""
        if self.log_callback:
            self.log_callback(message)
        print(message)  # 同时打印到控制台
    
    def _get_compile_options(self, pdf_name: str = None) -> CompileOptions:
        """获取编译选项"""
        gen = self.settings.generation
        theme_color = gen.theme.get_current_color()
        
        return CompileOptions(
            output_pdf_name=pdf_name or gen.pdf_name,
            topic=gen.topic,
            author=gen.author,
            show_topic=gen.display.show_topic,
            show_difficulty=gen.display.show_difficulty,
            difficulty=gen.display.difficulty,
            custom_date=gen.layout.get_date_string(),
            theme_color=theme_color,
            watermark_enabled=gen.watermark.enabled,
            watermark_text=gen.watermark.text,
            watermark_color=gen.watermark.color,
            watermark_opacity=gen.watermark.opacity,
            shuffle_questions=gen.display.shuffle_questions,
            separate_answers=gen.display.separate_answers,
            answer_template=str(self.settings.answer_template) if gen.display.separate_answers else None
        )
    
    def _format_category_stats(self, stats: Dict[str, int]) -> str:
        """格式化分类统计为字符串"""
        if not stats:
            return ""
        parts = [f"{cat}: {count}" for cat, count in stats.items()]
        return ", ".join(parts)
    
    def generate(self, topic_filter: str = "") -> GenerationResult:
        """
        主生成方法，根据设置决定生成模式
        
        Args:
            topic_filter: 主题过滤关键词
            
        Returns:
            生成结果
        """
        gen = self.settings.generation
        
        # 验证设置
        valid, error = self.settings.validate()
        if not valid:
            return GenerationResult(False, [], error)
        
        # 根据模式选择生成方法
        if gen.individual_csv_pdf:
            return self._generate_from_individual_csv()
        elif gen.multi_paper.enabled:
            return self._generate_multiple_papers(topic_filter)
        else:
            return self._generate_single_paper(topic_filter)
    
    def generate_from_csv(self, csv_file: Path, output_dir: Optional[Path] = None) -> GenerationResult:
        """
        从单个 CSV 文件直接生成 PDF（核心功能）
        
        这是最基本的功能：用户选择一个 CSV 文件，直接转换为 PDF。
        
        Args:
            csv_file: CSV 文件路径
            output_dir: 输出目录（可选，默认与 CSV 文件同目录）
            
        Returns:
            生成结果
        """
        gen = self.settings.generation
        
        # 验证 CSV 文件
        if not csv_file.exists():
            return GenerationResult(False, [], f"CSV 文件不存在: {csv_file}")
        
        # 验证模板文件
        if not self.settings.template_file.exists():
            return GenerationResult(False, [], "LaTeX 模板文件不存在")
        
        # 验证答案模板（如果启用答案分离）
        if gen.display.separate_answers and not self.settings.answer_template.exists():
            return GenerationResult(False, [], "答案模板文件不存在")
        
        self._update_progress(10, "准备文件...")
        self._log(f"处理 CSV 文件: {csv_file.name}")
        
        # 输出目录（如果未指定，则与 CSV 文件同目录）
        if output_dir is None:
            output_dir = csv_file.parent
        
        # 确保输出目录存在
        FileUtils.ensure_directory(output_dir)
        self._log(f"输出目录: {output_dir}")
        
        # 复制 CSV 到临时位置
        temp_csv = output_dir / "temp_随机选择题.csv"
        
        self._update_progress(20, "复制 CSV 文件...")
        FileUtils.copy_file(csv_file, temp_csv)
        
        # 确定 PDF 文件名
        pdf_name = gen.pdf_name if gen.pdf_name else csv_file.stem
        if not pdf_name.endswith('.pdf'):
            pdf_name = f"{pdf_name}.pdf"
        
        self._log(f"输出文件名: {pdf_name}")
        
        # 记录选项设置
        if not gen.display.shuffle_questions:
            self._log("选项顺序: 固定顺序")
        else:
            self._log("选项顺序: 随机打乱")
        
        if gen.display.separate_answers:
            self._log("答案模式: 分离到单独 PDF")
        
        # 编译 PDF
        self._update_progress(40, "编译 LaTeX...")
        self._log("正在生成题目 PDF 文件...")
        
        options = self._get_compile_options(pdf_name)
        
        # 如果使用随机颜色
        if gen.theme.use_random_color:
            options.theme_color = gen.theme.get_random_color()
            self._log(f"使用主题颜色: {options.theme_color}")
        
        pdf_file = self.compiler.compile_to_pdf(
            self.settings.template_file,
            output_dir,
            options
        )
        
        if not pdf_file:
            # 清理临时文件
            FileUtils.safe_delete(temp_csv)
            return GenerationResult(False, [], "PDF 生成失败，请检查 LaTeX 模板和系统环境")
        
        generated_pdfs = [pdf_file]
        
        # 如果需要生成单独的答案 PDF
        if gen.display.separate_answers:
            self._update_progress(70, "生成答案 PDF...")
            self._log("正在生成答案 PDF 文件...")
            self._log(f"答案分离已启用: {gen.display.separate_answers}")
            self._log(f"答案模板路径: {self.settings.answer_template}")
            self._log(f"答案模板存在: {self.settings.answer_template.exists()}")
            
            # 答案文件由题目模板生成，文件名基于模板名
            template_stem = self.settings.template_file.stem
            answers_file = output_dir / f"temp_{template_stem}.answers"
            
            self._log(f"预期答案文件: {answers_file}")
            self._log(f"答案文件存在: {answers_file.exists()}")
            
            # 列出目录中的所有 .answers 文件
            all_answers = list(output_dir.glob("*.answers"))
            self._log(f"目录中的答案文件: {all_answers}")
            
            if not answers_file.exists() and all_answers:
                # 使用找到的第一个 .answers 文件
                answers_file = all_answers[0]
                self._log(f"使用找到的答案文件: {answers_file}")
            
            if answers_file.exists():
                answer_pdf = self.compiler.compile_answers_pdf(
                    self.settings.answer_template,
                    answers_file,
                    output_dir,
                    options
                )
                
                if answer_pdf:
                    generated_pdfs.append(answer_pdf)
                    self._log(f"已成功生成答案 PDF 文件: {answer_pdf}")
                else:
                    self._log("警告: 答案 PDF 编译失败")
            else:
                self._log("警告: 找不到答案文件，无法生成答案 PDF")
        else:
            self._log(f"答案分离未启用: {gen.display.separate_answers}")
        
        # 清理临时文件
        self._update_progress(90, "清理临时文件...")
        FileUtils.clean_temp_files(output_dir)
        
        if not gen.keep_csv:
            FileUtils.safe_delete(temp_csv)
        
        self._clean_extra_files(output_dir)
        
        self._update_progress(100, "生成完成")
        self._log(f"已成功生成 PDF 文件: {pdf_file}")
        
        result_message = f"成功生成: {Path(pdf_file).name}"
        if len(generated_pdfs) > 1:
            result_message = f"成功生成 {len(generated_pdfs)} 个 PDF 文件"
        
        return GenerationResult(
            True, generated_pdfs, result_message
        )
    
    def _generate_single_paper(self, topic_filter: str) -> GenerationResult:
        """生成单份试卷"""
        self._update_progress(10, "扫描题库文件...")
        self._log(f"扫描题库目录: {self.settings.question_dir}")
        
        # 扫描和加载题目
        csv_files, file_stats = self.question_manager.scan_question_bank(topic_filter)
        
        if not csv_files:
            return GenerationResult(False, [], "未找到符合条件的 CSV 文件")
        
        self._update_progress(20, f"加载 {len(csv_files)} 个题库文件...")
        total, category_stats = self.question_manager.load_questions(topic_filter)
        
        stats_str = self._format_category_stats(category_stats)
        self._log(f"共加载 {total} 个题目" + (f" ({stats_str})" if stats_str else ""))
        
        if total == 0:
            return GenerationResult(False, [], "未读取到任何题目")
        
        # 随机选择题目
        self._update_progress(40, "随机选择题目...")
        gen = self.settings.generation
        
        if gen.category.enabled and len(category_stats) > 1:
            categories = list(category_stats.keys())
            ratio = gen.category.first_category_ratio * 100
            self._log(f"使用分类选题: {categories[0]} 比例 {ratio:.0f}%")
        
        selected = self.question_manager.select_random_questions(gen.num_questions)
        
        # 统计选中题目的分类
        selected_stats: Dict[str, int] = {}
        for q in selected:
            cat = q.get('题源', '默认')
            selected_stats[cat] = selected_stats.get(cat, 0) + 1
        
        selected_str = self._format_category_stats(selected_stats)
        self._log(f"随机选择了 {len(selected)} 道题目" + (f" ({selected_str})" if selected_str else ""))
        
        # 写入临时 CSV 文件
        self._update_progress(50, "生成 CSV 文件...")
        output_dir = self.settings.output_file.parent
        temp_csv = output_dir / "temp_随机选择题.csv"
        
        if not CSVHandler.write_questions(selected, temp_csv):
            return GenerationResult(False, [], "写入临时 CSV 文件失败")
        
        # 编译 PDF
        self._update_progress(60, "编译 PDF 文件...")
        self._log("正在生成 PDF 文件...")
        
        options = self._get_compile_options()
        pdf_file = self.compiler.compile_to_pdf(
            self.settings.template_file,
            output_dir,
            options
        )
        
        if not pdf_file:
            return GenerationResult(False, [], "PDF 生成失败，请检查 LaTeX 模板和系统环境")
        
        generated_pdfs = [pdf_file]
        
        # 如果需要生成单独的答案 PDF
        if gen.display.separate_answers:
            self._update_progress(80, "生成答案 PDF...")
            self._log("正在生成答案 PDF 文件...")
            
            template_stem = self.settings.template_file.stem
            answers_file = output_dir / f"temp_{template_stem}.answers"
            
            if not answers_file.exists():
                all_answers = list(output_dir.glob("*.answers"))
                if all_answers:
                    answers_file = all_answers[0]
            
            if answers_file.exists():
                answer_pdf = self.compiler.compile_answers_pdf(
                    self.settings.answer_template,
                    answers_file,
                    output_dir,
                    options
                )
                
                if answer_pdf:
                    generated_pdfs.append(answer_pdf)
                    self._log(f"已成功生成答案 PDF 文件: {answer_pdf}")
                else:
                    self._log("警告: 答案 PDF 编译失败")
            else:
                self._log("警告: 找不到答案文件，无法生成答案 PDF")
        
        # 清理临时文件
        self._update_progress(90, "清理临时文件...")
        FileUtils.clean_temp_files(output_dir)
        
        if not gen.keep_csv:
            FileUtils.safe_delete(temp_csv)
        
        self._clean_extra_files(output_dir)
        
        self._update_progress(100, "生成完成")
        self._log(f"已成功生成 PDF 文件: {pdf_file}")
        
        result_message = f"成功生成: {Path(pdf_file).name}"
        if len(generated_pdfs) > 1:
            result_message = f"成功生成 {len(generated_pdfs)} 个 PDF 文件"
        
        return GenerationResult(
            True, generated_pdfs, result_message,
            len(selected), selected_stats
        )
    
    def _generate_multiple_papers(self, topic_filter: str) -> GenerationResult:
        """生成多份试卷"""
        gen = self.settings.generation
        multi = gen.multi_paper
        
        self._update_progress(10, "扫描题库文件...")
        self._log(f"开始生成 {multi.count} 份{'不重复' if multi.no_duplicate else ''}试卷...")
        self._log(f"每份试卷题目数: {gen.num_questions}")
        
        # 扫描和加载题目
        csv_files, _ = self.question_manager.scan_question_bank(topic_filter)
        if not csv_files:
            return GenerationResult(False, [], "未找到符合条件的 CSV 文件")
        
        self._log(f"找到 {len(csv_files)} 个 CSV 文件")
        
        self._update_progress(20, "加载题目...")
        total, category_stats = self.question_manager.load_questions(topic_filter)
        
        self._log(f"共加载 {total} 道题目")
        
        if total == 0:
            return GenerationResult(False, [], "未读取到任何题目，请检查 CSV 文件选择")
        
        # 检查题目数量是否足够
        total_needed = gen.num_questions * multi.count if multi.no_duplicate else gen.num_questions
        if total < gen.num_questions:
            return GenerationResult(
                False, [], 
                f"题目不足：需要至少 {gen.num_questions} 道题，但只有 {total} 道题"
            )
        
        if multi.no_duplicate and total < total_needed:
            max_papers = total // gen.num_questions
            self._log(f"警告：题目不足以生成 {multi.count} 份不重复试卷，将生成 {max_papers} 份")
        
        # 生成多份试卷的题目
        self._update_progress(30, "生成多份试卷...")
        papers = self.question_manager.generate_multiple_papers(
            gen.num_questions, multi.count, multi.no_duplicate
        )
        
        if not papers:
            return GenerationResult(
                False, [], 
                f"无法生成试卷：需要 {gen.num_questions} 道题，但可用题目为 {total} 道"
            )
        
        self._log(f"已生成 {len(papers)} 份试卷的题目")
        
        # 创建临时目录
        output_dir = self.settings.output_file.parent
        duofen_dir = output_dir / "duofen"
        FileUtils.ensure_directory(duofen_dir)
        FileUtils.clean_directory(duofen_dir, "*.csv")
        
        # 为每份试卷生成 CSV 和 PDF
        generated_pdfs = []
        temp_csv = output_dir / "temp_随机选择题.csv"
        
        for i, paper in enumerate(papers):
            progress = 30 + (i / len(papers)) * 60
            self._update_progress(progress, f"处理第 {i+1} 份试卷...")
            self._log(f"处理第 {i+1} 份试卷...")
            
            # 写入 CSV
            paper_csv = duofen_dir / f"试卷_{i+1}.csv"
            if not CSVHandler.write_questions(paper, paper_csv):
                continue
            
            # 复制到临时位置
            FileUtils.copy_file(paper_csv, temp_csv)
            
            # 编译 PDF（如果使用随机颜色，每份试卷使用不同颜色）
            options = self._get_compile_options(f"{gen.pdf_name}.pdf")
            if gen.theme.use_random_color:
                options.theme_color = gen.theme.get_random_color()
                self._log(f"为第 {i+1} 份试卷使用颜色: {options.theme_color}")
            
            pdf_file = self.compiler.compile_to_pdf(
                self.settings.template_file,
                output_dir,
                options
            )
            
            if pdf_file:
                # 重命名 PDF 文件
                pdf_path = Path(pdf_file)
                new_name = f"{gen.pdf_name}_{i+1}.pdf"
                new_path = pdf_path.parent / new_name
                
                if FileUtils.rename_file(pdf_path, new_path):
                    generated_pdfs.append(str(new_path))
                    self._log(f"成功生成第 {i+1} 份试卷: {new_path}")
                
                # 如果需要生成单独的答案 PDF
                if gen.display.separate_answers:
                    template_stem = self.settings.template_file.stem
                    answers_file = output_dir / f"temp_{template_stem}.answers"
                    
                    # 查找答案文件
                    if not answers_file.exists():
                        all_answers = list(output_dir.glob("*.answers"))
                        if all_answers:
                            answers_file = all_answers[0]
                    
                    if answers_file.exists():
                        answer_pdf = self.compiler.compile_answers_pdf(
                            self.settings.answer_template,
                            answers_file,
                            output_dir,
                            options
                        )
                        
                        if answer_pdf:
                            # 重命名答案 PDF
                            answer_pdf_path = Path(answer_pdf)
                            answer_new_name = f"{gen.pdf_name}_{i+1}_答案.pdf"
                            answer_new_path = answer_pdf_path.parent / answer_new_name
                            
                            if FileUtils.rename_file(answer_pdf_path, answer_new_path):
                                generated_pdfs.append(str(answer_new_path))
                                self._log(f"成功生成第 {i+1} 份答案: {answer_new_path}")
            
            # 清理临时文件
            FileUtils.clean_temp_files(output_dir)
            if not gen.keep_csv:
                FileUtils.safe_delete(temp_csv)
        
        # 清理 duofen 目录
        FileUtils.clean_directory(duofen_dir)
        self._clean_extra_files(output_dir)
        
        self._update_progress(100, f"生成完成，成功生成 {len(generated_pdfs)} 份试卷")
        
        return GenerationResult(
            len(generated_pdfs) > 0,
            generated_pdfs,
            f"成功生成 {len(generated_pdfs)} 份试卷",
            total, category_stats
        )
    
    def _generate_from_individual_csv(self) -> GenerationResult:
        """为每个选中的 CSV 文件单独生成 PDF"""
        gen = self.settings.generation
        output_dir = self.settings.output_file.parent
        temp_csv = output_dir / "temp_随机选择题.csv"
        
        # 获取选中的 CSV 文件
        selected_files = [
            Path(path) for path, selected
            in self.settings.csv_files_status.items()
            if selected
        ]
        
        if not selected_files:
            return GenerationResult(False, [], "未选择任何 CSV 文件")
        
        self._log(f"开始为 {len(selected_files)} 个 CSV 文件生成 PDF...")
        
        generated_pdfs = []
        
        for i, csv_file in enumerate(selected_files):
            progress = 10 + (i / len(selected_files)) * 80
            self._update_progress(progress, f"处理 {csv_file.name}...")
            self._log(f"处理: {csv_file.name}")
            
            # 复制 CSV 到临时位置
            FileUtils.copy_file(csv_file, temp_csv)
            
            # 确定 PDF 文件名
            pdf_name = f"{csv_file.stem}.pdf"
            
            # 编译 PDF
            options = self._get_compile_options(pdf_name)
            if gen.theme.use_random_color:
                options.theme_color = gen.theme.get_random_color()
                self._log(f"使用随机颜色: {options.theme_color}")
            
            pdf_file = self.compiler.compile_to_pdf(
                self.settings.template_file,
                output_dir,
                options
            )
            
            if pdf_file:
                generated_pdfs.append(pdf_file)
                self._log(f"成功生成: {pdf_file}")
                
                # 如果需要生成单独的答案 PDF
                if gen.display.separate_answers:
                    template_stem = self.settings.template_file.stem
                    answers_file = output_dir / f"temp_{template_stem}.answers"
                    
                    if not answers_file.exists():
                        all_answers = list(output_dir.glob("*.answers"))
                        if all_answers:
                            answers_file = all_answers[0]
                    
                    if answers_file.exists():
                        answer_pdf = self.compiler.compile_answers_pdf(
                            self.settings.answer_template,
                            answers_file,
                            output_dir,
                            options
                        )
                        
                        if answer_pdf:
                            # 重命名答案 PDF
                            answer_pdf_path = Path(answer_pdf)
                            answer_new_name = f"{csv_file.stem}_答案.pdf"
                            answer_new_path = answer_pdf_path.parent / answer_new_name
                            
                            if FileUtils.rename_file(answer_pdf_path, answer_new_path):
                                generated_pdfs.append(str(answer_new_path))
                                self._log(f"成功生成答案: {answer_new_path}")
            else:
                self._log(f"生成失败: {pdf_name}")
            
            # 清理临时文件
            FileUtils.clean_temp_files(output_dir)
            if not gen.keep_csv:
                FileUtils.safe_delete(temp_csv)
        
        self._clean_extra_files(output_dir)
        self._update_progress(100, f"完成，成功生成 {len(generated_pdfs)} 个 PDF")
        
        return GenerationResult(
            len(generated_pdfs) > 0,
            generated_pdfs,
            f"成功生成 {len(generated_pdfs)} 个 PDF 文件"
        )
    
    def _clean_extra_files(self, output_dir: Path):
        """清理额外的临时文件"""
        # 清理 .answers 文件
        FileUtils.clean_directory(output_dir, "*.answers")
        
        # 清理 duofen 目录
        duofen_dir = output_dir / "duofen"
        if duofen_dir.exists():
            FileUtils.clean_directory(duofen_dir)
