"""
RecruitmentPage: Page Object phục vụ kiểm thử State Transition cho ứng viên
(Application Initiated -> Shortlisted -> Interview Scheduled -> Interview Passed -> Job Offered -> Hired)
"""
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.visual_evidence import VisualEvidenceHelper

class RecruitmentPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.evidence = VisualEvidenceHelper(page)
        
        # Locators
        self.candidates_menu = page.locator("nav a:has-text('Recruitment')")
        self.add_candidate_btn = page.locator("button:has-text('Add')")
        self.first_name_input = page.locator("input[name='firstName']")
        self.last_name_input = page.locator("input[name='lastName']")
        self.email_input = page.locator("label:has-text('Email')").locator("..").locator("..").locator("input")
        self.save_btn = page.locator("button[type='submit']")
        self.status_badge = page.locator(".orangehrm-recruitment-status")
        
        # Action Transition Buttons
        self.shortlist_btn = page.locator("button:has-text('Shortlist')")
        self.schedule_interview_btn = page.locator("button:has-text('Schedule Interview')")
        self.mark_passed_btn = page.locator("button:has-text('Mark Interview Passed')")
        self.offer_job_btn = page.locator("button:has-text('Offer Job')")
        self.hire_btn = page.locator("button:has-text('Hire')")
        self.interview_title_input = page.locator("label:has-text('Interview Title')").locator("..").locator("..").locator("input")
        self.interviewer_input = page.locator("input[placeholder='Type for hints...']")
        self.interview_date_input = page.locator("input[placeholder='yyyy-dd-mm']")

    def navigate_to_candidates(self):
        self.candidates_menu.click()
        self.page.wait_for_load_state("networkidle")

    def add_candidate(self, first_name: str, last_name: str, email: str):
        self.add_candidate_btn.click()
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.email_input.fill(email)
        self.evidence.draw_box(self.first_name_input, label="TC_ADV_STATE_001 - Candidate Name", color="#10B981")
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")

    def transition_to_shortlisted(self, notes="Candidate shortlisted by automation"):
        self.shortlist_btn.wait_for(state="visible", timeout=10000)
        self.evidence.test_focus(self.shortlist_btn, label="Transition Action: Shortlist")
        self.shortlist_btn.click()
        self.page.locator("textarea").fill(notes)
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")

    def transition_to_scheduled(self, title="Technical Assessment", interviewer_hint="a"):
        self.schedule_interview_btn.wait_for(state="visible", timeout=10000)
        self.schedule_interview_btn.click()
        self.interview_title_input.fill(title)
        self.interviewer_input.fill(interviewer_hint)
        self.page.locator(".oxd-autocomplete-option").first.wait_for(state="visible", timeout=5000)
        self.page.locator(".oxd-autocomplete-option").first.click()
        self.interview_date_input.fill("2026-12-30")
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")

    def transition_to_passed(self):
        self.mark_passed_btn.wait_for(state="visible", timeout=10000)
        self.mark_passed_btn.click()
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")

    def transition_to_job_offered(self):
        self.offer_job_btn.wait_for(state="visible", timeout=10000)
        self.offer_job_btn.click()
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")

    def transition_to_hired(self):
        self.hire_btn.wait_for(state="visible", timeout=10000)
        self.hire_btn.click()
        self.save_btn.click()
        self.page.wait_for_load_state("networkidle")
