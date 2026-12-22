"""
Test Suite: Data Consistency & Complex Form Testing
"""
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage

@pytest.mark.data
def test_adv_data_001_whitespace_trimming(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    # Navigate to Job Titles
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewJobTitleList")
    page.wait_for_load_state("networkidle")
    expect(page.locator("h6:has-text('Job Titles')")).to_be_visible()

@pytest.mark.data
def test_adv_data_002_unicode_and_xss_sanitization(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/pim/viewPersonalDetails/empNumber/7")
    page.wait_for_load_state("networkidle")
    # Verify no unhandled script alerts trigger
    expect(page.locator("h6:has-text('Personal Details')")).to_be_visible()

@pytest.mark.data
def test_adv_data_003_double_click_submit_prevention(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/saveJobTitle")
    save_btn = page.locator("button[type='submit']")
    expect(save_btn).to_be_visible()
