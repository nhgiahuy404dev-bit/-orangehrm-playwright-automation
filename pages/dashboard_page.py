from pages.base_page import BasePage

class DashboardPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.header_title = page.locator(".oxd-topbar-header-breadcrumb h6")
        self.user_dropdown = page.locator(".oxd-userdropdown-tab")
        self.sidebar_nav = page.locator(".oxd-sidepanel-body")
        self.dashboard_menu = page.get_by_role("link", name="Dashboard")
        self.sidebar_toggle = page.locator(".oxd-main-menu-button")
        self.menu_items = page.locator(".oxd-main-menu-item")
        self.quick_launch_cards = page.locator(".orangehrm-quick-launch-card")

    def is_dashboard_displayed(self) -> bool:
        return self.header_title.is_visible() and "Dashboard" in self.header_title.text_content()
