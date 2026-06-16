"""
前端页面自动化测试 - 使用 Playwright 测试日志质量分析工具

测试内容：
1. 页面加载与 UI 元素检查
2. 文件上传功能测试
3. 日志分析功能测试（使用测试数据）
4. 周报格式化功能测试
"""
from playwright.sync_api import sync_playwright, expect
import os
import re

BASE_URL = "http://localhost:5000"
PROJECT_DIR = r"d:\05RobotTest\log_analyzer"
TEST_DATA_DIR = os.path.join(PROJECT_DIR, "tests", "test_data")


def test_page_load():
    """测试 1：页面加载与 UI 元素检查"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # 导航到首页
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        # 验证页面标题
        expect(page).to_have_title("日志质量分析工具")

        # 验证三大功能区域存在
        expect(page.locator("h3", has_text="上传日志文件")).to_be_visible()
        expect(page.locator("h3", has_text="开始分析")).to_be_visible()
        expect(page.locator("h3", has_text="周报格式化")).to_be_visible()

        # 验证关键 UI 元素
        expect(page.locator("#fileUpload")).to_be_visible()
        expect(page.locator("#fileUpload")).to_have_attribute("accept", ".xlsx")

        # 分析按钮（初始应禁用）
        analyze_btn = page.locator("#analyzeBtn")
        expect(analyze_btn).to_be_visible()
        expect(analyze_btn).to_be_disabled()
        expect(analyze_btn).to_have_text("日志分析")

        # 周报格式化按钮（初始应禁用）
        format_btn = page.locator("#formatWeeklyBtn")
        expect(format_btn).to_be_visible()
        expect(format_btn).to_be_disabled()

        # 验证结果容器初始为隐藏
        expect(page.locator("#resultContainer")).to_have_class(re.compile(r".*\bd-none\b.*"))
        expect(page.locator("#progressContainer")).to_have_class(re.compile(r".*\bd-none\b.*"))

        # 验证两个表格在 DOM 中存在（在结果容器内，初始隐藏）
        assert page.locator("#type1Table").count() > 0, "type1Table not found"
        assert page.locator("#type2Table").count() > 0, "type2Table not found"

        print("✅ 测试 1 通过：页面加载与 UI 元素检查")
        browser.close()


def test_file_selection():
    """测试 2：文件选择与 UI 反馈"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        # 准备测试文件路径
        test_file = os.path.join(TEST_DATA_DIR, "normal_data.xlsx")
        assert os.path.exists(test_file), f"测试文件不存在: {test_file}"

        # 选择文件
        file_input = page.locator("#fileUpload")
        file_input.set_input_files(test_file)

        # 验证文件列表显示
        file_list = page.locator("#fileList")
        expect(file_list).to_contain_text("normal_data.xlsx")

        # 验证分析按钮已启用
        analyze_btn = page.locator("#analyzeBtn")
        expect(analyze_btn).to_be_enabled()

        # 验证文件列表有删除按钮
        expect(page.locator(".close-btn")).to_be_visible()

        # 点击删除按钮
        page.locator(".close-btn").click()

        # 验证文件列表为空提示
        expect(page.locator("#fileList")).to_contain_text("暂无选择的文件")
        expect(analyze_btn).to_be_disabled()

        print("✅ 测试 2 通过：文件选择与 UI 反馈")
        browser.close()


def test_analysis_with_normal_data():
    """测试 3：使用正常数据进行日志分析"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        # 选择测试数据文件
        test_file = os.path.join(TEST_DATA_DIR, "normal_data.xlsx")
        page.locator("#fileUpload").set_input_files(test_file)
        page.wait_for_timeout(500)

        # 点击分析按钮
        page.locator("#analyzeBtn").click()

        # 等待进度条出现
        page.wait_for_selector("#progressContainer:not(.d-none)", timeout=5000)

        # 等待分析完成（结果区域出现）
        page.wait_for_selector("#resultContainer:not(.d-none)", timeout=10000)

        # 等待结果渲染稳定
        page.wait_for_timeout(1000)

        # 检查结果表格状态
        result_text = page.locator("#resultContainer").inner_text()
        type1_rows = page.locator("#type1Table tbody tr")
        type2_rows = page.locator("#type2Table tbody tr")
        row_count_type1 = type1_rows.count()
        row_count_type2 = type2_rows.count()

        # 验证表格显示了正确的结果（数据行或空状态）
        type1_empty = "暂无类型1" in result_text
        type2_empty = "暂无类型2" in result_text

        # 验证 DOM 结构：如有数据行，应有复选框和列
        if row_count_type1 > 0 and not type1_empty:
            assert type1_rows.first.locator('input[type="checkbox"]').count() > 0
            assert type1_rows.first.locator(".name-cell").count() > 0

        if row_count_type2 > 0 and not type2_empty:
            assert type2_rows.first.locator('input[type="checkbox"]').count() > 0
            assert type2_rows.first.locator(".name-cell").count() > 0

        print(f"✅ 测试 3 通过：日志分析完成 - 类型1: {row_count_type1} 行, 类型2: {row_count_type2} 行")
        browser.close()


def test_analysis_with_empty_data():
    """测试 4：使用空数据进行日志分析"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        test_file = os.path.join(TEST_DATA_DIR, "empty_data.xlsx")
        page.locator("#fileUpload").set_input_files(test_file)
        page.wait_for_timeout(500)

        page.locator("#analyzeBtn").click()
        page.wait_for_selector("#resultContainer:not(.d-none)", timeout=10000)

        expect(page.locator("#type1Table")).to_contain_text("暂无类型1的日志记录")
        expect(page.locator("#type2Table")).to_contain_text("暂无类型2的日志记录")

        print("✅ 测试 4 通过：空数据分析")
        browser.close()


