from pages.base_page import BasePage

class PimPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.pim_menu = page.get_by_role("link", name="PIM")
        self.add_button = page.get_by_role("button", name="Add")
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.save_button = page.get_by_role("button", name="Save")
        self.emp_id_input = page.locator(".oxd-grid-2 input.oxd-input").last
        self.emp_search_name = page.locator(".oxd-autocomplete-text-input input").first
        self.search_button = page.get_by_role("button", name="Search")
        self.table_body = page.locator(".oxd-table-body")
        self.required_msg = page.get_by_text("Required")
        self.license_input = page.locator("div:has(label:has-text('Driver\\'s License Number')) input")

    def navigate_to_pim(self):
        self.pim_menu.click()
        self.page.wait_for_url("**/pim/viewEmployeeList")

    def add_employee(self, fname: str, lname: str):
        self.add_button.click()
        self.first_name.fill(fname)
        self.last_name.fill(lname)
        self.save_button.click()

    def search_employee(self, name: str):
        self.emp_search_name.fill(name)
        self.page.wait_for_timeout(1000)
        self.page.keyboard.press("ArrowDown")
        self.page.keyboard.press("Enter")
        self.search_button.click()
