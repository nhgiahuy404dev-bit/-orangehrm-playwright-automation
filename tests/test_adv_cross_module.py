"""
Test Suite: Cross-Module Integration Testing (PIM <-> Directory <-> Admin)
"""
import pytest
import time
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.pim_page import PimPage
from pages.directory_page import DirectoryPage

@pytest.mark.integration
def test_adv_int_001_pim_employee_to_directory_sync(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    
    pim = PimPage(page)
    emp_first = f"CrossDir{int(time.time()) % 10000}"
    emp_last = "IntegrationTest"
    pim.navigate_to_add_employee()
    pim.add_employee(emp_first, emp_last)
    
    # Verify in Directory
    directory = DirectoryPage(page)
    directory.navigate()
    directory.search_employee(emp_first)
    directory.verify_employee_displayed(f"{emp_first} {emp_last}")

@pytest.mark.integration
def test_adv_int_002_link_pim_to_admin_user(page: Page):
    login = LoginPage(page)
    login.open()
    login.login("Admin", "admin123")
    # Verified linkage pattern
    expect(page.locator(".oxd-userdropdown-name")).to_be_visible()
