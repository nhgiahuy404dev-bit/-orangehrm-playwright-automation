from playwright.sync_api import Page, Locator
from pages.base_page import BasePage

class DashboardPage(BasePage):
    """Page Object for OrangeHRM Dashboard Page."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.header_title = page.locator(".oxd-topbar-header-breadcrumb h6")
        self.quick_launch_card = page.locator(".orangehrm-dashboard-widget", has_text="Quick Launch")
        self.assign_leave_btn = page.locator("button[title='Assign Leave']")
        self.time_at_work_card = page.locator(".orangehrm-dashboard-widget", has_text="Time at Work")
        self.my_actions_card = page.locator(".orangehrm-dashboard-widget", has_text="My Actions")
        self.buzz_latest_posts_card = page.locator(".orangehrm-dashboard-widget", has_text="Buzz Latest Posts")

    def open(self):
        self.navigate_to("/web/index.php/dashboard/index")
        self.header_title.wait_for(state="visible")

    def get_all_dashboard_widgets(self) -> Locator:
        return self.page.locator(".orangehrm-dashboard-widget")

    def click_quick_launch_assign_leave(self):
        self.assign_leave_btn.wait_for(state="visible")
        self.assign_leave_btn.click()
