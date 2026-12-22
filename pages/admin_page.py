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
        self.reset_button = page.get_by_role("button", name="Reset")
        self.already_exists_error = page.get_by_text("Already exists")
