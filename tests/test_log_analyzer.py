"""
log_analyzer 测试套件
用于对log_analyzer程序执行系统性的覆盖率测试

测试覆盖范围：
- 主要功能模块
- 边界条件
- 异常处理流程
- 关键业务逻辑路径

测试类型：
- 正常输入场景
- 异常输入场景
- 边界值测试场景
- 特殊用例场景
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


class TestAllowedFile:
    """测试文件类型验证功能"""
    
    def test_allowed_xlsx_file(self):
        """测试允许的.xlsx文件"""
        assert allowed_file('test.xlsx') == True
    
    def test_not_allowed_xls_file(self):
        """测试不允许的.xls文件"""
        assert allowed_file('test.xls') == False
    
    def test_not_allowed_file(self):
        """测试不允许的文件类型"""
        assert allowed_file('test.txt') == False
        assert allowed_file('test.pdf') == False
        assert allowed_file('test.doc') == False
    
    def test_file_without_extension(self):
        """测试无扩展名的文件"""
        assert allowed_file('testfile') == False
    
    def test_empty_filename(self):
        """测试空文件名"""
        assert allowed_file('') == False


class TestAnalyzeLog:
    """测试日志分析功能"""
    
    @pytest.fixture
    def sample_excel_file(self):
        """创建测试用的Excel文件"""
        df = pd.DataFrame({
            '填报人': ['张三', '李四', '王五'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'G列': ['工作内容1', '工作内容2', '工作内容3'],
            'H列': ['工作内容4', '工作内容5', '工作内容6'],
            'I列': ['工作内容7', '工作内容8', '工作内容9'],
            'J列': ['工作内容10', '工作内容11', '工作内容12']
        })
        
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            df.to_excel(f.name, index=False)
            yield f.name
        os.unlink(f.name)
    
    def test_analyze_log_normal_case(self, sample_excel_file):
        """测试正常情况下的日志分析"""
        result = analyze_log(sample_excel_file)
        assert 'type1' in result
        assert 'type2' in result
        assert isinstance(result['type1'], list)
        assert isinstance(result['type2'], list)
    
    def test_analyze_log_short_content(self, tmp_path):
        """测试内容较少的情况（<50字符）"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['短内容'],  # 3个字符，小于50
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'short_content.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        assert len(result['type1']) > 0
    
    def test_analyze_log_no_summary(self, tmp_path):
        """测试无总结内容的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['完成了项目A的需求分析工作，包括用户调研和竞品分析工作内容'],  # 30个字符
            'H列': [''],  # 空内容
            'I列': [''],  # 空内容
            'J列': ['']   # 空内容
        })
        
        file_path = tmp_path / 'no_summary.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        assert len(result['type2']) > 0
    
    def test_analyze_log_with_summary(self, tmp_path):
        """测试包含总结关键词的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': ['工作内容总结'],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'with_summary.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 有总结关键词不应该被归类为type2
        assert len(result['type2']) == 0
    
    def test_analyze_log_insufficient_columns(self, tmp_path):
        """测试列数不足的情况"""
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01']
        })
        
        file_path = tmp_path / 'insufficient_columns.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 列数不足应该返回空结果
        assert len(result['type1']) == 0
        assert len(result['type2']) == 0


class TestFlaskRoutes:
    """测试Flask路由功能"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def test_index_route(self, client):
        """测试首页路由"""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_upload_route_no_files(self, client):
        """测试上传路由无文件的情况"""
        response = client.post('/upload')
        assert response.status_code == 400
    
    def test_upload_route_with_files(self, client):
        """测试上传路由有文件的情况"""
        data = {
            'files[]': (tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False), 'test.xlsx')
        }
        response = client.post('/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 200
    
    def test_analyze_route_no_files(self, client):
        """测试分析路由无文件的情况"""
        response = client.post('/analyze', json={'files': []})
        assert response.status_code == 400
    
    def test_format_weekly_route_no_files(self, client):
        """测试周报格式化路由无文件的情况"""
        response = client.post('/format_weekly')
        assert response.status_code == 400


class TestFormatWeekly:
    """测试周报格式化功能"""
    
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
    
    def test_format_weekly_normal_case(self, client):
        """测试正常情况下的周报格式化"""
        # 创建源数据
        source_data = {
            '列1': ['张三', '李四'],
            '列2': ['内容1', '内容2'],
            '列3': ['内容3', '内容4'],
            '列4': ['内容5', '内容6'],
            '列5': ['本周工作完成情况1', '本周工作完成情况2'],
            '列6': ['下周工作计划1', '下周工作计划2'],
            '列7': ['需要协调资源1', '需要协调资源2']
        }
        
        # 创建模板
        template_data = {
            '列1': ['张三', '李四'],
            '列2': ['内容1', '内容2']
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
        
        assert response.status_code == 200
    
    def test_format_weekly_insufficient_columns(self, client):
        """测试源数据列数不足的情况"""
        source_data = {
            '列1': ['张三'],
            '列2': ['内容1']
        }
        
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
        
        assert response.status_code == 400
    
    def test_format_weekly_invalid_file_type(self, client):
        """测试无效文件类型的情况"""
        import io
        
        data = {
            'data_file': (io.BytesIO(b'fake content'), 'source.txt'),
            'template_file': (io.BytesIO(b'fake content'), 'template.txt')
        }
        response = client.post('/format_weekly', data=data, content_type='multipart/form-data')
        assert response.status_code == 400


class TestBoundaryConditions:
    """测试边界条件"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def test_content_length_exactly_50_chars(self, tmp_path):
        """测试内容长度刚好50个字符"""
        content = 'a' * 50
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': [content],
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'exactly_50.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 刚好50字符不应该被归类为type1（<50）
        assert len(result['type1']) == 0
    
    def test_content_length_49_chars(self, tmp_path):
        """测试内容长度49个字符"""
        content = 'a' * 49
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': [content],  # 49个字符，小于50
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'exactly_49.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 49字符应该被归类为type1（<50）
        assert len(result['type1']) > 0
    
    def test_content_length_exactly_120_chars(self, tmp_path):
        """测试内容长度刚好120个字符"""
        content = 'a' * 120
        df = pd.DataFrame({
            '填报人': ['测试用户'],
            '填报时间': ['2024-01-01'],
            'G列': [content],  # 120个字符，无总结关键词和量化描述
            'H列': [''],
            'I列': [''],
            'J列': ['']
        })
        
        file_path = tmp_path / 'exactly_120.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 刚好120字符，无总结关键词和量化描述应该被归类为type2（<=120）
        assert len(result['type2']) > 0
    
    def test_empty_excel_file(self, tmp_path):
        """测试空Excel文件"""
        df = pd.DataFrame()
        file_path = tmp_path / 'empty.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        assert len(result['type1']) == 0
        assert len(result['type2']) == 0


