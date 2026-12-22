"""
Admin Page Object for OrangeHRM Admin / User Management module.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class AdminPage(BasePage):
    # Locators
    HEADER_TITLE = ".oxd-topbar-header-breadcrumb > h6"
    USERNAME_SEARCH_INPUT = ".oxd-form-row input.oxd-input"
    SEARCH_BUTTON = "button[type='submit']"
    RESET_BUTTON = "button[type='reset']"
    RECORDS_FOUND_LABEL = ".orangehrm-horizontal-padding span.oxd-text--span"
    USER_TABLE_ROWS = ".oxd-table-body .oxd-table-card"

    def __init__(self, page: Page):
        super().__init__(page)

    def search_user_by_username(self, username: str):
        self.wait_for_visible(self.USERNAME_SEARCH_INPUT)
        self.fill_input(self.USERNAME_SEARCH_INPUT, username)
        self.click_element(self.SEARCH_BUTTON)
        self.page.wait_for_load_state("networkidle")

    def get_records_found_text(self) -> str:
        self.wait_for_visible(self.RECORDS_FOUND_LABEL)
        return self.get_text(self.RECORDS_FOUND_LABEL)

    def get_user_count(self) -> int:
        return self.page.locator(self.USER_TABLE_ROWS).count()
