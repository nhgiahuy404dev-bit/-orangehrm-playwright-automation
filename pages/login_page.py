"""
OrangeHRM Login Page Object Model.
Encapsulates all auth locators, assertions, and user actions.
"""
from playwright.sync_api import Locator, Page, expect
from utils.visual_helpers import VisualHelper

class LoginPage:
    URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"
    DASHBOARD_URL_PATTERN = ".*/web/index.php/dashboard/index"

    def __init__(self, page: Page):
        self.page = page
        self.username_input = page.get_by_placeholder("Username")
        self.password_input = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.alert_box = page.get_by_role("alert")
        self.forgot_password_link = page.get_by_text("Forgot your password?")
        
        self.dashboard_heading = page.get_by_role("heading", name="Dashboard")
        self.user_dropdown = page.locator(".oxd-userdropdown-tab")
        self.logout_menu_item = page.get_by_role("menuitem", name="Logout")

    def load(self):
        self.page.goto(self.URL, wait_until="domcontentloaded")
        expect(self.login_button).to_be_visible()

    def login(self, username: str, password: str, test_id: str = ""):
        expect(self.username_input).to_be_visible()
        if username:
            VisualHelper.test_focus(self.username_input)
            self.username_input.fill(username)
        else:
            self.username_input.clear()

        if password:
            VisualHelper.test_focus(self.password_input)
            self.password_input.fill(password)
        else:
            self.password_input.clear()

        if test_id:
            VisualHelper.draw_box(self.login_button, color="#FF9800")
            VisualHelper.capture_evidence(self.page, test_id, "credentials_filled")

        self.login_button.click()

    def get_field_error(self, field_name: str) -> str:
        group = self.page.locator(".oxd-input-group").filter(has_text=field_name)
        error_msg = group.locator(".oxd-input-field-error-message")
        expect(error_msg).to_be_visible()
        VisualHelper.draw_box(error_msg, color="#F44336")
        return error_msg.text_content().strip()

    def assert_dashboard_visible(self, test_id: str = ""):
        expect(self.page).to_have_url(self.DASHBOARD_URL_PATTERN)
        expect(self.dashboard_heading).to_be_visible()
        expect(self.user_dropdown).to_be_visible()
        if test_id:
            VisualHelper.draw_box(self.dashboard_heading, color="#4CAF50")
            VisualHelper.capture_evidence(self.page, test_id, "dashboard_verified")

    def logout(self, test_id: str = ""):
        self.user_dropdown.click()
        self.logout_menu_item.click()
        expect(self.login_button).to_be_visible()
        if test_id:
            VisualHelper.draw_box(self.login_button, color="#4CAF50")
            VisualHelper.capture_evidence(self.page, test_id, "logged_out_successfully")
