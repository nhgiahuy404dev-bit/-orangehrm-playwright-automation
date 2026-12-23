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

    def apply_leave(self, leave_type: str, from_d: str, to_d: str):
        self.leave_type_dropdown.click()
        self.page.wait_for_timeout(500)
        options = self.page.locator("div[role='listbox'] .oxd-select-option:not(:has-text('-- Select --'))")
        if options.count() > 0:
            options.first.click()
        else:
            self.page.get_by_role("option").nth(1).click()
            
        # Xóa sạch ô date trước khi điền để tránh bị dính chuỗi ghép
        self.from_date.click()
        self.page.keyboard.press("Control+A")
        self.page.keyboard.press("Backspace")
        self.from_date.fill(from_d)
        
        self.to_date.click()
        self.page.keyboard.press("Control+A")
        self.page.keyboard.press("Backspace")
        self.to_date.fill(to_d)
        
        self.apply_button.click()