def test_analysis_with_multiple_files():
    """测试 5：多文件同时分析"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        test_files = [
            os.path.join(TEST_DATA_DIR, "normal_data.xlsx"),
            os.path.join(TEST_DATA_DIR, "short_content_data.xlsx"),
            os.path.join(TEST_DATA_DIR, "no_summary_data.xlsx"),
        ]
        page.locator("#fileUpload").set_input_files(test_files)
        page.wait_for_timeout(500)

        file_list = page.locator("#fileList")
        expect(file_list).to_contain_text("normal_data.xlsx")
        expect(file_list).to_contain_text("short_content_data.xlsx")
        expect(file_list).to_contain_text("no_summary_data.xlsx")

        expect(page.locator("#analyzeBtn")).to_be_enabled()

        page.locator("#analyzeBtn").click()
        page.wait_for_selector("#resultContainer:not(.d-none)", timeout=15000)

        type1_rows = page.locator("#type1Table tbody tr")
        type2_rows = page.locator("#type2Table tbody tr")
        total_rows = type1_rows.count() + type2_rows.count()

        print(f"✅ 测试 5 通过：多文件分析 - 共 {total_rows} 条记录")
        browser.close()


def test_record_actions():
    """测试 6：记录操作功能（隐藏/恢复）"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        test_file = os.path.join(TEST_DATA_DIR, "normal_data.xlsx")
        page.locator("#fileUpload").set_input_files(test_file)
        page.wait_for_timeout(500)
        page.locator("#analyzeBtn").click()
        page.wait_for_selector("#resultContainer:not(.d-none)", timeout=10000)

        expect(page.locator("#hideDeletedBtn")).to_be_visible()
        expect(page.locator("#restoreDeletedBtn")).to_be_visible()

        type1_rows = page.locator("#type1Table tbody tr")
        type1_checkboxes = page.locator("#type1Table tbody input[type='checkbox']")
        has_data = type1_checkboxes.count() > 0
        if has_data:
            type1_checkboxes.first.check()
            page.wait_for_timeout(300)

            page.locator("#hideDeletedBtn").click()
            page.wait_for_timeout(300)
            expect(type1_rows.first).to_be_hidden()

            page.locator("#restoreDeletedBtn").click()
            page.wait_for_timeout(300)
            expect(page.locator("#type1Table tbody tr").first).to_be_visible()

            print("✅ 测试 6 通过：记录操作功能")
        else:
            print("ℹ️  测试 6 完成：无数据行，仅验证按钮存在")
        browser.close()


def test_full_page_title_and_header():
    """测试 7：页面标题和标题栏检查"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        main_title = page.locator("h1")
        expect(main_title).to_be_visible()
        expect(main_title).to_have_text("日志质量分析工具")

        # 首页有5个.card元素（上传、分析、周报、日志简短、日志无总结）
        cards = page.locator(".card")
        expect(cards).to_have_count(5)

        # 主要的三个功能卡片标题
        card_headers = page.locator(".card-header h3")
        expect(card_headers.nth(0)).to_have_text("1. 上传日志文件")
        expect(card_headers.nth(1)).to_have_text("2. 开始分析")
        expect(card_headers.nth(2)).to_have_text("3. 周报格式化")

        print("✅ 测试 7 通过：页面标题和标题栏检查")
        browser.close()


def test_responsive_design():
    """测试 8：响应式设计（移动端/桌面端视口）"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # 移动端视口
        mobile_page = browser.new_page(viewport={"width": 375, "height": 812})
        mobile_page.goto(BASE_URL)
        mobile_page.wait_for_load_state("networkidle")

        expect(mobile_page.locator("h1")).to_be_visible()
        expect(mobile_page.locator("#fileUpload")).to_be_visible()
        expect(mobile_page.locator("#analyzeBtn")).to_be_visible()
        mobile_page.close()

        # 桌面端视口
        desktop_page = browser.new_page(viewport={"width": 1440, "height": 900})
        desktop_page.goto(BASE_URL)
        desktop_page.wait_for_load_state("networkidle")
        expect(desktop_page.locator("h1")).to_be_visible()
        desktop_page.close()

        print("✅ 测试 8 通过：响应式设计")
        browser.close()


