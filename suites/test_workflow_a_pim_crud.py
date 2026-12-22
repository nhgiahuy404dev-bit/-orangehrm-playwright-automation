from pages.pim_page import PimPage
from playwright.sync_api import expect

def test_tc_001_add_employee_success(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_employee("John", "Automated")
    
    expect(authenticated_page).to_have_url(r".*/pim/viewPersonalDetails/empNumber/\d+", timeout=10000)
    evidence.capture_evidence("TC_001", "employee_created", action_locator=pim.save_button, assertion_locator=authenticated_page.locator(".orangehrm-edit-employee-name"))

def test_tc_002_add_employee_empty_validation(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    pim.save_button.click()
    
    expect(pim.required_msg.first).to_be_visible()
    evidence.capture_evidence("TC_002", "required_validation", action_locator=pim.save_button, assertion_locator=pim.required_msg.first)

def test_tc_003_update_employee_personal_details(authenticated_page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.table_body.locator(".oxd-table-row").first.click()
    
    pim.license_input.fill("DL-987654")
    pim.save_button.first.click()
    
    toast = pim.get_toast_message()
    expect(toast).to_be_visible(timeout=8000)
    evidence.capture_evidence("TC_003", "personal_details_updated", action_locator=pim.save_button.first, assertion_locator=toast)
