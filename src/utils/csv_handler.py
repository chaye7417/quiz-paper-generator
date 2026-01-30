"""
CSV 文件处理模块

提供 CSV 题库文件的读取和写入功能。
"""

import csv
from pathlib import Path
from typing import List, Dict, Optional


class CSVHandler:
    """CSV 文件处理器"""
    
    # CSV 文件的标准字段名
    FIELD_NAMES = ['题号', '问题', '选项A', '选项B', '选项C', '正确答案']
    
    @staticmethod
    def read_questions(csv_file_path: Path) -> List[Dict]:
        """
        读取 CSV 文件中的题目
        
        Args:
            csv_file_path: CSV 文件路径
            
        Returns:
            题目列表，每个题目是一个字典
        """
        questions = []
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as f:
                # 先读取第一行确定列名
                first_line = f.readline().strip()
                f.seek(0)  # 重置文件指针到开头
                
                # 检查 CSV 格式
                if ',' in first_line and len(first_line.split(',')) >= 2:
                    # 标准 CSV 格式（至少有两列）
                    reader = csv.reader(f)
                    next(reader)  # 跳过表头
                    
                    for row in reader:
                        if len(row) >= 2:  # 至少有题号和问题
                            question = {
                                '题号': row[0],
                                '问题': row[1],
                                '选项A': row[2] if len(row) > 2 else '',
                                '选项B': row[3] if len(row) > 3 else '错误选项1',
                                '选项C': row[4] if len(row) > 4 else '错误选项2',
                                '正确答案': row[5] if len(row) > 5 else 'A'
                            }
                            questions.append(question)
                else:
                    return []
                    
            return questions
        except Exception as e:
            print(f"读取 CSV 文件出错: {e}")
            return []
    
    @staticmethod
    def write_questions(questions: List[Dict], output_file: Path) -> bool:
        """
        将题目写入新的 CSV 文件
        
        Args:
            questions: 题目列表
            output_file: 输出文件路径
            
        Returns:
            是否写入成功
        """
        if not questions:
            return False
        
        try:
            with open(output_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=CSVHandler.FIELD_NAMES)
                writer.writeheader()
                
                for i, q in enumerate(questions, 1):
                    # 创建一个新的问题字典，确保字段统一
                    question = {
                        '题号': i,
                        '问题': q.get('问题', ''),
                        '选项A': q.get('选项A', ''),
                        '选项B': q.get('选项B', '错误选项1'),
                        '选项C': q.get('选项C', '错误选项2'),
                        '正确答案': q.get('正确答案', 'A')
                    }
                    writer.writerow(question)
            return True
        except Exception as e:
            print(f"写入 CSV 文件出错: {e}")
            return False
    
    @staticmethod
    def get_question_count(csv_file_path: Path) -> int:
        """
        获取 CSV 文件中的题目数量
        
        Args:
            csv_file_path: CSV 文件路径
            
        Returns:
            题目数量
        """
        questions = CSVHandler.read_questions(csv_file_path)
        return len(questions)

