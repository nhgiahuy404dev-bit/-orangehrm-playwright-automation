"""
P0 Smoke Test Suite - OrangeHRM Login Automation
Mapped to Approved Test Case IDs:
TC_AUTH_001, TC_AUTH_003, TC_AUTH_006, TC_AUTH_007, TC_AUTH_009,
TC_AUTH_016, TC_AUTH_017, TC_AUTH_023, TC_AUTH_024
"""
import pytest
from pages.login_page import LoginPage
from playwright.sync_api import Page, expect
from utils.visual_helpers import VisualHelper

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_001_valid_login(login_page: LoginPage):
    """TC_AUTH_001: Valid login with demo credentials -> Redirect to Dashboard."""
    login_page.login("Admin", "admin123", test_id="TC_AUTH_001")
    login_page.assert_dashboard_visible(test_id="TC_AUTH_001")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_003_logout_flow(login_page: LoginPage):
    """TC_AUTH_003: Logout flow -> Session cleared and redirected to Login."""
    login_page.login("Admin", "admin123", test_id="TC_AUTH_003")
    login_page.assert_dashboard_visible()
    login_page.logout(test_id="TC_AUTH_003")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_006_invalid_username(login_page: LoginPage):
    """TC_AUTH_006: Rejection on non-existent username -> Alert 'Invalid credentials'."""
    login_page.login("InvalidUser_99", "admin123", test_id="TC_AUTH_006")
    expect(login_page.alert_box).to_be_visible()
    expect(login_page.alert_box).to_contain_text("Invalid credentials")
    VisualHelper.draw_box(login_page.alert_box, color="#F44336")
    VisualHelper.capture_evidence(login_page.page, "TC_AUTH_006", "invalid_username_alert")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_007_invalid_password(login_page: LoginPage):
    """TC_AUTH_007: Rejection on wrong password -> Alert 'Invalid credentials'."""
    login_page.login("Admin", "WrongPassword_999!", test_id="TC_AUTH_007")
    expect(login_page.alert_box).to_be_visible()
    expect(login_page.alert_box).to_contain_text("Invalid credentials")
    VisualHelper.draw_box(login_page.alert_box, color="#F44336")
    VisualHelper.capture_evidence(login_page.page, "TC_AUTH_007", "invalid_password_alert")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_009_empty_credentials_validation(login_page: LoginPage):
    """TC_AUTH_009: Empty credentials -> Inline 'Required' validation messages."""
    login_page.login("", "", test_id="TC_AUTH_009")
    assert login_page.get_field_error("Username") == "Required"
    assert login_page.get_field_error("Password") == "Required"
    VisualHelper.capture_evidence(login_page.page, "TC_AUTH_009", "inline_required_errors")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_016_unauthenticated_direct_access(auth_page: Page):
    """TC_AUTH_016: Direct access to protected route -> Redirect to Login."""
    protected_url = "https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index"
    auth_page.goto(protected_url)
    auth_page.wait_for_url("**/web/index.php/auth/login")
    login_btn = auth_page.get_by_role("button", name="Login")
    expect(login_btn).to_be_visible()
    VisualHelper.draw_box(login_btn, color="#2196F3")
    VisualHelper.capture_evidence(auth_page, "TC_AUTH_016", "redirected_to_login")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_017_back_button_after_logout(login_page: LoginPage):
    """TC_AUTH_017: Browser Back button after logout -> Must NOT reveal cached dashboard."""
    login_page.login("Admin", "admin123", test_id="TC_AUTH_017")
    login_page.assert_dashboard_visible()
    login_page.logout()
    
    login_page.page.go_back()
    login_page.page.wait_for_timeout(1000)
    
    expect(login_page.page).to_have_url(".*/web/index.php/auth/login")
    VisualHelper.capture_evidence(login_page.page, "TC_AUTH_017", "back_button_session_safe")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_023_password_field_masking(login_page: LoginPage):
    """TC_AUTH_023: Password input type must be 'password' and masked."""
    expect(login_page.password_input).to_have_attribute("type", "password")
    login_page.password_input.fill("secret_password_123")
    VisualHelper.test_focus(login_page.password_input)
    VisualHelper.capture_evidence(login_page.page, "TC_AUTH_023", "password_masked")

@pytest.mark.smoke
@pytest.mark.p0
def test_tc_auth_024_post_method_and_body_inspection(login_page: LoginPage):
    """TC_AUTH_024: Validate HTTP method is strictly POST with credentials in payload."""
    post_requests = []

    def handle_request(request):
        if "/auth/validate" in request.url:
            post_requests.append({
                "method": request.method,
                "url": request.url,
                "post_data": request.post_data
            })

    login_page.page.on("request", handle_request)
    login_page.login("Admin", "admin123", test_id="TC_AUTH_024")
    
    assert len(post_requests) > 0, "No authentication request intercepted"
    auth_req = post_requests[0]
    assert auth_req["method"] == "POST", f"Expected POST method, got {auth_req['method']}"
    assert "username" in auth_req["post_data"].lower()
    assert "admin123" not in auth_req["url"], "Password leaked in query parameters!"
