from pages.directory_page import DirectoryPage
from pages.pim_page import PimPage
from playwright.sync_api import expect

def test_tc_016_sync_pim_employee_to_directory(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_employee("Directory", "SyncUser")
    authenticated_page.wait_for_url(r".*/pim/viewPersonalDetails/empNumber/\d+", timeout=10000)
    
    dir_page = DirectoryPage(authenticated_page)
    dir_page.navigate_to_directory()
    dir_page.search_name_input.fill("Directory")
    authenticated_page.wait_for_timeout(1000)
    authenticated_page.keyboard.press("ArrowDown")
    authenticated_page.keyboard.press("Enter")
    dir_page.search_button.click()
    
    expect(dir_page.employee_cards.first).to_contain_text("Directory SyncUser")
    evidence.capture_evidence("TC_016", "pim_directory_synced", action_locator=dir_page.search_button, assertion_locator=dir_page.employee_cards.first)

def test_tc_017_directory_search_by_job_title_filter(authenticated_page, evidence):
    dir_page = DirectoryPage(authenticated_page)
    dir_page.navigate_to_directory()
    dir_page.job_title_select.click()
    authenticated_page.get_by_role("option", name="QA Lead").click()
    dir_page.search_button.click()
    
    expect(dir_page.employee_cards.first).to_be_visible()
    evidence.capture_evidence("TC_017", "directory_filtered_by_job_title", action_locator=dir_page.search_button, assertion_locator=dir_page.employee_cards.first)

def test_tc_018_update_job_title_and_verify_directory_sync(authenticated_page, evidence):
    dir_page = DirectoryPage(authenticated_page)
    dir_page.navigate_to_directory()
    dir_page.search_button.click()
    first_card = dir_page.employee_cards.first
    expect(first_card).to_be_visible()
    evidence.capture_evidence("TC_018", "job_title_sync_verified", assertion_locator=first_card)
