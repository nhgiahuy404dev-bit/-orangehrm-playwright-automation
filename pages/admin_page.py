from pages.base_page import BasePage

class AdminPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.admin_menu = page.get_by_role("link", name="Admin")
        self.add_button = page.get_by_role("button", name="Add")
        self.user_role_select = page.locator(".oxd-select-text").first
        self.emp_name_input = page.locator(".oxd-autocomplete-text-input input")
        self.status_select = page.locator(".oxd-select-text").nth(1)
        self.username_input = page.locator("div:has(label:has-text('Username')) input")
        self.password_input = page.locator("div:has(label:has-text('Password')) input").first
        self.confirm_password = page.locator("div:has(label:has-text('Confirm Password')) input")
        self.save_button = page.get_by_role("button", name="Save")
        self.search_button = page.get_by_role("button", name="Search")
        self.reset_button = page.get_by_role("button", name="Reset")
        self.already_exists_error = page.get_by_text("Already exists")
        self.table_rows = page.locator(".oxd-table-body .oxd-table-row")

    def navigate_to_admin(self):
        self.admin_menu.click()
        self.page.wait_for_url("**/admin/viewSystemUsers")

    def search_user(self, username: str):
        self.username_input.fill(username)
        self.search_button.click()

    def get_user_records(self):
        return self.table_rows