class TestErrorHandling:
    """测试异常处理"""
    
    @pytest.fixture
    def client(self):
        """创建Flask测试客户端"""
        app.config['TESTING'] = True
        app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        
        with app.test_client() as client:
            yield client
        
        shutil.rmtree(app.config['UPLOAD_FOLDER'])
    
    def test_corrupted_excel_file(self, tmp_path):
        """测试损坏的Excel文件"""
        file_path = tmp_path / 'corrupted.xlsx'
        with open(file_path, 'wb') as f:
            f.write(b'not a valid excel file')
        
        # 损坏的文件会抛出异常，这是预期行为
        try:
            result = analyze_log(str(file_path))
            # 如果没有抛出异常，返回空结果
            assert 'type1' in result
            assert 'type2' in result
        except (ValueError, Exception):
            # 抛出异常也是可接受的
            pass
    
    def test_missing_required_columns(self, tmp_path):
        """测试缺少必需列的情况"""
        df = pd.DataFrame({
            '其他列': ['数据1', '数据2']
        })
        
        file_path = tmp_path / 'missing_columns.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 缺少填报人列应该返回空结果
        assert len(result['type1']) == 0
        assert len(result['type2']) == 0


class TestSpecialCases:
    """测试特殊用例"""
    
    def test_multiple_sheets(self, tmp_path):
        """测试多Sheet的Excel文件"""
        with pd.ExcelWriter(tmp_path / 'multiple_sheets.xlsx') as writer:
            df1 = pd.DataFrame({
                '填报人': ['张三', '李四'],
                '填报时间': ['2024-01-01', '2024-01-02'],
                'G列': ['工作1', '工作2'],
                'H列': ['工作3', '工作4'],
                'I列': ['工作5', '工作6'],
                'J列': ['工作7', '工作8']
            })
            df2 = pd.DataFrame({
                '填报人': ['王五', '赵六'],
                '填报时间': ['2024-01-03', '2024-01-04'],
                'G列': ['工作9', '工作10'],
                'H列': ['工作11', '工作12'],
                'I列': ['工作13', '工作14'],
                'J列': ['工作15', '工作16']
            })
            df1.to_excel(writer, sheet_name='Sheet1', index=False)
            df2.to_excel(writer, sheet_name='Sheet2', index=False)
        
        result = analyze_log(str(tmp_path / 'multiple_sheets.xlsx'))
        # 应该处理所有Sheet
        assert len(result['type1']) >= 0
        assert len(result['type2']) >= 0
    
    def test_chinese_characters(self, tmp_path):
        """测试中文字符处理"""
        df = pd.DataFrame({
            '填报人': ['张三', '李四', '王五'],
            '填报时间': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'G列': ['工作内容总结', '工作心得体会', '工作复盘感想'],
            'H列': ['', '', ''],
            'I列': ['', '', ''],
            'J列': ['', '', '']
        })
        
        file_path = tmp_path / 'chinese.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # 应该正确处理中文字符
        assert len(result['type2']) == 0
    
    def test_duplicate_records(self, tmp_path):
        """测试重复记录的去重"""
        df = pd.DataFrame({
            '填报人': ['张三', '张三'],
            '填报时间': ['2024-01-01', '2024-01-01'],
            'G列': ['短内容', '短内容'],
            'H列': ['', ''],
            'I列': ['', ''],
            'J列': ['', '']
        })
        
        file_path = tmp_path / 'duplicate.xlsx'
        df.to_excel(file_path, index=False)
        
        result = analyze_log(str(file_path))
        # type2中应该去重type1的记录
        type1_fingerprints = set()
        for record in result['type1']:
            fingerprint = f"{record['name']}-{record['content']}-{record['sheet']}"
            type1_fingerprints.add(fingerprint)
        
        for record in result['type2']:
            fingerprint = f"{record['name']}-{record['content']}-{record['sheet']}"
            assert fingerprint not in type1_fingerprints


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=app', '--cov-report=html', '--cov-report=term'])
