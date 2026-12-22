from playwright.sync_api import Page, Locator, expect

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def wait_for_network_idle(self):
        self.page.wait_for_load_state("networkidle")

    def get_toast_message(self) -> Locator:
        return self.page.locator(".oxd-toast-content--success")
