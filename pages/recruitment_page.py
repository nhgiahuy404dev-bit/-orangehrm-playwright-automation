from pages.base_page import BasePage

class RecruitmentPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.recruitment_menu = page.get_by_role("link", name="Recruitment")
        self.add_button = page.get_by_role("button", name="Add")
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.email_input = page.locator(".oxd-form-row input[placeholder='Type here']").first
        self.vacancy_dropdown = page.locator(".oxd-select-text").first
        self.save_button = page.get_by_role("button", name="Save")
        self.cancel_button = page.get_by_role("button", name="Cancel")
        self.stage_header = page.locator("h6:has-text('Application Stage')")
        self.shortlist_button = page.get_by_role("button", name="Shortlist")
        self.reject_button = page.get_by_role("button", name="Reject")
        self.schedule_interview_button = page.get_by_role("button", name="Schedule Interview")
        self.mark_passed_button = page.get_by_role("button", name="Mark Interview Passed")
        self.offer_job_button = page.get_by_role("button", name="Offer Job")
        self.hire_button = page.get_by_role("button", name="Hire")
        self.notes_input = page.locator("textarea[placeholder='Type here']")

    def navigate_to_recruitment(self):
        self.recruitment_menu.click()
        self.page.wait_for_url("**/recruitment/viewCandidates")

    def add_candidate(self, fname: str, lname: str, email: str, select_vacancy: bool = True):
        self.add_button.click()
        self.first_name.fill(fname)
        self.last_name.fill(lname)
        self.email_input.fill(email)
        
        if select_vacancy and self.vacancy_dropdown.is_visible():
            self.vacancy_dropdown.click()
            self.page.wait_for_timeout(400)
            vac_opts = self.page.locator("div[role='listbox'] .oxd-select-option:not(:has-text('-- Select --'))")
            if vac_opts.count() > 0:
                vac_opts.first.click()
                
        self.save_button.click()
