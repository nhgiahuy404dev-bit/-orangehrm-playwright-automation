import pytest
from playwright.sync_api import sync_playwright, Page, BrowserContext

BASE_URL = "https://opensource-demo.orangehrmlive.com"

@pytest.fixture(scope="session")
def browser_context():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=300)
        context = browser.new_context(
            viewport={"width": 1366, "height": 768},
            base_url=BASE_URL
        )
        yield context
        context.close()
        browser.close()

@pytest.fixture(scope="function")
def page(browser_context: BrowserContext):
    """Mỗi test function sẽ dùng một tab Page riêng biệt sạch sẽ, tự động dọn dẹp khi xong."""
    page = browser_context.new_page()
    yield page
    page.close()
