"""
Test Suite: Browser Memory & Endurance Testing (TC_PERF_MEM_001..002)
"""
import os
import json
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from utils.performance_metrics import PerformanceMetricsCollector

@pytest.mark.endurance
def test_tc_perf_mem_001_heap_growth_across_navigations(page: Page):
    """TC_PERF_MEM_001: Giám sát tăng trưởng JS Heap qua 10 vòng lặp điều hướng liên tục."""
    os.makedirs("evidence", exist_ok=True)
    perf = PerformanceMetricsCollector(page)
    
    if "dashboard" not in page.url:
        login = LoginPage(page)
        login.open()
        login.login("Admin", "admin123")
        page.wait_for_url("**/dashboard/index**", timeout=15000)
    
    print("\n[MEM_STEP 1] Ép Garbage Collection và đo bộ nhớ ban đầu (Baseline)...")
    perf.force_garbage_collection()
    initial_metrics = perf.get_browser_memory_metrics()
    print(f"📊 Baseline JS Heap: {initial_metrics['js_heap_used_mb']} MB (DOM Nodes: {initial_metrics['nodes_count']})")
    
    iterations = 10
    modules = [
        "https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewSystemUsers",
        "https://opensource-demo.orangehrmlive.com/web/index.php/pim/viewEmployeeList",
        "https://opensource-demo.orangehrmlive.com/web/index.php/leave/viewLeaveList",
        "https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index"
    ]
    
    print(f"[MEM_STEP 2] Thực hiện {iterations} vòng lặp điều hướng liên tục...")
    for i in range(1, iterations + 1):
        target = modules[i % len(modules)]
        page.goto(target, wait_until="networkidle")
        if i % 3 == 0:
            m = perf.get_browser_memory_metrics()
            print(f"   ➔ Vòng {i}/{iterations} | Heap: {m['js_heap_used_mb']} MB | Nodes: {m['nodes_count']}")
            
    print("[MEM_STEP 3] Ép Garbage Collection sau chuỗi điều hướng và đo bộ nhớ cuối cùng...")
    perf.force_garbage_collection()
    final_metrics = perf.get_browser_memory_metrics()
    
    heap_delta = round(final_metrics["js_heap_used_mb"] - initial_metrics["js_heap_used_mb"], 2)
    growth_rate = round((heap_delta / max(0.1, initial_metrics["js_heap_used_mb"])) * 100, 2)
    
    print("=" * 60)
    print(f"📊 KẾT QUẢ ĐO BỘ NHỚ RAM (JS HEAP):")
    print(f"   - Ban đầu: {initial_metrics['js_heap_used_mb']} MB")
    print(f"   - Kết thúc: {final_metrics['js_heap_used_mb']} MB")
    print(f"   - Mức tăng trưởng: {heap_delta} MB ({growth_rate}%)")
    print("=" * 60)
    
    png_path = "evidence/TC_PERF_MEM_001_memory_endurance.png"
    page.screenshot(path=png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã lưu ảnh PNG thật: {png_path}")
    
    with open("evidence/TC_PERF_MEM_001_heap_metrics.json", "w", encoding="utf-8") as f:
        json.dump({
            "initial": initial_metrics,
            "final": final_metrics,
            "delta_mb": heap_delta,
            "growth_rate_pct": growth_rate
        }, f, indent=2)
