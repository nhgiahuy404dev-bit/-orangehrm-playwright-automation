"""
LeavePage: Quản lý đơn nghỉ phép, duyệt/hủy và đồng bộ trạng thái giữa List View và Detail View
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.visual_evidence import VisualEvidenceHelper

class LeavePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.evidence = VisualEvidenceHelper(page)
        self.leave_menu = page.locator("nav a:has-text('Leave')")
        self.apply_leave_tab = page.locator("a:has-text('Apply')")
        self.leave_list_tab = page.locator("a:has-text('Leave List')")
        self.approve_btn = page.locator("button:has-text('Approve')")
        self.status_tag = page.locator(".oxd-table-cell:has-text('Scheduled'), .oxd-table-cell:has-text('Pending Approval')")

    def navigate_to_leave_list(self):
        self.leave_menu.click()
        self.leave_list_tab.click()
        self.page.wait_for_load_state("networkidle")

    def approve_first_pending(self):
        if self.approve_btn.first.is_visible(timeout=5000):
            self.evidence.draw_box(self.approve_btn.first, label="TC_ADV_STATE_003 - Approve Leave", color="#10B981")
            self.approve_btn.first.click()
            self.page.wait_for_load_state("networkidle")
