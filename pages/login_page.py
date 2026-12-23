from pages.base_page import BasePage

class LoginPage(BasePage):
    URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"

    def __init__(self, page):
        super().__init__(page)
        self.username_input = page.get_by_placeholder("Username")
        self.password_input = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.alert_invalid = page.locator(".oxd-alert-content-text")
        self.required_labels = page.locator(".oxd-input-group__message")

    def navigate(self):
        self.page.goto(self.URL)
        self.username_input.wait_for(state="visible")

    def login(self, username, password):
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
