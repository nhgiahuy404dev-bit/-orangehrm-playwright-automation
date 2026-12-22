"""
Test Suite: Network Reliability & Resilience (TC_PERF_NET_001..003)
"""
import os
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from utils.performance_metrics import PerformanceMetricsCollector
from utils.visual_evidence import draw_box
from tests.test_perf_vitals import ensure_authenticated

@pytest.mark.reliability
def test_tc_perf_net_001_offline_graceful_degradation(page: Page):
    """TC_PERF_NET_001: Verify form input preservation during complete network disconnection."""
    os.makedirs("evidence", exist_ok=True)
    perf = PerformanceMetricsCollector(page)
    
    ensure_authenticated(page)
    
    print("\n[NET_STEP 1] Navigating to Add Job Title form...")
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/saveJobTitle")
    page.wait_for_load_state("networkidle")
    job_input = page.locator(".oxd-input-group input.oxd-input").first
    job_input.fill("Offline_Resilience_Test_Job")
    
    print("[NET_STEP 2] Emulating complete network disconnection (Offline Mode)...")
    perf.emulate_network_conditions(offline=True)
    
    print("[NET_STEP 3] Clicking submit while offline...")
    save_btn = page.locator("button[type='submit']")
    save_btn.click()
    page.wait_for_timeout(2000)
    
    assert job_input.input_value() == "Offline_Resilience_Test_Job", "Form data lost during offline disconnection!"
    print("Form data preserved successfully while offline.")
    
    draw_box(job_input, color="#E11D48")
    png_path = "evidence/TC_PERF_NET_001_offline_input_preserved.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"REAL PNG EVIDENCE SAVED: {png_path}")
    
    perf.reset_network_conditions()

@pytest.mark.reliability
def test_tc_perf_net_002_network_recovery_and_retry(page: Page):
    """TC_PERF_NET_002: Verify recovery and successful retry after network restoration."""
    perf = PerformanceMetricsCollector(page)
    ensure_authenticated(page)
    
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewSystemUsers")
    page.wait_for_load_state("networkidle")
    search_input = page.locator(".oxd-form-row input.oxd-input").first
    search_input.fill("Admin")
    
    print("\n[NET_STEP] Disconnecting network -> click search -> reconnect -> retry search...")
    perf.emulate_network_conditions(offline=True)
    page.locator("button[type='submit']").click()
    page.wait_for_timeout(1000)
    
    perf.reset_network_conditions()
    page.locator("button[type='submit']").click()
    expect(page.locator(".oxd-table-body .oxd-table-row").first).to_be_visible(timeout=15000)
    
    png_path = "evidence/TC_PERF_NET_002_network_recovered.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"REAL PNG EVIDENCE SAVED: {png_path}")
