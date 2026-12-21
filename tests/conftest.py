"""
Pytest fixtures: Playwright Browser Context, Page initialization, and Visual Tracing.
"""
import pytest
from pages.login_page import LoginPage
from playwright.sync_api import Browser, BrowserContext, Page

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
    }

@pytest.fixture
def auth_page(context: BrowserContext) -> Page:
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = context.new_page()
    yield page
    context.tracing.stop(path="evidence/traces/trace.zip")

@pytest.fixture
def login_page(auth_page: Page) -> LoginPage:
    lp = LoginPage(auth_page)
    lp.load()
    return lp
