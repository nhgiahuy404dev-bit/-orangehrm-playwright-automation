from pages.base_page import BasePage

class RecruitmentPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.recruitment_menu = page.get_by_role("link", name="Recruitment")
        self.add_button = page.get_by_role("button", name="Add")
        self.first_name = page.get_by_placeholder("First Name")
        self.last_name = page.get_by_placeholder("Last Name")
        self.email_input = page.locator(".oxd-form-row input[placeholder='Type here']").first
        self.save_button = page.get_by_role("button", name="Save")
        self.status_pill = page.locator(".orangehrm-recruitment-status")
        self.shortlist_button = page.get_by_role("button", name="Shortlist")
        self.notes_input = page.locator("textarea[placeholder='Type here']")

    def navigate_to_recruitment(self):
        self.recruitment_menu.click()
        self.page.wait_for_url("**/recruitment/viewCandidates")

    def add_candidate(self, fname: str, lname: str, email: str):
        self.add_button.click()
        self.first_name.fill(fname)
        self.last_name.fill(lname)
        self.email_input.fill(email)
        self.save_button.click()
