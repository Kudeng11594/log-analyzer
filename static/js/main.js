// 全局变量
let selectedFiles = [];
let uploadedFiles = [];

// DOM元素
const fileUpload = document.getElementById('fileUpload');
const fileList = document.getElementById('fileList');
const analyzeBtn = document.getElementById('analyzeBtn');
const progressContainer = document.getElementById('progressContainer');
const progressBar = document.getElementById('progressBar');
const progressText = document.getElementById('progressText');
const resultContainer = document.getElementById('resultContainer');
const type1Table = document.getElementById('type1Table').getElementsByTagName('tbody')[0];
const type2Table = document.getElementById('type2Table').getElementsByTagName('tbody')[0];

// 初始化事件监听
document.addEventListener('DOMContentLoaded', function() {
    // 文件选择事件
    fileUpload.addEventListener('change', handleFileSelect);
    
    // 分析按钮点击事件
    analyzeBtn.addEventListener('click', startAnalysis);
});

/**
 * 处理文件选择
 */
function handleFileSelect(event) {
    const files = Array.from(event.target.files);
    
    // 过滤出允许的文件
    const allowedFiles = files.filter(file => file.name.endsWith('.xlsx'));
    
    // 添加到选中文件列表
    selectedFiles = [...selectedFiles, ...allowedFiles];
    
    // 更新文件列表显示
    updateFileList();
    
    // 启用分析按钮
    analyzeBtn.disabled = selectedFiles.length === 0;
    
    // 清空文件输入，允许重新选择相同文件
    event.target.value = '';
}

/**
 * 更新文件列表显示
 */
function updateFileList() {
    fileList.innerHTML = '';
    
    if (selectedFiles.length === 0) {
        fileList.innerHTML = '<p class="text-muted">暂无选择的文件</p>';
        return;
    }
    
    selectedFiles.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.innerHTML = `
            <span>${file.name}</span>
            <span class="close-btn" data-index="${index}">&times;</span>
        `;
        fileList.appendChild(fileItem);
    });
    
    // 添加删除文件事件监听
    document.querySelectorAll('.close-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const index = parseInt(this.getAttribute('data-index'));
            selectedFiles.splice(index, 1);
            updateFileList();
            analyzeBtn.disabled = selectedFiles.length === 0;
        });
    });
}

/**
 * 上传文件到服务器
 */
async function uploadFiles() {
    const formData = new FormData();
    
    // 添加文件到表单数据
    selectedFiles.forEach(file => {
        formData.append('files[]', file);
    });
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error('文件上传失败');
        }
        
        const data = await response.json();
        uploadedFiles = data.files;
        return true;
    } catch (error) {
        alert('文件上传失败：' + error.message);
        return false;
    }
}

/**
 * 开始日志分析
 */
async function startAnalysis() {
    // 上传文件
    const uploadSuccess = await uploadFiles();
    if (!uploadSuccess) {
        return;
    }
    
    // 显示进度条
    progressContainer.classList.remove('d-none');
    progressBar.style.width = '0%';
    progressBar.setAttribute('aria-valuenow', '0');
    progressBar.textContent = '0%';
    progressText.textContent = '开始分析...';
    
    // 禁用分析按钮
    analyzeBtn.disabled = true;
    
    // 模拟进度更新
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 90) {
            progress = 90;
        }
        updateProgress(progress, '正在分析日志...');
    }, 500);
    
    try {
        // 调用分析API
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ files: uploadedFiles })
        });
        
        if (!response.ok) {
            throw new Error('分析失败');
        }
        
        const result = await response.json();
        
        // 清除进度模拟
        clearInterval(progressInterval);
        
        // 更新进度为100%
        updateProgress(100, '分析完成！');
        
        // 显示结果
        displayResult(result);
    } catch (error) {
        clearInterval(progressInterval);
        updateProgress(0, `分析失败：${error.message}`);
        alert('分析失败：' + error.message);
        analyzeBtn.disabled = false;
    }
}

/**
 * 更新进度条
 * @param {number} percentage - 进度百分比
 * @param {string} text - 进度文本
 */
function updateProgress(percentage, text) {
    const percent = Math.round(percentage);
    progressBar.style.width = `${percent}%`;
    progressBar.setAttribute('aria-valuenow', percent);
    progressBar.textContent = `${percent}%`;
    progressText.textContent = text;
}

/**
 * 显示分析结果
 * @param {Object} result - 分析结果
 */
