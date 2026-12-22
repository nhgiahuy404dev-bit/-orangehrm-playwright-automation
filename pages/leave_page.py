"""
Leave Page Object for OrangeHRM Leave module.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class LeavePage(BasePage):
    # Locators
    HEADER_TITLE = ".oxd-topbar-header-breadcrumb > h6"
    APPLY_NAV_LINK = "a:has-text('Apply')"
    MY_LEAVE_NAV_LINK = "a:has-text('My Leave')"
    LEAVE_LIST_NAV_LINK = "a:has-text('Leave List')"
    SEARCH_BUTTON = "button[type='submit']"
    RECORDS_FOUND_LABEL = ".orangehrm-horizontal-padding span.oxd-text--span"

    def __init__(self, page: Page):
        super().__init__(page)

    def is_leave_module_displayed(self) -> bool:
        self.wait_for_visible(self.HEADER_TITLE)
        return "Leave" in self.get_text(self.HEADER_TITLE)

    def search_leave_records(self):
        self.wait_for_visible(self.SEARCH_BUTTON)
        self.click_element(self.SEARCH_BUTTON)
        self.page.wait_for_load_state("networkidle")

    def get_records_found_text(self) -> str:
        self.wait_for_visible(self.RECORDS_FOUND_LABEL)
        return self.get_text(self.RECORDS_FOUND_LABEL)
