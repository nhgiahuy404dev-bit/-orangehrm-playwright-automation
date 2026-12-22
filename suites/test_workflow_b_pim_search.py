from pages.pim_page import PimPage
from playwright.sync_api import expect

def test_tc_004_search_employee_by_valid_name(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.search_employee("Linda")
    
    expect(pim.table_body).to_contain_text("Linda")
    evidence.capture_evidence("TC_004", "search_result_found", action_locator=pim.search_button, assertion_locator=pim.table_body)

def test_tc_005_search_employee_no_records_found(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.emp_search_name.fill("NonExistentEmployee_XYZ")
    pim.search_button.click()
    
    no_records = authenticated_page.get_by_text("No Records Found")
    expect(no_records).to_be_visible()
    evidence.capture_evidence("TC_005", "no_records_found", action_locator=pim.search_button, assertion_locator=no_records)

def test_tc_006_navigate_to_employee_detail_from_list(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    first_row = pim.table_body.locator(".oxd-table-row").first
    first_row.click()
    
    expect(authenticated_page).to_have_url(r".*/pim/viewPersonalDetails/empNumber/\d+")
    evidence.capture_evidence("TC_006", "navigated_to_details", action_locator=first_row, assertion_locator=authenticated_page.locator(".orangehrm-edit-employee-name"))
