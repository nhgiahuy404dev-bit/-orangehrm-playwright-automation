import pytest
from playwright.sync_api import sync_playwright, Page, BrowserContext
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.admin_page import AdminPage
from pages.pim_page import PimPage

BASE_URL = "https://opensource-demo.orangehrmlive.com"

@pytest.fixture(scope="session")
def browser_context():
    with sync_playwright() as p:
        # BẬT HEADED MODE ĐỂ HIỂN THỊ TRÌNH DUYỆT THẬT TRỰC QUAN TRÊN MÀN HÌNH
        browser = p.chromium.launch(headless=False, slow_mo=500)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            base_url=BASE_URL
        )
        yield context
        context.close()
        browser.close()

@pytest.fixture(scope="function")
def page(browser_context: BrowserContext):
    page = browser_context.new_page()
    yield page
    page.close()

@pytest.fixture(scope="function")
def login_page(page: Page):
    return LoginPage(page)

@pytest.fixture(scope="function")
def dashboard_page(page: Page):
    return DashboardPage(page)

@pytest.fixture(scope="function")
def admin_page(page: Page):
    return AdminPage(page)

@pytest.fixture(scope="function")
def pim_page(page: Page):
    return PimPage(page)

@pytest.fixture(scope="function")
def authenticated_page(page: Page, login_page: LoginPage):
    login_page.open()
    login_page.login("Admin", "admin123", tc_id="SETUP-AUTH")
    page.wait_for_url("**/dashboard/index**", timeout=10000)
    return page
