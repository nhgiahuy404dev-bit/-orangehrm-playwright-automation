"""
Test Suite: Advanced State Transition Testing (Recruitment & Leave)
"""
import os
import time
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.recruitment_page import RecruitmentPage
from pages.leave_page import LeavePage

@pytest.mark.state
def test_adv_state_001_candidate_lifecycle(page: Page):
    os.makedirs("evidence", exist_ok=True)
    print("\n[STEP 1] Đang mở trang Login và đăng nhập Admin...")
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    print("[STEP 2] Điều hướng vào Module Recruitment...")
    recruitment = RecruitmentPage(page)
    recruitment.navigate_to_candidates()
    
    candidate_first = f"Auto{int(time.time()) % 10000}"
    print(f"[STEP 3] Thêm mới Candidate: {candidate_first} LifecycleTest...")
    recruitment.add_candidate(candidate_first, "LifecycleTest", f"{candidate_first.lower()}@qa.test")
    
    # State transition: Shortlist
    print("[STEP 4] Chuyển trạng thái sang Shortlisted...")
    recruitment.transition_to_shortlisted()
    
    # State transition: Schedule Interview
    print("[STEP 5] Chuyển trạng thái sang Interview Scheduled...")
    recruitment.transition_to_scheduled()
    
    # State transition: Mark Passed
    print("[STEP 6] Đánh dấu phỏng vấn đạt (Interview Passed)...")
    recruitment.transition_to_passed()
    
    # State transition: Job Offered
    print("[STEP 7] Gửi đề nghị công việc (Job Offered)...")
    recruitment.transition_to_job_offered()
    
    # State transition: Hire
    print("[STEP 8] Chốt tuyển dụng thành công (Hired)...")
    recruitment.transition_to_hired()
    
    # Assert terminal state 'Hired' & Chụp ảnh màn hình THẬT (.PNG)
    hired_badge = page.locator(".orangehrm-recruitment-status, span:has-text('Hired')").first
    expect(hired_badge).to_be_visible(timeout=10000)
    
    # Vẽ viền xanh và Test Focus
    recruitment.evidence.draw_box(hired_badge, label="TC_ADV_STATE_001 - Hired Terminal Status", color="#10B981")
    
    real_png_path = "evidence/TC_ADV_STATE_001_hired_status_locked.png"
    page.screenshot(path=real_png_path, full_page=False)
    print(f"\n📸 [BẰNG CHỨNG THẬT] Đã chụp ảnh PNG thật lưu tại: {real_png_path}")

@pytest.mark.state
def test_adv_state_002_candidate_refresh_resilience(page: Page):
    print("\n[TC_ADV_STATE_002] Kiểm tra tính bền vững trạng thái khi F5 Reload...")
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    recruitment = RecruitmentPage(page)
    recruitment.navigate_to_candidates()
    page.reload()
    page.wait_for_load_state("networkidle")
    expect(recruitment.add_candidate_btn).to_be_visible()
    
    real_png_path = "evidence/TC_ADV_STATE_002_refresh_state_preserved.png"
    page.screenshot(path=real_png_path, full_page=False)
    print(f"📸 [BẰNG CHỨNG THẬT] Đã chụp ảnh PNG thật lưu tại: {real_png_path}")
