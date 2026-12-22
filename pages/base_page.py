from playwright.sync_api import Page, Locator
from utils.visual_evidence import capture_visual_evidence

class BasePage:
    """Base Page providing common navigation, interactions, and assertion helpers."""

    def __init__(self, page: Page, base_url: str = "https://opensource-demo.orangehrmlive.com"):
        self.page = page
        self.base_url = base_url
        self.user_dropdown = page.locator(".oxd-userdropdown-tab")
        self.logout_item = page.locator("a[href*='/auth/logout']")
        self.toast_message = page.locator(".oxd-toast")
        self.page_title = page.locator(".oxd-topbar-header-breadcrumb h6")

    def navigate_to(self, path: str = ""):
        target_url = f"{self.base_url}{path}"
        self.page.goto(target_url, wait_until="networkidle")

    def logout(self, tc_id: str = "TC-LOGOUT") -> str:
        capture_visual_evidence(self.page, tc_id, "before_logout_menu", self.user_dropdown)
        self.user_dropdown.click()
        self.logout_item.wait_for(state="visible")
        evidence = capture_visual_evidence(self.page, tc_id, "logout_menu_opened", self.logout_item)
        self.logout_item.click()
        self.page.wait_for_url("**/auth/login**")
        return evidence

    def select_custom_dropdown(self, dropdown_container: Locator, option_text: str):
        dropdown_container.click()
        option = self.page.locator("div[role='listbox'] span", has_text=option_text).first
        if not option.is_visible():
            option = self.page.locator(".oxd-select-option", has_text=option_text).first
        option.wait_for(state="visible")
        option.click()

    def select_autocomplete_option(self, input_locator: Locator, search_text: str, select_text: str = None):
        input_locator.fill(search_text)
        self.page.wait_for_timeout(1000)
        option = self.page.locator(".oxd-autocomplete-dropdown .oxd-autocomplete-option", has_text=select_text or search_text).first
        option.wait_for(state="visible", timeout=5000)
        option.click()
