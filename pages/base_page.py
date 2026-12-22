"""
Base Page Object providing common utilities and Playwright interactions for OrangeHRM.
"""
from playwright.sync_api import Page, Locator, expect


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate_to(self, url: str):
        self.page.goto(url, wait_until="domcontentloaded")

    def get_element(self, selector: str) -> Locator:
        return self.page.locator(selector)

    def click_element(self, selector: str):
        self.page.locator(selector).click()

    def fill_input(self, selector: str, text: str):
        loc = self.page.locator(selector)
        loc.fill(text)

    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).inner_text()

    def wait_for_visible(self, selector: str, timeout: float = 10000):
        self.page.locator(selector).wait_for(state="visible", timeout=timeout)

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()
