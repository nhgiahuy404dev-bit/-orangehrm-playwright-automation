import pytest
from playwright.sync_api import sync_playwright
from utils.visual_evidence import VisualEvidenceHelper
from pages.login_page import LoginPage

@pytest.fixture(scope="session")
def browser_context_args():
    return {
        "viewport": {"width": 1440, "height": 900},
        "ignore_https_errors": True
    }

@pytest.fixture(scope="function")
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=400)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        yield page
        context.close()
        browser.close()

@pytest.fixture(scope="function")
def evidence(page):
    return VisualEvidenceHelper(page, evidence_dir="evidence")

@pytest.fixture(scope="function")
def authenticated_page(page, evidence):
    login_page = LoginPage(page)
    login_page.navigate()
    login_page.login("Admin", "admin123")
    page.wait_for_url("**/dashboard/index")
    return page