function displayResult(result) {
    // 清空表格
    type1Table.innerHTML = '';
    type2Table.innerHTML = '';
    
    // 记录计数器，用于生成唯一ID
    let recordId = 0;
    
    // 显示类型1结果
    if (result.type1.length > 0) {
        result.type1.forEach(item => {
            // 为每条记录添加唯一ID
            item.id = `record-${recordId++}`;
            addTableRow(type1Table, item);
        });
    } else {
        type1Table.innerHTML = '<tr><td colspan="5" class="empty-state">暂无类型1的日志记录</td></tr>';
    }
    
    // 显示类型2结果
    if (result.type2.length > 0) {
        result.type2.forEach(item => {
            // 为每条记录添加唯一ID
            item.id = `record-${recordId++}`;
            addTableRow(type2Table, item);
        });
    } else {
        type2Table.innerHTML = '<tr><td colspan="5" class="empty-state">暂无类型2的日志记录</td></tr>';
    }
    
    // 显示结果容器和记录操作按钮
    resultContainer.classList.remove('d-none');
    document.getElementById('recordActions').classList.remove('d-none');
    
    // 启用分析按钮
    analyzeBtn.disabled = false;
    
    // 滚动到结果区域
    resultContainer.scrollIntoView({ behavior: 'smooth' });
    
    // 添加复选框事件监听
    addCheckboxListeners();
    
    // 添加记录操作按钮事件监听
    addRecordActionListeners();
}

/**
 * 添加表格行
 * @param {HTMLElement} tableBody - 表格体元素
 * @param {Object} item - 日志项数据
 */
function addTableRow(tableBody, item) {
    const row = tableBody.insertRow();
    
    // 为行添加唯一ID
    row.id = item.id;
    row.dataset.recordId = item.id;
    row.dataset.hidden = 'false';
    
    // 复选框单元格
    const checkboxCell = row.insertCell(0);
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'form-check-input';
    checkbox.dataset.recordId = item.id;
    checkboxCell.appendChild(checkbox);
    
    // 姓名单元格
    const nameCell = row.insertCell(1);
    nameCell.textContent = item.name;
    nameCell.className = 'name-cell';
    
    // 填报时间单元格
    const timeCell = row.insertCell(2);
    timeCell.textContent = item.填报时间 || '未知';
    timeCell.className = 'time-cell';
    
    // 内容单元格
    const contentCell = row.insertCell(3);
    contentCell.textContent = item.content;
    contentCell.className = 'content-cell';
    
    // Sheet单元格
    const sheetCell = row.insertCell(4);
    sheetCell.textContent = item.sheet;
    sheetCell.className = 'sheet-cell';
}

/**
 * 添加复选框事件监听
 */
function addCheckboxListeners() {
    // 为类型1添加全选功能
    const selectAllType1 = document.getElementById('selectAllType1');
    if (selectAllType1) {
        selectAllType1.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('#type1Table tbody input[type="checkbox"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = this.checked;
                const row = checkbox.closest('tr');
                const cells = row.querySelectorAll('td:not(:first-child)');
                if (this.checked) {
                    cells.forEach(cell => {
                        cell.classList.add('selected-item');
                    });
                } else {
                    cells.forEach(cell => {
                        cell.classList.remove('selected-item');
                    });
                }
            });
        });
    }
    
    // 为类型2添加全选功能
    const selectAllType2 = document.getElementById('selectAllType2');
    if (selectAllType2) {
        selectAllType2.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('#type2Table tbody input[type="checkbox"]');
            checkboxes.forEach(checkbox => {
                checkbox.checked = this.checked;
                const row = checkbox.closest('tr');
                const cells = row.querySelectorAll('td:not(:first-child)');
                if (this.checked) {
                    cells.forEach(cell => {
                        cell.classList.add('selected-item');
                    });
                } else {
                    cells.forEach(cell => {
                        cell.classList.remove('selected-item');
                    });
                }
            });
        });
    }
    
    // 为普通复选框添加事件监听
    const normalCheckboxes = document.querySelectorAll('tbody input[type="checkbox"]');
    normalCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            const row = this.closest('tr');
            const cells = row.querySelectorAll('td:not(:first-child)');
            
            if (this.checked) {
                cells.forEach(cell => {
                    cell.classList.add('selected-item');
                });
            } else {
                cells.forEach(cell => {
                    cell.classList.remove('selected-item');
                });
            }
            
            // 更新全选复选框状态
            updateSelectAllStatus();
        });
    });
}

/**
 * 更新全选复选框状态
 */
