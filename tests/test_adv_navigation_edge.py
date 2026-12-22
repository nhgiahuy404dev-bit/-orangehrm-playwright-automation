"""
Test Suite: Edge Cases & Browser Navigation Testing
"""
import pytest
from playwright.sync_api import BrowserContext, Page, expect
from pages.login_page import LoginPage

@pytest.mark.navigation
def test_adv_nav_001_multitab_session_revocation(context: BrowserContext):
    page1 = context.new_page()
    page2 = context.new_page()
    
    login1 = LoginPage(page1)
    login1.open()
    login1.login("Admin", "admin123")
    
    page2.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewSystemUsers")
    expect(page2.locator("h6:has-text('Admin')")).to_be_visible()
    
    # Logout in page 1
    page1.locator(".oxd-userdropdown-tab").click()
    page1.locator("a:has-text('Logout')").click()
    page1.wait_for_load_state("networkidle")
    
    # Trigger action in page 2
    page2.reload()
    expect(page2).to_have_url("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")

@pytest.mark.navigation
def test_adv_nav_003_direct_deeplink_route_guard(context: BrowserContext):
    clean_page = context.new_page()
    clean_page.goto("https://opensource-demo.orangehrmlive.com/web/index.php/admin/viewSystemUsers")
    expect(clean_page).to_have_url("https://opensource-demo.orangehrmlive.com/web/index.php/auth/login")
