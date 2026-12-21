import re

from playwright.sync_api import Page, expect

from pages.orangehrm_login import OrangeHRMLoginPage


LOGIN_URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
BASE_URL = "https://opensource-demo.orangehrmlive.com"


def test_login_page_loads(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    login_page.assert_loaded()
    capture_evidence("login-page")


def test_empty_login_validation(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    login_page.submit_empty()
    expect(page.get_by_text("Required").first).to_be_visible()
    expect(page.get_by_text("Required")).to_have_count(2)
    capture_evidence("empty-validation")


def test_password_is_masked(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    expect(login_page.password).to_have_attribute("type", "password")
    capture_evidence("password-masked")


def test_password_reset_page_opens_without_submitting(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    login_page.open_password_reset()
    expect(page).to_have_url(
        re.compile(r".*/web/index.php/auth/requestPasswordResetCode$")
    )
    expect(page.get_by_role("heading", name="Reset Password")).to_be_visible()
    expect(page.get_by_role("button", name="Reset Password")).to_be_visible()
    capture_evidence("password-reset-page")


def test_protected_dashboard_redirects_when_logged_out(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open_protected_dashboard(BASE_URL)
    expect(page).to_have_url(re.compile(r".*/web/index.php/auth/login$"))
    login_page.assert_loaded()
    capture_evidence("protected-route-redirect")


def test_login_layout_fits_mobile_viewport(page: Page, capture_evidence):
    page.set_viewport_size({"width": 390, "height": 844})
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    login_page.assert_loaded()
    has_horizontal_overflow = page.evaluate(
        "document.documentElement.scrollWidth > document.documentElement.clientWidth"
    )
    assert has_horizontal_overflow is False
    expect(login_page.login_button).to_be_visible()
    capture_evidence("mobile-layout")


def test_unknown_account_is_rejected_once(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    login_page.submit_credentials("qa-invalid-user-automation", "not-a-real-password")
    expect(page.get_by_text("Invalid credentials")).to_be_visible(timeout=15000)
    expect(page).to_have_url(re.compile(r".*/web/index.php/auth/login$"))
    capture_evidence("invalid-credentials")


def test_valid_demo_login(page: Page, capture_evidence):
    login_page = OrangeHRMLoginPage(page)
    login_page.open(LOGIN_URL)
    expect(page.get_by_text("Username : Admin")).to_be_visible()
    expect(page.get_by_text("Password : admin123")).to_be_visible()
    login_page.login("Admin", "admin123")
    expect(page).to_have_url(re.compile(r".*/web/index.php/dashboard/index$"))
    expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
    capture_evidence("valid-login-dashboard")