function updateSelectAllStatus() {
    // 更新类型1全选状态
    const selectAllType1 = document.getElementById('selectAllType1');
    if (selectAllType1) {
        const checkboxes = document.querySelectorAll('#type1Table tbody input[type="checkbox"]');
        const allChecked = Array.from(checkboxes).every(checkbox => checkbox.checked);
        const anyChecked = Array.from(checkboxes).some(checkbox => checkbox.checked);
        
        selectAllType1.checked = allChecked;
        selectAllType1.indeterminate = anyChecked && !allChecked;
    }
    
    // 更新类型2全选状态
    const selectAllType2 = document.getElementById('selectAllType2');
    if (selectAllType2) {
        const checkboxes = document.querySelectorAll('#type2Table tbody input[type="checkbox"]');
        const allChecked = Array.from(checkboxes).every(checkbox => checkbox.checked);
        const anyChecked = Array.from(checkboxes).some(checkbox => checkbox.checked);
        
        selectAllType2.checked = allChecked;
        selectAllType2.indeterminate = anyChecked && !allChecked;
    }
}

/**
 * 添加记录操作按钮事件监听
 */
function addRecordActionListeners() {
    // 隐藏删除记录按钮
    document.getElementById('hideDeletedBtn').addEventListener('click', hideDeletedRecords);
    
    // 恢复删除记录按钮
    document.getElementById('restoreDeletedBtn').addEventListener('click', restoreDeletedRecords);
}

/**
 * 隐藏选中的记录
 */
function hideDeletedRecords() {
    // 获取所有表格行
    const allRows = document.querySelectorAll('#type1Table tbody tr, #type2Table tbody tr');
    
    allRows.forEach(row => {
        const checkbox = row.querySelector('input[type="checkbox"]');
        if (checkbox && checkbox.checked) {
            // 隐藏行
            row.style.display = 'none';
            row.dataset.hidden = 'true';
        }
    });
}

/**
 * 恢复隐藏的记录
 */
function restoreDeletedRecords() {
    // 获取所有表格行
    const allRows = document.querySelectorAll('#type1Table tbody tr, #type2Table tbody tr');
    
    allRows.forEach(row => {
        if (row.dataset.hidden === 'true') {
            // 恢复行显示
            row.style.display = '';
            row.dataset.hidden = 'false';
            
            // 取消复选框选中状态
            const checkbox = row.querySelector('input[type="checkbox"]');
            if (checkbox) {
                checkbox.checked = false;
                
                // 移除选中样式
                const cells = row.querySelectorAll('td:not(:first-child)');
                cells.forEach(cell => {
                    cell.classList.remove('selected-item');
                });
            }
        }
    });
}

/**
 * 重置应用状态
 */
function resetApp() {
    selectedFiles = [];
    uploadedFiles = [];
    updateFileList();
    analyzeBtn.disabled = true;
    progressContainer.classList.add('d-none');
    resultContainer.classList.add('d-none');
    document.getElementById('recordActions').classList.add('d-none');
    
    // 重置周报格式化功能
    resetWeeklyFormatting();
}

// 周报格式化相关变量
let weeklyDataFile = null;
let weeklyTemplateFile = null;

/**
 * 初始化周报格式化功能
 */
function initWeeklyFormatting() {
    // 获取DOM元素
    const weeklyDataUpload = document.getElementById('weeklyDataUpload');
    const weeklyTemplateUpload = document.getElementById('weeklyTemplateUpload');
    const formatWeeklyBtn = document.getElementById('formatWeeklyBtn');
    
    // 清空日志
    clearWeeklyLog();
    
    // 周报源数据文件选择事件
    weeklyDataUpload.addEventListener('change', function(event) {
        if (event.target.files.length > 0) {
            const file = event.target.files[0];
            const allowedExtensions = /(\.xlsx|\.xlsm|\.xltx|\.xltm|\.xls)$/i;
            if (!allowedExtensions.exec(file.name)) {
                alert('请上传支持的Excel格式文件 (.xlsx, .xlsm, .xltx, .xltm, .xls)');
                event.target.value = '';
                return;
            }
            weeklyDataFile = file;
            updateWeeklyFileList('weeklyDataList', weeklyDataFile.name);
            updateFormatBtnStatus();
        }
    });
    
    // 周报模板文件选择事件
    weeklyTemplateUpload.addEventListener('change', function(event) {
        if (event.target.files.length > 0) {
            const file = event.target.files[0];
            const allowedExtensions = /(\.xlsx|\.xlsm|\.xltx|\.xltm|\.xls)$/i;
            if (!allowedExtensions.exec(file.name)) {
                alert('请上传支持的Excel格式文件 (.xlsx, .xlsm, .xltx, .xltm, .xls)');
                event.target.value = '';
                return;
            }
            weeklyTemplateFile = file;
            updateWeeklyFileList('weeklyTemplateList', weeklyTemplateFile.name);
            updateFormatBtnStatus();
        }
    });
    
    // 周报格式化按钮点击事件
    formatWeeklyBtn.addEventListener('click', function() {
        formatWeeklyReport();
    });
}

/**
 * 清空周报日志
 */
function clearWeeklyLog() {
    document.getElementById('weeklyLog').innerHTML = '';
}

