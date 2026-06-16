"""
测试数据生成脚本
用于生成各种场景的测试数据文件
"""

import pandas as pd
import os
from pathlib import Path


class TestDataGenerator:
    """测试数据生成器"""
    
    def __init__(self, output_dir='tests/test_data'):
        """初始化测试数据生成器"""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_normal_data(self):
        """生成正常场景的测试数据"""
        data = {
            '填报人': ['张三', '李四', '王五', '赵六', '钱七'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05'],
            'G列': [
                '完成项目A的需求分析工作，包括用户调研和竞品分析',
                '完成项目B的代码开发，实现了核心功能模块',
                '完成项目C的测试工作，发现并修复了5个bug',
                '完成项目D的部署工作，成功上线到生产环境',
                '完成项目E的文档编写工作，包括用户手册和开发文档'
            ],
            'H列': [
                '参与项目A的技术评审会议，提出了3个优化建议',
                '参与项目B的代码评审会议，发现了2个潜在问题',
                '参与项目C的需求评审会议，明确了测试范围',
                '参与项目D的部署评审会议，确认了部署方案',
                '参与项目E的文档评审会议，完善了文档结构'
            ],
            'I列': [
                '本周总结：项目A进展顺利，按时完成了需求分析工作',
                '本周心得：代码评审很重要，能够提前发现问题',
                '本周体会：测试工作需要细心，不能遗漏任何细节',
                '本周感想：部署工作需要谨慎，确保万无一失',
                '本周感悟：文档编写是项目成功的重要保障'
            ],
            'J列': [
                '下周计划：继续推进项目A的后续开发工作',
                '下周计划：开始项目C的集成测试工作',
                '下周计划：准备项目D的上线准备工作',
                '下周计划：完善项目E的文档内容',
                '下周计划：参与项目F的需求分析工作'
            ]
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'normal_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成正常场景测试数据：{file_path}")
        return file_path
    
    def generate_short_content_data(self):
        """生成内容较少的测试数据（<50字符）"""
        data = {
            '填报人': ['用户A', '用户B', '用户C'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'G列': ['工作内容', '完成任务', '处理事项'],
            'H列': ['', '', ''],
            'I列': ['', '', ''],
            'J列': ['', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'short_content_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成短内容测试数据：{file_path}")
        return file_path
    
    def generate_no_summary_data(self):
        """生成无总结内容的测试数据"""
        data = {
            '填报人': ['用户D', '用户E', '用户F'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'G列': [
                '完成了项目A的需求分析工作，包括用户调研和竞品分析工作内容',
                '完成了项目B的代码开发工作，实现了核心功能模块的开发',
                '完成了项目C的测试工作，发现并修复了多个bug问题'
            ],
            'H列': ['', '', ''],
            'I列': ['', '', ''],
            'J列': ['', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'no_summary_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成无总结测试数据：{file_path}")
        return file_path
    
    def generate_with_summary_data(self):
        """生成包含总结关键词的测试数据"""
        data = {
            '填报人': ['用户G', '用户H', '用户I'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'G列': [
                '本周工作总结：完成了项目A的需求分析工作',
                '本周工作心得：代码评审很重要，能够提前发现问题',
                '本周工作体会：测试工作需要细心，不能遗漏任何细节'
            ],
            'H列': ['', '', ''],
            'I列': ['', '', ''],
            'J列': ['', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'with_summary_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成包含总结测试数据：{file_path}")
        return file_path
    
    def generate_boundary_data(self):
        """生成边界值测试数据"""
        data = {
            '填报人': ['边界测试1', '边界测试2', '边界测试3', '边界测试4'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04'],
            'G列': [
                'a' * 49,  # 刚好49字符
                'a' * 50,  # 刚好50字符
                'a' * 120,  # 刚好120字符
                'a' * 121   # 刚好121字符
            ],
            'H列': ['', '', '', ''],
            'I列': ['', '', '', ''],
            'J列': ['', '', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'boundary_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成边界值测试数据：{file_path}")
        return file_path
    
    def generate_insufficient_columns_data(self):
        """生成列数不足的测试数据"""
        data = {
            '填报人': ['用户J', '用户K'],
            '填报时间': ['2024-01-01', '2024-01-02']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'insufficient_columns_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成列数不足测试数据：{file_path}")
        return file_path
    
    def generate_empty_data(self):
        """生成空数据测试文件"""
        df = pd.DataFrame()
        file_path = self.output_dir / 'empty_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成空数据测试文件：{file_path}")
        return file_path
    
    def generate_multiple_sheets_data(self):
        """生成多Sheet测试数据"""
        with pd.ExcelWriter(self.output_dir / 'multiple_sheets_data.xlsx') as writer:
            # Sheet1
            df1 = pd.DataFrame({
                '填报人': ['张三', '李四'],
                '填报时间': ['2024-01-01', '2024-01-02'],
                'G列': ['工作内容1', '工作内容2'],
                'H列': ['工作内容3', '工作内容4'],
                'I列': ['工作内容5', '工作内容6'],
                'J列': ['工作内容7', '工作内容8']
            })
            df1.to_excel(writer, sheet_name='Sheet1', index=False)
            
            # Sheet2
            df2 = pd.DataFrame({
                '填报人': ['王五', '赵六'],
                '填报时间': ['2024-01-03', '2024-01-04'],
                'G列': ['工作内容9', '工作内容10'],
                'H列': ['工作内容11', '工作内容12'],
                'I列': ['工作内容13', '工作内容14'],
                'J列': ['工作内容15', '工作内容16']
            })
            df2.to_excel(writer, sheet_name='Sheet2', index=False)
        
        file_path = self.output_dir / 'multiple_sheets_data.xlsx'
        print(f"生成多Sheet测试数据：{file_path}")
        return file_path
    
    def generate_duplicate_data(self):
        """生成重复记录测试数据"""
        data = {
            '填报人': ['张三', '张三', '李四', '李四'],
            '填报时间': ['2024-01-01', '2024-01-01', '2024-01-02', '2024-01-02'],
            'G列': ['短内容', '短内容', '工作内容', '工作内容'],
            'H列': ['', '', '', ''],
            'I列': ['', '', '', ''],
            'J列': ['', '', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'duplicate_data.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成重复记录测试数据：{file_path}")
        return file_path
    
    def generate_weekly_format_source_data(self):
        """生成周报格式化源数据"""
        data = {
            '列1': ['张三', '李四', '王五'],
            '列2': ['部门A', '部门B', '部门C'],
            '列3': ['职位1', '职位2', '职位3'],
            '列4': ['项目A', '项目B', '项目C'],
            '列5': [
                '本周工作完成情况1：完成了需求分析工作',
                '本周工作完成情况2：完成了代码开发工作',
                '本周工作完成情况3：完成了测试工作'
            ],
            '列6': [
                '下周工作计划1：继续推进开发工作',
                '下周工作计划2：开始测试工作',
                '下周工作计划3：准备上线工作'
            ],
            '列7': [
                '需要协调资源1：需要协调开发资源',
                '需要协调资源2：需要协调测试资源',
                '需要协调资源3：需要协调运维资源'
            ]
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'weekly_format_source.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成周报格式化源数据：{file_path}")
        return file_path
    
    def generate_weekly_format_template_data(self):
        """生成周报格式化模板数据"""
        data = {
            '列1': ['张三', '李四', '王五'],
            '列2': ['部门A', '部门B', '部门C'],
            '列3': ['职位1', '职位2', '职位3'],
            '列4': ['', '', ''],
            '列5': ['', '', '']
        }
        
        df = pd.DataFrame(data)
        file_path = self.output_dir / 'weekly_format_template.xlsx'
        df.to_excel(file_path, index=False)
        print(f"生成周报格式化模板数据：{file_path}")
        return file_path
    
    def generate_all(self):
        """生成所有测试数据"""
        print("开始生成所有测试数据...")
        self.generate_normal_data()
        self.generate_short_content_data()
        self.generate_no_summary_data()
        self.generate_with_summary_data()
        self.generate_boundary_data()
        self.generate_insufficient_columns_data()
        self.generate_empty_data()
        self.generate_multiple_sheets_data()
        self.generate_duplicate_data()
        self.generate_weekly_format_source_data()
        self.generate_weekly_format_template_data()
        print(f"所有测试数据已生成到目录：{self.output_dir}")


if __name__ == '__main__':
    generator = TestDataGenerator()
    generator.generate_all()
