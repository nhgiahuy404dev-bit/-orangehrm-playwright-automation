from pages.base_page import BasePage

class LeavePage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.leave_menu = page.get_by_role("link", name="Leave")
        self.apply_tab = page.get_by_role("link", name="Apply")
        self.my_leave_tab = page.get_by_role("link", name="My Leave")
        self.leave_type_dropdown = page.locator(".oxd-select-text").first
        self.from_date = page.locator(".oxd-input-group:has(label:has-text('From Date')) input.oxd-input")
        self.to_date = page.locator(".oxd-input-group:has(label:has-text('To Date')) input.oxd-input")
        self.apply_button = page.get_by_role("button", name="Apply")
        self.date_error = page.locator(".oxd-input-field-error-message")

    def navigate_to_apply(self):
        self.leave_menu.click()
        self.apply_tab.click()
        # Chờ spinner oxd-form-loader biến mất hoàn toàn
        self.page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=15000)

    def apply_leave(self, leave_type: str, from_d: str, to_d: str):
        # Chờ form ổn định trước khi thao tác
        self.page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=15000)
        self.leave_type_dropdown.wait_for(state="visible", timeout=10000)
        self.leave_type_dropdown.click()
        self.page.wait_for_timeout(400)
        options = self.page.locator("div[role='listbox'] .oxd-select-option:not(:has-text('-- Select --'))")
        if options.count() > 0:
            options.first.click()
        else:
            self.page.get_by_role("option").nth(1).click()
            
        for input_loc, val in [(self.from_date, from_d), (self.to_date, to_d)]:
            input_loc.wait_for(state="visible", timeout=5000)
            input_loc.evaluate("el => el.value = ''")
            input_loc.fill(val)
            input_loc.press("Tab")
            self.page.wait_for_timeout(200)
            
        self.page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=10000)
        self.apply_button.wait_for(state="visible", timeout=10000)
        self.apply_button.click()
