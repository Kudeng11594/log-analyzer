from flask import Flask, render_template, request, jsonify, send_from_directory
import pandas as pd
import os
import sys
from werkzeug.utils import secure_filename
import time
import locale

# 设置中文排序
locale.setlocale(locale.LC_COLLATE, 'zh_CN.UTF-8')

# 获取应用基础路径（支持打包后的环境）
def get_base_path():
    """获取应用的基础路径，支持开发环境和PyInstaller打包后的环境"""
    if getattr(sys, 'frozen', False):
        # 如果是打包后的可执行文件
        return os.path.dirname(sys.executable)
    else:
        # 如果是开发环境
        return os.path.dirname(os.path.abspath(__file__))

BASE_PATH = get_base_path()

# 创建Flask应用，明确指定模板和静态文件路径
template_dir = os.path.join(BASE_PATH, 'templates')
static_dir = os.path.join(BASE_PATH, 'static')
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

app.config['UPLOAD_FOLDER'] = os.path.join(BASE_PATH, 'uploads')
app.config['ALLOWED_EXTENSIONS'] = {'xlsx'}

# 创建上传目录
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def allowed_file(filename):
    """
    检查文件是否允许上传
    
    Args:
        filename: 文件名
    
    Returns:
        bool: 是否允许上传
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def analyze_log(file_path):
    """
    分析日志文件，筛选出质量较差的日志
    
    Args:
        file_path: 日志文件路径
    
    Returns:
        dict: 包含两类质量较差日志的结果
    """
    result = {
        'type1': [],  # 当日完成工作内容较少
        'type2': []   # 无当日总结或心得或复盘内容
    }
    
    # 读取Excel文件
    xl = pd.ExcelFile(file_path)
    
    # 遍历所有Sheet页
    for sheet_name in xl.sheet_names:
        df = xl.parse(sheet_name)
        
        # 检查数据列是否足够
        if df.shape[1] < 10:  # 至少需要J列（索引9）
            continue
        
        # 查找"填报人"和"填报时间"列索引
        填报人_col = -1
        填报时间_col = -1
        for i, col_name in enumerate(df.columns):
            col_name_str = str(col_name).strip()
            if col_name_str == "填报人":
                填报人_col = i
            elif col_name_str == "填报时间":
                填报时间_col = i
        
        # 如果找不到必填列，跳过该Sheet
        if 填报人_col == -1:
            continue
        
        # 遍历每行数据
        for index, row in df.iterrows():
            # 跳过空行
            if index > 0 and pd.isna(row.iloc[0]):
                continue
            
            # 获取姓名（从"填报人"列）
            name = row.iloc[填报人_col] if not pd.isna(row.iloc[填报人_col]) else "未知"
            
            # 获取填报时间
            填报时间 = row.iloc[填报时间_col] if 填报时间_col != -1 and not pd.isna(row.iloc[填报时间_col]) else "未知"
            填报时间_str = str(填报时间)
            
            # 分析G列到J列内容
            content_cols = row.iloc[6:10]  # G列到J列（索引6到9）
            
            # 收集所有非空内容
            non_empty_contents = []
            for col in content_cols:
                if not pd.isna(col):
                    content = str(col)
                    if content.strip():
                        non_empty_contents.append(content)
            
            # 计算有效内容长度和工作条目数
            content_length = sum(len(content) for content in non_empty_contents)
            work_items_count = len(non_empty_contents)
            
            # 检查是否有总结、心得或复盘关键词
            has_summary = False
            summary_keywords = ['总结', '反思', '复盘', '体会', '建议', '问题']
            for content in non_empty_contents:
                for keyword in summary_keywords:
                    if keyword in content:
                        has_summary = True
                        break
                if has_summary:
                    break
            
            # 检查是否有量化描述关键词
            has_quantitative = False
            quantitative_keywords = ['工作进度', '工作计划', '完成', '进度', '计划', '目标', '完成率', '百分比', '%', '个', '件', '项', '次']
            for content in non_empty_contents:
                for keyword in quantitative_keywords:
                    if keyword in content:
                        has_quantitative = True
                        break
                if has_quantitative:
                    break
            
            # 类型1：当日完成工作内容较少
            # 判定条件：内容长度小于50字符
            if content_length < 50:
                result['type1'].append({
                    'name': name,
                    'content': '; '.join(non_empty_contents),
                    'sheet': sheet_name,
                    '填报时间': 填报时间_str
                })
            
            # 类型2：无当日总结或心得或复盘内容
            # 判定条件：
            # 1. 没有总结类关键词
            # 2. 没有量化性描述
            # 3. 内容长度不超过120字符
            if not has_summary and not has_quantitative and content_length <= 120:
                result['type2'].append({
                    'name': name,
                    'content': '; '.join(non_empty_contents),
                    'sheet': sheet_name,
                    '填报时间': 填报时间_str
                })
    
    # 对结果进行处理
    
    # 1. 类型1和类型2按姓名降序排序
    result['type1'].sort(key=lambda x: locale.strxfrm(x['name']), reverse=True)
    result['type2'].sort(key=lambda x: locale.strxfrm(x['name']), reverse=True)
    
    # 2. 在类型2中删除类型1中重复的记录
    # 创建类型1的记录指纹集合
    type1_fingerprints = set()
    for record in result['type1']:
        # 使用姓名、内容和Sheet名的组合作为唯一指纹
        fingerprint = f"{record['name']}-{record['content']}-{record['sheet']}"
        type1_fingerprints.add(fingerprint)
    
    # 过滤类型2中的重复记录
    filtered_type2 = []
    for record in result['type2']:
        fingerprint = f"{record['name']}-{record['content']}-{record['sheet']}"
        if fingerprint not in type1_fingerprints:
            filtered_type2.append(record)
    
    result['type2'] = filtered_type2
    
    return result

@app.route('/')
def index():
    """
    首页路由
    """
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """
    文件上传处理路由
    """
    if 'files[]' not in request.files:
        return jsonify({'error': '未选择文件'}), 400
    
    files = request.files.getlist('files[]')
    uploaded_files = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            uploaded_files.append(file_path)
    
    return jsonify({'files': uploaded_files}), 200

@app.route('/analyze', methods=['POST'])
def analyze_files():
    """
    日志分析处理路由
    """
    data = request.get_json()
    file_paths = data.get('files', [])
    
    if not file_paths:
        return jsonify({'error': '未提供文件路径'}), 400
    
    total_result = {
        'type1': [],
        'type2': []
    }
    
    # 分析每个文件
    for file_path in file_paths:
        result = analyze_log(file_path)
        total_result['type1'].extend(result['type1'])
        total_result['type2'].extend(result['type2'])
    
    return jsonify(total_result), 200

@app.route('/format_weekly', methods=['POST'])
def format_weekly():
    """
    周报格式化处理路由
    """
    try:
        # 检查是否有文件上传
        if 'data_file' not in request.files or 'template_file' not in request.files:
            return jsonify({'error': '请上传周报源数据和周报模板文件'}), 400
        
        data_file = request.files['data_file']
        template_file = request.files['template_file']
        
        # 检查文件名是否为空
        if not data_file.filename or not template_file.filename:
            return jsonify({'error': '请选择有效的文件'}), 400
        
        # 检查文件类型 - 支持的格式：.xlsx, .xlsm, .xltx, .xltm, .xls
        allowed_extensions = {'.xlsx', '.xlsm', '.xltx', '.xltm', '.xls'}
        data_ext = os.path.splitext(data_file.filename)[1].lower()
        template_ext = os.path.splitext(template_file.filename)[1].lower()
        
        if data_ext not in allowed_extensions or template_ext not in allowed_extensions:
            return jsonify({'error': '仅支持以下Excel格式：.xlsx, .xlsm, .xltx, .xltm, .xls'}), 400
        
        # 保存上传的文件
        data_file_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(data_file.filename))
        template_file_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(template_file.filename))
        output_file_path = os.path.join(app.config['UPLOAD_FOLDER'], f'格式化周报_{int(time.time())}.xlsx')
        
        data_file.save(data_file_path)
        template_file.save(template_file_path)
        
        # 读取源数据 - 支持.xls, .xlsx等多种格式
        try:
            df_data = pd.read_excel(data_file_path)
        except Exception as e:
            return jsonify({'error': f'源数据文件格式错误：{str(e)}。请确保文件是有效的Excel文件'}), 400
        
        # 处理模板文件 - 支持多种Excel格式
        from openpyxl import load_workbook
        from openpyxl.utils.exceptions import InvalidFileException
        
        # 通用Excel文件验证函数
        def is_valid_excel(file_path):
            """验证文件是否为有效的Excel文件"""
            try:
                # 先尝试用pandas读取，支持多种格式
                pd.read_excel(file_path, nrows=1)
                return True
            except Exception:
                return False
        
        # 验证模板文件是否为有效的Excel文件
        if not is_valid_excel(template_file_path):
            return jsonify({'error': '模板文件不是有效的Excel文件。请确保文件格式正确且未损坏'}), 400
        
        # 处理不同格式的模板文件
        try:
            # 尝试直接使用openpyxl加载
            wb_template = load_workbook(template_file_path)
            ws_template = wb_template.active
        except InvalidFileException:
            # 如果openpyxl不支持该格式，尝试转换
            try:
                # 使用pandas读取所有Sheet
                df_template = pd.read_excel(template_file_path, sheet_name=None)
                
                # 创建转换后的临时文件
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
                    converted_template_path = tmp.name
                
                # 写入转换后的文件
                with pd.ExcelWriter(converted_template_path, engine='openpyxl') as writer:
                    for sheet_name, df_sheet in df_template.items():
                        df_sheet.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # 尝试加载转换后的文件
                wb_template = load_workbook(converted_template_path)
                ws_template = wb_template.active
                
                # 删除临时文件
                os.unlink(converted_template_path)
            except Exception as e:
                return jsonify({'error': f'模板文件处理失败：{str(e)}。请确保文件是有效的Excel文件，支持的格式：.xlsx, .xlsm, .xltx, .xltm, .xls'}), 400
        except Exception as e:
            return jsonify({'error': f'模板文件加载失败：{str(e)}。请确保文件是有效的Excel文件'}), 400
        
        # 确保源数据至少有7列（G列）
        if df_data.shape[1] < 7:
            return jsonify({'error': '源数据列数不足，需要至少7列（G列）'}), 400
        
        # 1. 预处理源数据：按填报人分组，合并工作内容
        print(f"源数据列名：{list(df_data.columns)}")
        print(f"源数据形状：{df_data.shape}")
        
        # 从第1列（索引0）获取填报人，E列（索引4）获取本周工作完成情况，F列（索引5）获取下周工作计划，G列（索引6）获取需要协调资源及支持
        # 先创建一个新的DataFrame，明确列名
        processed_data = pd.DataFrame({
            '填报人': df_data.iloc[:, 0],  # 第1列
            '本周工作完成情况': df_data.iloc[:, 4],  # E列
            '下周工作计划': df_data.iloc[:, 5],  # F列
            '需要协调资源及支持': df_data.iloc[:, 6]   # G列
        })
        
        # 按填报人分组，合并工作内容
        grouped_data = processed_data.groupby('填报人').agg({
            '本周工作完成情况': lambda x: '\n'.join([str(item) for item in x if pd.notna(item)]),
            '下周工作计划': lambda x: '\n'.join([str(item) for item in x if pd.notna(item)]),
            '需要协调资源及支持': lambda x: '\n'.join([str(item) for item in x if pd.notna(item)])
        }).reset_index()
        
        print(f"分组后的填报人列表：{list(grouped_data['填报人'])}")
        print(f"分组后的数据列名：{list(grouped_data.columns)}")
        for idx, row in grouped_data.iterrows():
            print(f"填报人：{row['填报人']}")
            try:
                print(f"  本周工作完成情况：{row['本周工作完成情况'][:50]}...")
            except KeyError:
                print(f"  本周工作完成情况：未找到数据")
            try:
                print(f"  下周工作计划：{row['下周工作计划'][:50]}...")
            except KeyError:
                print(f"  下周工作计划：未找到数据")
            try:
                print(f"  需要协调资源及支持：{row['需要协调资源及支持'][:50]}...")
            except KeyError:
                print(f"  需要协调资源及支持：未找到数据")
        
        # 2. 彻底简化的周报格式化逻辑
        print(f"\n=== 开始周报格式化 ===")
        print(f"源数据形状：{df_data.shape}")
        print(f"源数据列名：{df_data.columns.tolist()}")
        print(f"分组后的填报人：{grouped_data['填报人'].tolist()}")
        print(f"模板尺寸：{ws_template.max_row}行 × {ws_template.max_column}列")
        
        # 遍历整个模板，查找所有内容
        print(f"\n=== 遍历模板，查找姓名和内容位置 ===")
        all_cells = []
        for row in range(1, ws_template.max_row + 1):
            for col in range(1, ws_template.max_column + 1):
                cell_value = ws_template.cell(row=row, column=col).value
                if cell_value and not pd.isna(cell_value):
                    all_cells.append((row, col, str(cell_value).strip()))
        
        print(f"模板中非空单元格数量：{len(all_cells)}")
        for cell in all_cells[:10]:
            print(f"  行：{cell[0]}，列：{cell[1]}，内容：{cell[2]}")
        
        # 遍历每个填报人，直接写入内容
        print(f"\n=== 开始写入内容 ===")
        content_written = False
        
        for idx, row in grouped_data.iterrows():
            person_name = str(row['填报人']).strip()
            person_name_clean = person_name.lower()
            
            # 安全获取内容，处理可能的KeyError
            weekly_content = ''
            next_week_content = ''
            coord_content = ''
            
            try:
                weekly_content = str(row['本周工作完成情况']) if not pd.isna(row['本周工作完成情况']) else ''
            except KeyError:
                print(f"    警告：未找到'本周工作完成情况'列")
            
            try:
                next_week_content = str(row['下周工作计划']) if not pd.isna(row['下周工作计划']) else ''
            except KeyError:
                print(f"    警告：未找到'下周工作计划'列")
            
            try:
                coord_content = str(row['需要协调资源及支持']) if not pd.isna(row['需要协调资源及支持']) else ''
            except KeyError:
                print(f"    警告：未找到'需要协调资源及支持'列")
            
            print(f"\n处理填报人：{person_name}")
            print(f"  本周工作完成情况：{weekly_content[:50]}...")
            print(f"  下周工作计划：{next_week_content[:50]}...")
            print(f"  需要协调资源及支持：{coord_content[:50]}...")
            
            # 查找模板中包含该姓名的单元格
            found = False
            for (row_idx, col_idx, cell_content) in all_cells:
                if cell_content.lower() == person_name_clean:
                    print(f"  找到姓名：{cell_content}，位置：行{row_idx}，列{col_idx}")
                    found = True
                    
                    # 直接在D列写入内容，使用相对位置
                    # 写入当前行的D列（上周总结）
                    ws_template.cell(row=row_idx, column=4, value=weekly_content)
                    print(f"    写入上周总结到：行{row_idx}，列4")
                    content_written = True
                    
                    # 写入下一行的D列（下周计划）
                    ws_template.cell(row=row_idx + 1, column=4, value=next_week_content)
                    print(f"    写入下周计划到：行{row_idx + 1}，列4")
                    content_written = True
                    
                    # 写入下下一行的E列（需协调部门及支持）
                    ws_template.cell(row=row_idx + 2, column=5, value=coord_content)
                    print(f"    写入需协调部门及支持到：行{row_idx + 2}，列5")
                    content_written = True
                    break
            
            if not found:
                print(f"  未找到姓名：{person_name}在模板中的位置")
            
        # 如果没有找到姓名，尝试直接写入
        if not content_written:
            print(f"\n=== 尝试直接写入到D列和E列 ===")
            # 直接写入到D列和E列的前几行
            for idx, row in grouped_data.iterrows():
                person_name = str(row['填报人']).strip()
                weekly_content = str(row['本周工作完成情况']) if not pd.isna(row['本周工作完成情况']) else ''
                next_week_content = str(row['下周工作计划']) if not pd.isna(row['下周工作计划']) else ''
                coord_content = str(row['需要协调资源及支持']) if not pd.isna(row['需要协调资源及支持']) else ''
                
                # 直接写入到D列和E列
                write_row = idx * 3 + 2  # 从第二行开始，每行间隔两行
                ws_template.cell(row=write_row, column=1, value=f"汇报人：{person_name}")
                ws_template.cell(row=write_row, column=3, value="上周总结")
                ws_template.cell(row=write_row, column=4, value=weekly_content)
                ws_template.cell(row=write_row + 1, column=3, value="下周计划")
                ws_template.cell(row=write_row + 1, column=4, value=next_week_content)
                ws_template.cell(row=write_row + 2, column=3, value="需协调部门及支持")
                ws_template.cell(row=write_row + 2, column=5, value=coord_content)
                print(f"  直接写入{person_name}的内容到行{write_row}-{write_row + 2}")
                content_written = True
        
        print(f"\n=== 周报格式化完成 ===")
        if content_written:
            print("✅ 内容已成功写入模板")
        else:
            print("❌ 内容未写入模板")
        print(f"模板非空单元格数量：{len(all_cells)}")
        print(f"源数据填报人数：{grouped_data.shape[0]}")
        
        # 保存格式化后的文件
        wb_template.save(output_file_path)
        
        # 返回格式化后的文件
        return send_from_directory(app.config['UPLOAD_FOLDER'], os.path.basename(output_file_path), as_attachment=True)
        
    except Exception as e:
        # 打印详细的错误信息到控制台
        import traceback
        print(f"周报格式化错误: {str(e)}")
        print(traceback.format_exc())
        # 返回详细的错误信息
        return jsonify({'error': f'格式化失败：{str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)