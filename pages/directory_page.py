"""
DirectoryPage: Tra cứu thẻ thông tin nhân viên, phục vụ kịch bản Cross-Module Integration với PIM
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.visual_evidence import VisualEvidenceHelper

class DirectoryPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.evidence = VisualEvidenceHelper(page)
        self.directory_menu = page.locator("nav a:has-text('Directory')")
        self.search_name_input = page.locator("input[placeholder='Type for hints...']").first
        self.search_btn = page.locator("button[type='submit']")
        self.reset_btn = page.locator("button:has-text('Reset')")
        self.card_header = page.locator(".orangehrm-directory-card-header")
        self.card_subtitle = page.locator(".orangehrm-directory-card-subtitle")

    def navigate(self):
        self.directory_menu.click()
        self.page.wait_for_load_state("networkidle")

    def search_employee(self, employee_name: str):
        self.search_name_input.fill(employee_name)
        self.page.wait_for_timeout(1000)
        option = self.page.locator(".oxd-autocomplete-option").first
        if option.is_visible(timeout=4000):
            option.click()
        self.evidence.test_focus(self.search_btn, label="TC_ADV_INT_001 - Search Directory")
        self.search_btn.click()
        self.page.wait_for_load_state("networkidle")

    def verify_employee_displayed(self, expected_name: str, expected_job_title: str = None):
        card = self.page.locator(".orangehrm-directory-card").first
        expect(card).to_be_visible(timeout=8000)
        expect(card).to_contain_text(expected_name)
        if expected_job_title:
            expect(card).to_contain_text(expected_job_title)
        self.evidence.draw_box(card, label=f"Verified Directory Card: {expected_name}", color="#10B981")
