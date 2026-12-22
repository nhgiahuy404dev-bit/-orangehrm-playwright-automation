"""
Test Suite: Advanced State Transition Testing (Recruitment & Leave)
"""
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.recruitment_page import RecruitmentPage
from pages.leave_page import LeavePage

@pytest.mark.state
def test_adv_state_001_candidate_lifecycle(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    recruitment = RecruitmentPage(page)
    recruitment.navigate_to_candidates()
    recruitment.add_candidate("AutoCandidate", "LifecycleTest", "autocandidate@qa.test")
    
    # State transitions
    recruitment.transition_to_shortlisted()
    recruitment.transition_to_scheduled()
    recruitment.transition_to_passed()
    recruitment.transition_to_job_offered()
    recruitment.transition_to_hired()
    
    # Assert terminal state 'Hired'
    expect(page.locator("text=Status: Hired, text=Hired").first).to_be_visible(timeout=8000)

@pytest.mark.state
def test_adv_state_002_candidate_refresh_resilience(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    recruitment = RecruitmentPage(page)
    recruitment.navigate_to_candidates()
    page.reload()
    page.wait_for_load_state("networkidle")
    expect(recruitment.add_candidate_btn).to_be_visible()

@pytest.mark.state
def test_adv_state_003_leave_status_sync(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    leave = LeavePage(page)
    leave.navigate_to_leave_list()
    leave.approve_first_pending()
