"""
Comprehensive Test Suite for OrangeHRM using Playwright & Page Object Model.
Traceability: REQ-20261222-095753-46330e
Test Cases Covered:
- TC-LOGIN-001: Valid credentials login
- TC-LOGIN-002: Invalid credentials login
- TC-ADMIN-001: Search admin user
- TC-PIM-001: Search employee in PIM
- TC-LEAVE-001: Filter leave list
"""
import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.admin_page import AdminPage
from pages.pim_page import PimPage
from pages.leave_page import LeavePage


class TestOrangeHRMSuite:

    @pytest.mark.smoke
    @pytest.mark.login
    def test_tc_login_001_valid_login(self, page):
        """TC-LOGIN-001: Verify login with valid credentials."""
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)

        login_page.open()
        login_page.login("Admin", "admin123")

        assert dashboard_page.is_dashboard_displayed(), "Dashboard should be visible after valid login"

    @pytest.mark.regression
    @pytest.mark.login
    def test_tc_login_002_invalid_login(self, page):
        """TC-LOGIN-002: Verify error message displayed when logging in with invalid credentials."""
        login_page = LoginPage(page)

        login_page.open()
        login_page.login("Admin", "invalid_password")

        error_text = login_page.get_error_message()
        assert "Invalid credentials" in error_text, f"Expected 'Invalid credentials', got '{error_text}'"

    @pytest.mark.regression
    @pytest.mark.admin
    def test_tc_admin_001_search_admin_user(self, page):
        """TC-ADMIN-001: Search existing user in Admin module."""
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)
        admin_page = AdminPage(page)

        login_page.open()
        login_page.login("Admin", "admin123")
        assert dashboard_page.is_dashboard_displayed()

        dashboard_page.navigate_to_admin()
        admin_page.search_user_by_username("Admin")
        records_found = admin_page.get_records_found_text()
        assert "Record Found" in records_found or "Records Found" in records_found

    @pytest.mark.regression
    @pytest.mark.pim
    def test_tc_pim_001_search_employee(self, page):
        """TC-PIM-001: Verify PIM module navigation and search layout."""
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)
        pim_page = PimPage(page)

        login_page.open()
        login_page.login("Admin", "admin123")
        assert dashboard_page.is_dashboard_displayed()

        dashboard_page.navigate_to_pim()
        records_found = pim_page.get_records_found_text()
        assert "Record" in records_found

    @pytest.mark.regression
    @pytest.mark.leave
    def test_tc_leave_001_view_leave_list(self, page):
        """TC-LEAVE-001: Verify Leave module navigation and record search."""
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)
        leave_page = LeavePage(page)

        login_page.open()
        login_page.login("Admin", "admin123")
        assert dashboard_page.is_dashboard_displayed()

        dashboard_page.navigate_to_leave()
        assert leave_page.is_leave_module_displayed()
        leave_page.search_leave_records()
