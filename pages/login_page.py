from playwright.sync_api import Page
from pages.base_page import BasePage
from utils.visual_evidence import capture_visual_evidence

class LoginPage(BasePage):
    """Page Object for OrangeHRM Authentication / Login Page."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.username_input = page.locator("input[name='username']")
        self.password_input = page.locator("input[name='password']")
        self.login_button = page.locator("button[type='submit']")
        self.alert_invalid_credentials = page.locator(".oxd-alert-content-text")
        self.required_field_errors = page.locator(".oxd-input-field-error-message")

    def open(self):
        """Mở trang đăng nhập an toàn, nếu đã đăng nhập rồi thì logout ra trước."""
        current_url = self.page.url
        if "dashboard" in current_url:
            # Đang ở Dashboard thì logout ra
            self.navigate_to("/web/index.php/auth/logout")
            self.page.wait_for_url("**/auth/login**", timeout=10000)
        else:
            self.navigate_to("/web/index.php/auth/login")
            
        self.username_input.wait_for(state="visible", timeout=15000)

    def login(self, username: str, password: str, tc_id: str = "TC-AUTH-001"):
        if username:
            self.username_input.fill(username)
        if password:
            self.password_input.fill(password)
        capture_visual_evidence(self.page, tc_id, "filled_credentials", self.login_button, color="#E11D48")
        self.login_button.click()

    def get_error_message(self) -> str:
        self.alert_invalid_credentials.wait_for(state="visible", timeout=5000)
        return self.alert_invalid_credentials.inner_text().strip()
