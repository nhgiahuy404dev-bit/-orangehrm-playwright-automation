"""
Login Page Object for OrangeHRM application.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class LoginPage(BasePage):
    URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"

    # Locators
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = ".oxd-alert-content-text"
    REQUIRED_ERROR = ".oxd-input-field-error-message"
    LOGIN_TITLE = ".orangehrm-login-title"

    def __init__(self, page: Page):
        super().__init__(page)

    def open(self):
        self.navigate_to(self.URL)
        self.wait_for_visible(self.LOGIN_TITLE)

    def login(self, username: str, password: str):
        self.fill_input(self.USERNAME_INPUT, username)
        self.fill_input(self.PASSWORD_INPUT, password)
        self.click_element(self.LOGIN_BUTTON)

    def get_error_message(self) -> str:
        self.wait_for_visible(self.ERROR_ALERT)
        return self.get_text(self.ERROR_ALERT)

    def get_required_field_message(self) -> str:
        self.wait_for_visible(self.REQUIRED_ERROR)
        return self.get_text(self.REQUIRED_ERROR)
