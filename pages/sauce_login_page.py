from playwright.sync_api import Page, expect

class SauceLoginPage:
    URL = "https://www.saucedemo.com/"

    def __init__(self, page: Page):
        self.page = page
        self.username_input = page.locator('[data-test="username"]')
        self.password_input = page.locator('[data-test="password"]')
        self.login_button = page.locator('[data-test="login-button"]')
        self.error_message = page.locator('[data-test="error"]')
        self.error_button = page.locator('.error-button')

    def navigate(self):
        self.page.goto(self.URL, wait_until="networkidle", timeout=30000)

    def login(self, username: str, password: str):
        if username:
            self.username_input.fill(username)
        else:
            self.username_input.fill("")

        if password:
            self.password_input.fill(password)
        else:
            self.password_input.fill("")

        self.login_button.click()
