#!/usr/bin/env python
"""
测试执行脚本
用于自动化执行测试并生成覆盖率报告
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(cmd, cwd=None):
    """执行命令并返回结果"""
    print(f"执行命令: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result.returncode == 0


def main():
    """主函数"""
    print("=" * 60)
    print("log_analyzer 测试执行脚本")
    print("=" * 60)
    
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    print(f"工作目录: {os.getcwd()}")
    
    # 检查虚拟环境
    venv_python = Path(__file__).parent.parent / ".venv" / "Scripts" / "python.exe"
    if not venv_python.exists():
        print("错误: 虚拟环境不存在")
        sys.exit(1)
    
    python_cmd = str(venv_python)
    
    # 生成测试数据
    print("\n" + "=" * 60)
    print("步骤1: 生成测试数据")
    print("=" * 60)
    success = run_command(f"{python_cmd} tests/generate_test_data.py")
    if not success:
        print("错误: 测试数据生成失败")
        sys.exit(1)
    
    # 清理旧的覆盖率数据
    print("\n" + "=" * 60)
    print("步骤2: 清理旧的覆盖率数据")
    print("=" * 60)
    coverage_file = project_root / ".coverage"
    if coverage_file.exists():
        coverage_file.unlink()
        print("已删除旧的覆盖率数据")
    
    htmlcov_dir = project_root / "htmlcov"
    if htmlcov_dir.exists():
        import shutil
        shutil.rmtree(htmlcov_dir)
        print("已删除旧的HTML覆盖率报告")
    
    # 运行测试并生成覆盖率报告
    print("\n" + "=" * 60)
    print("步骤3: 运行测试并生成覆盖率报告")
    print("=" * 60)
    
    test_cmd = (
        f"{python_cmd} -m pytest tests/ -v "
        f"--cov=app "
        f"--cov-report=term "
        f"--cov-report=html:htmlcov "
        f"--cov-report=xml:coverage.xml "
        f"--cov-config=.coveragerc "
        f"--tb=short"
    )
    
    success = run_command(test_cmd)
    if not success:
        print("警告: 测试执行失败")
    
    # 生成测试报告
    print("\n" + "=" * 60)
    print("步骤4: 生成测试报告")
    print("=" * 60)
    
    report_cmd = f"{python_cmd} -m coverage report"
    run_command(report_cmd)
    
    # 检查覆盖率
    print("\n" + "=" * 60)
    print("步骤5: 检查覆盖率指标")
    print("=" * 60)
    
    import coverage
    cov = coverage.Coverage()
    cov.load()
    
    total_stat = cov.report()
    
    print(f"\n总体覆盖率: {total_stat:.2f}%")
    
    if total_stat < 80:
        print(f"警告: 覆盖率低于80% (当前: {total_stat:.2f}%)")
    else:
        print(f"✅ 覆盖率达到要求 (当前: {total_stat:.2f}%)")
    
    # 输出报告位置
    print("\n" + "=" * 60)
    print("测试报告位置")
    print("=" * 60)
    print(f"HTML覆盖率报告: {project_root / 'htmlcov' / 'index.html'}")
    print(f"XML覆盖率报告: {project_root / 'coverage.xml'}")
    
    print("\n" + "=" * 60)
    print("测试执行完成")
    print("=" * 60)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
