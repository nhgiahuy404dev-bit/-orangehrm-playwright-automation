from playwright.sync_api import Page, Locator
from pages.base_page import BasePage

class AdminPage(BasePage):
    """Page Object for OrangeHRM Admin Module (User Management)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.search_username_input = page.locator(".oxd-form-row input.oxd-input").first
        self.search_btn = page.locator("button[type='submit']")
        self.reset_btn = page.locator("button[type='button']", has_text="Reset")
        self.add_user_btn = page.locator("button", has_text="Add")
        self.table_rows = page.locator(".oxd-table-body .oxd-table-row")

        # Form Add User fields
        self.user_role_dropdown = page.locator(".oxd-select-wrapper").first
        self.status_dropdown = page.locator(".oxd-select-wrapper").nth(1)
        self.employee_name_input = page.locator(".oxd-autocomplete-text-input input")
        self.username_input = page.locator(".oxd-form-row").nth(1).locator("input.oxd-input")
        self.password_input = page.locator("input[type='password']").first
        self.confirm_password_input = page.locator("input[type='password']").nth(1)
        self.save_btn = page.locator("button[type='submit']", has_text="Save")
        self.field_error_msg = page.locator(".oxd-input-field-error-message")

    def open(self):
        self.navigate_to("/web/index.php/admin/viewSystemUsers")
        self.search_username_input.wait_for(state="visible")

    def search_user(self, username: str):
        self.search_username_input.fill(username)
        self.search_btn.click()
        self.page.wait_for_timeout(1500)

    def reset_search(self):
        self.reset_btn.click()
        self.page.wait_for_timeout(1000)

    def fill_new_user_form(self, role: str, emp_name: str, status: str, username: str, password: str, confirm_pass: str):
        self.select_custom_dropdown(self.user_role_dropdown, role)
        self.select_autocomplete_option(self.employee_name_input, emp_name)
        self.select_custom_dropdown(self.status_dropdown, status)
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.confirm_password_input.fill(confirm_pass)
