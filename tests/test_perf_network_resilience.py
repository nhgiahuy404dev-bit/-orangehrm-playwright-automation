"""
Test Suite: Network Reliability & Resilience (TC_PERF_NET_001..003)
"""
import os
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from utils.performance_metrics import PerformanceMetricsCollector
from utils.visual_evidence import draw_box

@pytest.mark.reliability
def test_tc_perf_net_001_offline_graceful_degradation(page: Page):
    """TC_PERF_NET_001: Kiểm tra hành vi ứng dụng khi bị rớt mạng hoàn toàn."""
    os.makedirs("evidence", exist_ok=True)
    perf = PerformanceMetricsCollector(page)
    
    if "dashboard" not in page.url:
        login = LoginPage(page)
        login.open()
        login.login("Admin", "admin123")
        page.wait_for_url("**/dashboard/index**", timeout=15000)
    
    print("\n[NET_STEP 1] Đi vào form thêm Job Title...")
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/saveJobTitle")
    job_input = page.locator(".oxd-input-group input.oxd-input").first
    job_input.fill("Offline_Resilience_Test_Job")
    
    print("[NET_STEP 2] Giả lập NGẮT KẾT NỐI MẠNG HOÀN TOÀN (Offline Mode)...")
    perf.emulate_network_conditions(offline=True)
    
    print("[NET_STEP 3] Nhấn nút Save khi đang mất mạng...")
    save_btn = page.locator("button[type='submit']")
    save_btn.click()
    page.wait_for_timeout(2000)
    
    # Kiểm tra form input không bị mất dữ liệu
    assert job_input.input_value() == "Offline_Resilience_Test_Job", "Dữ liệu form bị mất khi mất mạng!"
    print("✅ Dữ liệu trên form vẫn được bảo toàn nguyên vẹn!")
    
    # Chụp ảnh bằng chứng
    draw_box(job_input, color="#E11D48")
    png_path = "evidence/TC_PERF_NET_001_offline_input_preserved.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã lưu ảnh PNG thật: {png_path}")
    
    # Khôi phục mạng
    perf.reset_network_conditions()

@pytest.mark.reliability
def test_tc_perf_net_002_network_recovery_and_retry(page: Page):
    """TC_PERF_NET_002: Kiểm tra khôi phục và gửi lại request sau khi có mạng trở lại."""
    perf = PerformanceMetricsCollector(page)
    if "dashboard" not in page.url and "admin" not in page.url:
        login = LoginPage(page)
        login.open()
        login.login("Admin", "admin123")
        page.wait_for_url("**/dashboard/index**", timeout=15000)
    
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewSystemUsers")
    search_input = page.locator(".oxd-form-row input.oxd-input").first
    search_input.fill("Admin")
    
    print("\n[NET_STEP] Ngắt mạng -> Bấm search -> Có mạng lại -> Bấm search lại...")
    perf.emulate_network_conditions(offline=True)
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1000)
    
    # Có mạng lại
    perf.reset_network_conditions()
    page.locator("button[type='submit']").click()
    expect(page.locator(".oxd-table-body .oxd-table-row").first).to_be_visible(timeout=10000)
    
    png_path = "evidence/TC_PERF_NET_002_network_recovered.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã lưu ảnh PNG thật: {png_path}")
