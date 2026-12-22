from pages.base_page import BasePage

class RecruitmentPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.rec_menu = page.get_by_role("link", name="Recruitment")
        self.vacancies_tab = page.get_by_role("link", name="Vacancies")
        self.candidates_tab = page.get_by_role("link", name="Candidates")
        self.add_button = page.get_by_role("button", name="Add")
        self.vacancy_name = page.locator("div:has(label:has-text('Vacancy Name')) input")
        self.hiring_manager = page.locator(".oxd-autocomplete-text-input input")
        self.candidate_fname = page.get_by_placeholder("First Name")
        self.candidate_lname = page.get_by_placeholder("Last Name")
        self.candidate_email = page.locator("div:has(label:has-text('Email')) input")
        self.save_button = page.get_by_role("button", name="Save")
        self.shortlist_btn = page.get_by_role("button", name="Shortlist")

    def navigate_to_vacancies(self):
        self.rec_menu.click()
        self.vacancies_tab.click()
