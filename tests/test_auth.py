import pytest
from playwright.sync_api import expect
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from utils.visual_evidence import capture_visual_evidence

@pytest.mark.auth
class TestAuth:

    def test_tc_auth_001_valid_login(self, login_page: LoginPage, dashboard_page: DashboardPage):
        """TC-AUTH-001: Đăng nhập thành công với tài khoản Admin hợp lệ."""
        login_page.open()
        login_page.login("Admin", "admin123", tc_id="TC-AUTH-001")
        expect(dashboard_page.header_title).to_be_visible()
        expect(dashboard_page.header_title).to_have_text("Dashboard")
        capture_visual_evidence(
            login_page.page,
            tc_id="TC-AUTH-001",
            step_name="dashboard_verified",
            target_locator=dashboard_page.header_title,
            color="#10B981"
        )

    def test_tc_auth_002_invalid_password(self, login_page: LoginPage):
        """TC-AUTH-002: Đăng nhập thất bại khi nhập sai password."""
        login_page.open()
        login_page.login("Admin", "WrongPassword999", tc_id="TC-AUTH-002")
        expect(login_page.alert_invalid_credentials).to_be_visible()
        expect(login_page.alert_invalid_credentials).to_have_text("Invalid credentials")
        capture_visual_evidence(
            login_page.page,
            tc_id="TC-AUTH-002",
            step_name="invalid_credentials_alert",
            target_locator=login_page.alert_invalid_credentials,
            color="#10B981"
        )

    def test_tc_auth_003_empty_credentials_validation(self, login_page: LoginPage):
        """TC-AUTH-003: Bỏ trống cả Username và Password, kiểm tra inline error."""
        login_page.open()
        login_page.login("", "", tc_id="TC-AUTH-003")
        errors = login_page.required_field_errors
        expect(errors.first).to_be_visible()
        expect(errors.first).to_have_text("Required")
        capture_visual_evidence(
            login_page.page,
            tc_id="TC-AUTH-003",
            step_name="required_validation_errors",
            target_locator=errors.first,
            color="#10B981"
        )

    def test_tc_auth_004_logout_and_route_protection(self, login_page: LoginPage, dashboard_page: DashboardPage):
        """TC-AUTH-004: Đăng xuất và xác nhận bảo vệ route (Back button không thể vào lại)."""
        login_page.open()
        login_page.login("Admin", "admin123", tc_id="TC-AUTH-004")
        expect(dashboard_page.header_title).to_have_text("Dashboard")
        dashboard_page.logout(tc_id="TC-AUTH-004")
        expect(login_page.username_input).to_be_visible()
        login_page.page.go_back()
        login_page.page.wait_for_timeout(1000)
        expect(login_page.username_input).to_be_visible()
        capture_visual_evidence(
            login_page.page,
            tc_id="TC-AUTH-004",
            step_name="route_protected_redirect_login",
            target_locator=login_page.username_input,
            color="#10B981"
        )
