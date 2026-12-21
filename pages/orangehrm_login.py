from playwright.sync_api import Page, expect


class OrangeHRMLoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_placeholder("Username")
        self.password = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.forgot_password_link = page.get_by_text("Forgot your password?")

    def open(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    def assert_loaded(self) -> None:
        assert "/auth/login" in self.page.url
        expect(self.username).to_be_visible()
        expect(self.password).to_be_visible()

    def submit_empty(self) -> None:
        self.login_button.click()

    def submit_credentials(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()

    def login(self, username: str, password: str) -> None:
        self.submit_credentials(username, password)

    def open_password_reset(self) -> None:
        self.forgot_password_link.click()

    def open_protected_dashboard(self, base_url: str) -> None:
        self.page.goto(
            f"{base_url}/web/index.php/dashboard/index",
            wait_until="domcontentloaded",
        )
