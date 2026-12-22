from playwright.sync_api import Page, Locator
from pages.base_page import BasePage

class PimPage(BasePage):
    """Page Object for OrangeHRM PIM Module."""

    def __init__(self, page: Page):
        super().__init__(page)
        # Add Employee fields
        self.first_name_input = page.locator("input[name='firstName']")
        self.middle_name_input = page.locator("input[name='middleName']")
        self.last_name_input = page.locator("input[name='lastName']")
        self.employee_id_input = page.locator(".oxd-grid-2 input.oxd-input").last
        self.create_login_details_toggle = page.locator(".oxd-switch-input")
        self.username_input = page.locator(".oxd-form-row").nth(2).locator("input.oxd-input")
        self.password_input = page.locator("input[type='password']").first
        self.confirm_password_input = page.locator("input[type='password']").nth(1)
        self.save_btn = page.locator("button[type='submit']", has_text="Save")

        # Employee List search fields
        self.search_emp_id_input = page.locator(".oxd-form-row input.oxd-input").last
        self.search_emp_name_input = page.locator(".oxd-autocomplete-text-input input").first
        self.search_btn = page.locator("button[type='submit']")
        self.table_rows = page.locator(".oxd-table-body .oxd-table-row")
        self.personal_details_header = page.locator(".orangehrm-edit-employee-content h6", has_text="Personal Details")

    def open_add_employee(self):
        self.navigate_to("/web/index.php/pim/addEmployee")
        self.first_name_input.wait_for(state="visible")

    def open_employee_list(self):
        self.navigate_to("/web/index.php/pim/viewEmployeeList")
        self.search_btn.wait_for(state="visible")

    def fill_add_employee_basic(self, first_name: str, last_name: str, middle_name: str = ""):
        self.first_name_input.fill(first_name)
        if middle_name:
            self.middle_name_input.fill(middle_name)
        self.last_name_input.fill(last_name)

    def search_by_employee_id(self, emp_id: str):
        self.search_emp_id_input.fill(emp_id)
        self.search_btn.click()
        self.page.wait_for_timeout(1500)
