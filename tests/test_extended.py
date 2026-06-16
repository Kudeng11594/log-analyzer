"""
log_analyzer 额外测试用例
用于提高代码覆盖率
"""

import pytest
import pandas as pd
import os
import tempfile
import shutil
from flask import Flask
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, analyze_log, allowed_file


class TestAnalyzeLogExtended:
    """扩展的日志分析功能测试"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def test_analyze_log_with_quantitative_keywords(self, tmp_path):
        """测试包含量化关键词的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['工作进度50%，完成率80%'],  # 包含量化关键词
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'quantitative.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 包含量化关键词不应该被归类为type2
        assert len(result['type2']) == 0
    
    def test_analyze_log_with_work_items(self, tmp_path):
        """测试包含工作条目的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['完成3个项目，处理5个任务'],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'work_items.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 包含工作条目不应该被归类为type2
        assert len(result['type2']) == 0
    
    def test_analyze_log_with_summary_and_quantitative(self, tmp_path):
        """测试同时包含总结和量化关键词的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['本周总结：工作进度50%，完成率80%'],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'both_keywords.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 同时包含总结和量化关键词不应该被归类为type2
        assert len(result['type2']) == 0
    
    def test_analyze_log_empty_content(self, tmp_path):
        """测试空内容的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': [''],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'empty_content.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 空内容应该被归类为type1（长度<50）
        assert len(result['type1']) > 0
    
    def test_analyze_log_whitespace_content(self, tmp_path):
        """测试只有空白字符的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['   '],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'whitespace_content.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 只有空白字符应该被归类为type1
        assert len(result['type1']) > 0


class TestFlaskRoutesExtended:
    """扩展的Flask路由功能测试"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def test_analyze_route_with_files(self, client):
        """测试分析路由有文件的情况"""
        # 创建测试文件
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['工作内容'],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = os.path.join(client.application.config['UPLOAD_FOLDER'], 'test.xlsx')
        df.to_excel(file_path, index=False)
        
        response = client.post('/analyze', json={'files': [file_path]})
        assert response.status_code == 200
    
    def test_upload_route_with_multiple_files(self, client):
        """测试上传多个文件的情况"""
        import io
        
        data = {
            'files[]': [
                (io.BytesIO(b'fake xlsx content'), 'test1.xlsx'),
                (io.BytesIO(b'fake xlsx content'), 'test2.xlsx')
            ]
        }
        response = client.post('/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 200
    
    def test_upload_route_with_invalid_file(self, client):
        """测试上传无效文件的情况"""
        import io
        
        data = {
            'files[]': [(io.BytesIO(b'fake content'), 'test.txt')]
        }
        response = client.post('/upload', data=data, content_type='multipart/form-data')
        # 应该忽略无效文件
        assert response.status_code == 200


class TestFormatWeeklyExtended:
    """扩展的周报格式化功能测试"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def create_test_excel(self, data, filename):
        """创建测试用的Excel文件"""
        df = pd.DataFrame(data)
        file_path = os.path.join(tempfile.gettempdir(), filename)
        df.to_excel(file_path, index=False)
        return file_path
    
    def test_format_weekly_with_xlsm_file(self, client):
        """测试.xlsm格式的文件"""
        source_data = {
            '列1': ['张三'],
            '列2': ['内容1'],
            '列3': ['内容3'],
            '列4': ['内容5'],
            '列5': ['本周工作完成情况1'],
            '列6': ['下周工作计划1'],
            '列7': ['需要协调资源1']
        }
        
        template_data = {
            '列1': ['张三'],
            '列2': ['内容1']
        }
        
        source_file = self.create_test_excel(source_data, 'source.xlsm')
        template_file = self.create_test_excel(template_data, 'template.xlsm')
        
        with open(source_file, 'rb') as sf, open(template_file, 'rb') as tf:
            data = {
                'data_file': (sf, 'source.xlsm'),
                'template_file': (tf, 'template.xlsm')
            }
            response = client.post('/format_weekly', data=data, content_type='multipart/form-data')
        
        os.unlink(source_file)
        os.unlink(template_file)
        
        assert response.status_code == 200
    
    def test_format_weekly_with_xls_file(self, client):
        """测试.xls格式的文件"""
        source_data = {
            '列1': ['张三'],
            '列2': ['内容1'],
            '列3': ['内容3'],
            '列4': ['内容5'],
            '列5': ['本周工作完成情况1'],
            '列6': ['下周工作计划1'],
            '列7': ['需要协调资源1']
        }
        
        template_data = {
            '列1': ['张三'],
            '列2': ['内容1']
        }
        
        source_file = self.create_test_excel(source_data, 'source.xls')
        template_file = self.create_test_excel(template_data, 'template.xls')
        
        with open(source_file, 'rb') as sf, open(template_file, 'rb') as tf:
            data = {
                'data_file': (sf, 'source.xls'),
                'template_file': (tf, 'template.xls')
            }
            response = client.post('/format_weekly', data=data, content_type='multipart/form-data')
        
        os.unlink(source_file)
        os.unlink(template_file)
        
        assert response.status_code == 200
    
    def test_format_weekly_with_empty_data_file(self, client):
        """测试空数据文件的情况"""
        source_data = {}
        template_data = {
            '列1': ['张三'],
            '列2': ['内容1']
        }
        
        source_file = self.create_test_excel(source_data, 'source.xlsx')
        template_file = self.create_test_excel(template_data, 'template.xlsx')
        
        with open(source_file, 'rb') as sf, open(template_file, 'rb') as tf:
            data = {
                'data_file': (sf, 'source.xlsx'),
                'template_file': (tf, 'template.xlsx')
            }
            response = client.post('/format_weekly', data=data, content_type='multipart/form-data')
        
        os.unlink(source_file)
        os.unlink(template_file)
        
        # 空数据文件应该返回错误
        assert response.status_code in [400, 500]


class TestEdgeCases:
    """边缘情况测试"""
    
    def test_analyze_log_with_nan_values(self, tmp_path):
        """测试包含NaN值的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户', None],
            '填报时间': ['2024-01-01', None],
            'G列': ['工作内容', None],
            'H列': ['', None],
            'I列': ['', None],
            'J列': ['', None]
        })
        
        file_path = tmp_path / 'nan_values.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 应该正确处理NaN值
        assert 'type1' in result
        assert 'type2' in result
    
    def test_analyze_log_with_special_characters(self, tmp_path):
        """测试包含特殊字符的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户@#$%'],
            '填报时间': ['2024-01-01'],
            'G列': ['工作内容!@#$%^&*()'],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'special_chars.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 应该正确处理特殊字符
        assert 'type1' in result
        assert 'type2' in result
    
    def test_analyze_log_with_very_long_content(self, tmp_path):
        """测试非常长内容的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['工作内容' * 1000],  # 非常长的内容
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'very_long_content.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 应该正确处理非常长的内容
        assert 'type1' in result
        assert 'type2' in result


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=app', '--cov-report=html', '--cov-report=term'])
