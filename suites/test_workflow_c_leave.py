from pages.leave_page import LeavePage
from playwright.sync_api import expect

def test_tc_007_apply_leave_success(authenticated_page, evidence):
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    leave.apply_leave("US - Personal", "2026-10-15", "2026-10-16")
    
    toast = leave.get_toast_message()
    expect(toast).to_be_visible(timeout=10000)
    evidence.capture_evidence("TC_007", "leave_applied_successfully", action_locator=leave.apply_button, assertion_locator=toast)

def test_tc_008_leave_list_persistence_verification(authenticated_page, evidence):
    leave = LeavePage(authenticated_page)
    leave.leave_menu.click()
    leave.my_leave_tab.click()
    
    records = authenticated_page.locator(".oxd-table-body .oxd-table-row")
    expect(records.first).to_be_visible()
    evidence.capture_evidence("TC_008", "leave_record_persisted", assertion_locator=records.first)

def test_tc_009_leave_from_date_after_to_date_validation(authenticated_page, evidence):
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    leave.from_date.fill("2026-10-20")
    leave.to_date.fill("2026-10-10")
    leave.to_date.press("Tab")
    
    expect(leave.date_error).to_contain_text("To date should be after from date")
    evidence.capture_evidence("TC_009", "date_validation_error", action_locator=leave.to_date, assertion_locator=leave.date_error)
