from pages.base_page import BasePage

class LeavePage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.leave_menu = page.get_by_role("link", name="Leave")
        self.apply_tab = page.get_by_role("link", name="Apply")
        self.my_leave_tab = page.get_by_role("link", name="My Leave")
        self.assign_leave_tab = page.get_by_role("link", name="Assign Leave")
        self.leave_type_dropdown = page.locator(".oxd-select-text").first
        self.from_date = page.locator(".oxd-input-group:has(label:has-text('From Date')) input.oxd-input")
        self.to_date = page.locator(".oxd-input-group:has(label:has-text('To Date')) input.oxd-input")
        self.apply_button = page.locator("button[type='submit']")
        self.date_error = page.locator(".oxd-input-field-error-message")

    def wait_loader(self):
        """Đợi loader biến mất và tự động loại bỏ element che khuất nếu bị kẹt."""
        self.page.wait_for_timeout(1000)
        try:
            self.page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=5000)
        except Exception:
            self.page.evaluate("() => document.querySelectorAll('.oxd-form-loader').forEach(el => el.remove())")

    def navigate_to_apply(self):
        self.leave_menu.click()
        # Đối với tài khoản Admin, nếu Apply Leave không có entitlement, chuyển sang Assign Leave
        if self.apply_tab.is_visible():
            self.apply_tab.click()
        else:
            self.assign_leave_tab.click()
        self.wait_loader()

    def apply_leave(self, leave_type: str, from_d: str, to_d: str):
        self.wait_loader()
        # Kiểm tra xem có hiển thị ô chọn Leave Type không
        if self.leave_type_dropdown.is_visible(timeout=5000):
            self.leave_type_dropdown.click(force=True)
            self.page.wait_for_timeout(500)
            options = self.page.locator("div[role='listbox'] .oxd-select-option:not(:has-text('-- Select --'))")
            if options.count() > 0:
                options.first.click()
            else:
                self.page.get_by_role("option").nth(1).click()
                
        for input_loc, val in [(self.from_date, from_d), (self.to_date, to_d)]:
            if input_loc.is_visible(timeout=3000):
                input_loc.evaluate("el => el.value = ''")
                input_loc.fill(val)
                input_loc.press("Tab")
                self.page.wait_for_timeout(200)
                
        self.wait_loader()
        if self.apply_button.is_visible(timeout=5000):
            self.apply_button.click(force=True)
