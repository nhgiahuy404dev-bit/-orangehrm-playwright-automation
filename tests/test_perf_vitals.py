"""
Test Suite: Web Vitals & Baseline Loading Performance (TC_PERF_VITALS_001..003)
"""
import os
import json
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from utils.performance_metrics import PerformanceMetricsCollector
from utils.visual_evidence import draw_box, apply_test_focus

def ensure_authenticated(page: Page):
    """Hàm đảm bảo luôn ở trạng thái đăng nhập hợp lệ cho các test case."""
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index")
    page.wait_for_load_state("networkidle")
    
    # Nếu bị redirect về trang login thì mới thực hiện điền thông tin đăng nhập
    if "login" in page.url:
        login = LoginPage(page)
        login.username_input.wait_for(state="visible", timeout=15000)
        login.login("Admin", "admin123")
        page.wait_for_url("**/dashboard/index**", timeout=20000)
        page.wait_for_load_state("networkidle")

@pytest.mark.performance
def test_tc_perf_vitals_001_dashboard_baseline(page: Page):
    """TC_PERF_VITALS_001: Đo lường Web Vitals chuẩn của Dashboard."""
    os.makedirs("evidence", exist_ok=True)
    perf = PerformanceMetricsCollector(page)
    
    print("\n[PERF_STEP 1] Xác thực trạng thái đăng nhập và tải Dashboard...")
    ensure_authenticated(page)
    
    print("[PERF_STEP 2] Trích xuất chỉ số Web Vitals...")
    vitals = perf.get_web_vitals()
    memory = perf.get_browser_memory_metrics()
    
    print(f"📊 TTFB: {vitals['ttfb_ms']} ms")
    print(f"📊 FCP:  {vitals['fcp_ms']} ms")
    print(f"📊 DOM Content Loaded: {vitals['dom_content_loaded_ms']} ms")
    print(f"📊 DOM Nodes: {vitals['dom_nodes_count']} nodes")
    print(f"📊 JS Heap Used: {memory['js_heap_used_mb']} MB")
    
    # Assertions
    assert vitals["ttfb_ms"] < 4000, f"TTFB quá cao: {vitals['ttfb_ms']}ms"
    assert vitals["dom_nodes_count"] > 100, "DOM load không đầy đủ"
    
    # Visual Evidence: Vẽ viền xanh quanh Dashboard Header
    header = page.locator(".oxd-topbar-header-breadcrumb h6")
    draw_box(header, color="#10B981")
    apply_test_focus(page, header)
    
    png_path = "evidence/TC_PERF_VITALS_001_dashboard_vitals.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã lưu ảnh PNG thật: {png_path}")
    
    # Lưu metric vào json
    with open("evidence/TC_PERF_VITALS_001_metrics.json", "w", encoding="utf-8") as f:
        json.dump({"vitals": vitals, "memory": memory}, f, indent=2)

@pytest.mark.performance
def test_tc_perf_vitals_002_pim_table_rendering(page: Page):
    """TC_PERF_VITALS_002: Đo thời gian render bảng nhân viên PIM."""
    perf = PerformanceMetricsCollector(page)
    ensure_authenticated(page)
    
    print("\n[PERF_STEP] Điều hướng tới PIM Employee List...")
    start_time = page.evaluate("() => performance.now()")
    page.locator("nav a:has-text('PIM')").click()
    page.locator(".oxd-table-body .oxd-table-row").first.wait_for(state="visible", timeout=20000)
    end_time = page.evaluate("() => performance.now()")
    
    render_duration = round(end_time - start_time, 2)
    print(f"📊 Thời gian render bảng PIM: {render_duration} ms")
    
    png_path = "evidence/TC_PERF_VITALS_002_pim_table_rendered.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã lưu ảnh PNG thật: {png_path}")
