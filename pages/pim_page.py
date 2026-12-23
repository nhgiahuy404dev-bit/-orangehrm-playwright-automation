from pages.base_page import BasePage

class PimPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.pim_menu = page.get_by_role("link", name="PIM")
        self.add_button = page.get_by_role("button", name="Add")
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.save_button = page.get_by_role("button", name="Save")
        self.cancel_button = page.get_by_role("button", name="Cancel")
        self.emp_id_input = page.locator(".oxd-grid-2 input.oxd-input").last
        self.emp_search_id = page.locator(".oxd-form-row input.oxd-input").last
        self.search_button = page.get_by_role("button", name="Search")
        self.reset_button = page.get_by_role("button", name="Reset")
        self.table_body = page.locator(".oxd-table-body")
        self.table_rows = page.locator(".oxd-table-body .oxd-table-row")
        self.required_msg = page.get_by_text("Required")
        self.other_id_input = page.locator(".oxd-input-group:has(label:has-text('Other Id')) input.oxd-input")
        self.personal_details_header = page.locator(".orangehrm-edit-employee-content h6").first
        self.create_login_details_toggle = page.locator(".oxd-switch-input")

    def navigate_to_pim(self):
        self.pim_menu.click()
        self.page.wait_for_url("**/pim/viewEmployeeList")

    def add_employee(self, fname: str, lname: str, emp_id: str = None):
        self.add_button.click()
        self.first_name.fill(fname)
        self.last_name.fill(lname)
        if emp_id:
            self.emp_id_input.fill(emp_id)
        self.save_button.click()

    def search_by_id(self, emp_id: str):
        self.emp_search_id.fill(emp_id)
        self.search_button.click()
