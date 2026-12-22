import os
import pytest
from playwright.sync_api import sync_playwright, Page, BrowserContext

BASE_URL = "https://opensource-demo.orangehrmlive.com"

@pytest.fixture(scope="session")
def browser_context():
    # Kiểm tra môi trường: nếu chạy trên GitHub Actions (CI=true) thì dùng headless=True
    # Nếu chạy trên máy tính cá nhân thì dùng headless=False để hiển thị cửa sổ trực quan
    is_ci = os.getenv("CI", "false").lower() == "true"
    headless_mode = is_ci or os.getenv("HEADLESS", "false").lower() == "true"
    slow_motion = 0 if is_ci else 300

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless_mode,
            slow_mo=slow_motion,
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"] if is_ci else []
        )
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
