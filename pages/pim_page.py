"""
PIM Page Object for OrangeHRM Employee Management module.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class PimPage(BasePage):
    # Locators
    HEADER_TITLE = ".oxd-topbar-header-breadcrumb > h6"
    ADD_BUTTON = ".orangehrm-header-container button"
    FIRST_NAME_INPUT = "input[name='firstName']"
    LAST_NAME_INPUT = "input[name='lastName']"
    EMPLOYEE_ID_INPUT = ".oxd-grid-2 input.oxd-input"
    SAVE_BUTTON = "button[type='submit']"
    EMPLOYEE_SEARCH_NAME = ".oxd-autocomplete-text-input input"
    SEARCH_BUTTON = "button[type='submit']"
    RECORDS_FOUND_LABEL = ".orangehrm-horizontal-padding span.oxd-text--span"

    def __init__(self, page: Page):
        super().__init__(page)

    def click_add_employee(self):
        self.click_element(self.ADD_BUTTON)

    def create_employee(self, first_name: str, last_name: str):
        self.wait_for_visible(self.FIRST_NAME_INPUT)
        self.fill_input(self.FIRST_NAME_INPUT, first_name)
        self.fill_input(self.LAST_NAME_INPUT, last_name)
        self.click_element(self.SAVE_BUTTON)
        self.page.wait_for_load_state("networkidle")

    def search_employee(self, emp_name: str):
        self.wait_for_visible(self.EMPLOYEE_SEARCH_NAME)
        self.fill_input(self.EMPLOYEE_SEARCH_NAME, emp_name)
        self.click_element(self.SEARCH_BUTTON)
        self.page.wait_for_load_state("networkidle")

    def get_records_found_text(self) -> str:
        self.wait_for_visible(self.RECORDS_FOUND_LABEL)
        return self.get_text(self.RECORDS_FOUND_LABEL)