/**
 * 记录周报日志
 */
function logWeeklyMessage(message) {
    const logDiv = document.getElementById('weeklyLog');
    const timestamp = new Date().toLocaleTimeString();
    const logItem = document.createElement('div');
    logItem.innerHTML = `<span style="color: #666;">[${timestamp}]</span> ${message}`;
    logDiv.appendChild(logItem);
    
    // 保持滚动到底部
    logDiv.scrollTop = logDiv.scrollHeight;
    
    // 限制日志行数为5行
    const lines = logDiv.querySelectorAll('div');
    if (lines.length > 5) {
        logDiv.removeChild(lines[0]);
    }
}

/**
 * 更新周报文件列表显示
 */
function updateWeeklyFileList(containerId, fileName) {
    const container = document.getElementById(containerId);
    container.innerHTML = `<div class="file-item">
        <span>${fileName}</span>
        <span class="close-btn" onclick="removeWeeklyFile('${containerId}')">&times;</span>
    </div>`;
}

/**
 * 移除周报文件
 */
function removeWeeklyFile(containerId) {
    if (containerId === 'weeklyDataList') {
        weeklyDataFile = null;
    } else if (containerId === 'weeklyTemplateList') {
        weeklyTemplateFile = null;
    }
    document.getElementById(containerId).innerHTML = '';
    updateFormatBtnStatus();
}

/**
 * 更新格式化按钮状态
 */
function updateFormatBtnStatus() {
    const formatWeeklyBtn = document.getElementById('formatWeeklyBtn');
    formatWeeklyBtn.disabled = !weeklyDataFile || !weeklyTemplateFile;
}

/**
 * 重置周报格式化功能
 */
function resetWeeklyFormatting() {
    weeklyDataFile = null;
    weeklyTemplateFile = null;
    
    // 清空文件选择
    document.getElementById('weeklyDataUpload').value = '';
    document.getElementById('weeklyTemplateUpload').value = '';
    
    // 清空文件列表
    document.getElementById('weeklyDataList').innerHTML = '';
    document.getElementById('weeklyTemplateList').innerHTML = '';
    
    // 隐藏结果
    document.getElementById('weeklyResult').classList.add('d-none');
    
    // 禁用格式化按钮
    updateFormatBtnStatus();
}

/**
 * 格式化周报
 */
async function formatWeeklyReport() {
    if (!weeklyDataFile || !weeklyTemplateFile) {
        alert('请选择周报源数据和周报模板文件');
        return;
    }
    
    // 清空之前的日志
    clearWeeklyLog();
    logWeeklyMessage('开始格式化周报...');
    
    // 创建FormData
    const formData = new FormData();
    formData.append('data_file', weeklyDataFile);
    formData.append('template_file', weeklyTemplateFile);
    
    try {
        // 显示加载状态
        const formatWeeklyBtn = document.getElementById('formatWeeklyBtn');
        const originalText = formatWeeklyBtn.innerHTML;
        formatWeeklyBtn.innerHTML = '<span class="loading"></span> 正在格式化...';
        formatWeeklyBtn.disabled = true;
        
        logWeeklyMessage('上传文件...');
        
        // 发送请求
        const response = await fetch('/format_weekly', {
            method: 'POST',
            body: formData
        });
        
        logWeeklyMessage('文件上传完成，处理中...');
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || '格式化失败');
        }
        
        // 获取结果
        const blob = await response.blob();
        
        // 显示结果
        const weeklyResult = document.getElementById('weeklyResult');
        weeklyResult.classList.remove('d-none');
        
        // 设置下载链接
        const downloadLink = document.getElementById('downloadWeekly');
        const url = window.URL.createObjectURL(blob);
        downloadLink.href = url;
        downloadLink.download = `格式化周报_${new Date().getTime()}.xlsx`;
        
        logWeeklyMessage('周报格式化成功！');
        
        // 恢复按钮状态
        formatWeeklyBtn.innerHTML = originalText;
        formatWeeklyBtn.disabled = false;
        
    } catch (error) {
        logWeeklyMessage(`错误：${error.message}`);
        alert('周报格式化失败：' + error.message);
        
        // 恢复按钮状态
        const formatWeeklyBtn = document.getElementById('formatWeeklyBtn');
        formatWeeklyBtn.innerHTML = '<i class="bi bi-file-earmark-spreadsheet-fill"></i> 周报格式化';
        formatWeeklyBtn.disabled = false;
    }
}

// 在页面加载完成后初始化周报格式化功能
document.addEventListener('DOMContentLoaded', function() {
    initWeeklyFormatting();
});

/**
 * 格式化文件大小
 * @param {number} bytes - 文件大小（字节）
 * @returns {string} 格式化后的文件大小
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}