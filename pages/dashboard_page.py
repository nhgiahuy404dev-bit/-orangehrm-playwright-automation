"""
Dashboard Page Object for OrangeHRM application.
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class DashboardPage(BasePage):
    # Locators
    HEADER_TITLE = ".oxd-topbar-header-breadcrumb > h6"
    USER_DROPDOWN = ".oxd-userdropdown-name"
    LOGOUT_LINK = "a[href='/web/index.php/auth/logout']"
    SIDEBAR_ADMIN = "a[href*='viewAdminModule']"
    SIDEBAR_PIM = "a[href*='viewPimModule']"
    SIDEBAR_LEAVE = "a[href*='viewLeaveModule']"

    def __init__(self, page: Page):
        super().__init__(page)

    def is_dashboard_displayed(self) -> bool:
        self.wait_for_visible(self.HEADER_TITLE)
        return self.get_text(self.HEADER_TITLE).strip() == "Dashboard"

    def navigate_to_admin(self):
        self.click_element(self.SIDEBAR_ADMIN)

    def navigate_to_pim(self):
        self.click_element(self.SIDEBAR_PIM)

    def navigate_to_leave(self):
        self.click_element(self.SIDEBAR_LEAVE)

    def logout(self):
        self.click_element(self.USER_DROPDOWN)
        self.click_element(self.LOGOUT_LINK)