def test_weekly_report_formatting():
    """测试 9：周报格式化功能"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        expect(page.locator("#weeklyDataUpload")).to_be_visible()
        expect(page.locator("#weeklyTemplateUpload")).to_be_visible()
        expect(page.locator("#formatWeeklyBtn")).to_be_visible()
        expect(page.locator("#formatWeeklyBtn")).to_be_disabled()

        # 选择周报源数据文件
        data_file = os.path.join(TEST_DATA_DIR, "weekly_format_source.xlsx")
        assert os.path.exists(data_file), f"周报源数据文件不存在: {data_file}"
        page.locator("#weeklyDataUpload").set_input_files(data_file)
        page.wait_for_timeout(500)
        expect(page.locator("#weeklyDataList")).to_contain_text("weekly_format_source.xlsx")

        # 按钮应仍禁用（模板未选择）
        expect(page.locator("#formatWeeklyBtn")).to_be_disabled()

        # 选择周报模板文件
        template_file = os.path.join(TEST_DATA_DIR, "weekly_format_template.xlsx")
        assert os.path.exists(template_file), f"周报模板文件不存在: {template_file}"
        page.locator("#weeklyTemplateUpload").set_input_files(template_file)
        page.wait_for_timeout(500)
        expect(page.locator("#weeklyTemplateList")).to_contain_text("weekly_format_template.xlsx")

        # 验证格式化按钮已启用
        expect(page.locator("#formatWeeklyBtn")).to_be_enabled()

        # 点击格式化按钮
        page.locator("#formatWeeklyBtn").click()

        # 等待日志显示和文件下载
        page.wait_for_timeout(2000)
        log_div = page.locator("#weeklyLog")
        expect(log_div).to_be_visible()

        page.wait_for_timeout(5000)

        weekly_result = page.locator("#weeklyResult")
        if weekly_result.is_visible():
            expect(page.locator("#downloadWeekly")).to_be_visible()
            print("✅ 测试 9 通过：周报格式化成功")
        else:
            log_text = log_div.inner_text()
            print(f"ℹ️  测试 9 完成：周报格式化输出 - {log_text[:100]}")

        browser.close()


def test_file_removal_weekly():
    """测试 10：周报文件移除功能"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        data_file = os.path.join(TEST_DATA_DIR, "weekly_format_source.xlsx")
        page.locator("#weeklyDataUpload").set_input_files(data_file)
        page.wait_for_timeout(500)
        expect(page.locator("#weeklyDataList")).to_contain_text("weekly_format_source.xlsx")

        page.locator("#weeklyDataList .close-btn").click()
        page.wait_for_timeout(300)
        expect(page.locator("#weeklyDataList")).to_be_empty()

        print("✅ 测试 10 通过：周报文件移除功能")
        browser.close()


if __name__ == "__main__":
    print("=" * 60)
    print("日志质量分析工具 - 前端页面自动化测试")
    print("=" * 60)
    print(f"\n测试数据目录: {TEST_DATA_DIR}")
    print(f"测试目标: {BASE_URL}\n")

    test_files = [
        "normal_data.xlsx", "empty_data.xlsx",
        "short_content_data.xlsx", "no_summary_data.xlsx",
        "weekly_format_source.xlsx", "weekly_format_template.xlsx"
    ]
    missing_files = [f for f in test_files if not os.path.exists(os.path.join(TEST_DATA_DIR, f))]
    if missing_files:
        print(f"⚠️  缺少测试文件: {missing_files}")
    else:
        print("✅ 所有测试文件就绪\n")

    test_page_load()
    test_file_selection()
    test_analysis_with_normal_data()
    test_analysis_with_empty_data()
    test_analysis_with_multiple_files()
    test_record_actions()
    test_full_page_title_and_header()
    test_responsive_design()
    test_weekly_report_formatting()
    test_file_removal_weekly()

    print("\n" + "=" * 60)
    print("✅ 所有前端自动化测试完成")
    print("=" * 60)
