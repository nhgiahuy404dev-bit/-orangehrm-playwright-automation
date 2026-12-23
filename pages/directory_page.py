from pages.base_page import BasePage

class DirectoryPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.dir_menu = page.get_by_role("link", name="Directory")
        self.directory_menu = self.dir_menu
        self.search_name_input = page.locator(".oxd-autocomplete-text-input input")
        self.search_button = page.get_by_role("button", name="Search")
        self.job_title_select = page.locator(".oxd-select-text").first
        self.employee_cards = page.locator(".oxd-sheet--rounded")

    def navigate_to_directory(self):
        self.dir_menu.click()
        self.page.wait_for_url("**/directory/viewDirectory")

    def search_directory(self, name: str):
        self.search_name_input.fill(name)
        self.page.wait_for_timeout(1000)
        self.page.keyboard.press("ArrowDown")
        self.page.keyboard.press("Enter")
        self.search_button.click()

    def get_directory_cards(self):
        return self.employee_cards
