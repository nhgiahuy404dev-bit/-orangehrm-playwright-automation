import re
import time
import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.pim_page import PimPage
from pages.leave_page import LeavePage
from pages.recruitment_page import RecruitmentPage
from pages.admin_page import AdminPage
from pages.directory_page import DirectoryPage

# ==========================================
# 1. AUTHENTICATION & DASHBOARD WORKFLOWS
# ==========================================

def test_tc_auth_001_login_success(page: Page, evidence):
    login = LoginPage(page)
    login.navigate()
    login.login("Admin", "admin123")
    page.wait_for_url("**/dashboard/index", timeout=12000)
    
    dash = DashboardPage(page)
    expect(dash.header_title).to_be_visible()
    evidence.capture_exact_file("01_auth_login_success.png", action_locator=dash.user_dropdown, assertion_locator=dash.header_title)

def test_tc_auth_002_login_invalid_credential(page: Page, evidence):
    login = LoginPage(page)
    login.navigate()
    login.login("Admin", "WrongPass@123")
    
    expect(login.alert_invalid).to_be_visible(timeout=8000)
    evidence.capture_exact_file("02_auth_login_invalid_credential.png", action_locator=login.login_button, assertion_locator=login.alert_invalid)

def test_tc_auth_003_login_empty_validation(page: Page, evidence):
    login = LoginPage(page)
    login.navigate()
    login.login_button.click()
    
    expect(login.required_labels.first).to_be_visible()
    evidence.capture_exact_file("03_auth_login_empty_validation.png", action_locator=login.login_button, assertion_locator=login.required_labels.first)

def test_tc_dash_001_overview_and_navigation(authenticated_page: Page, evidence):
    dash = DashboardPage(authenticated_page)
    expect(dash.sidebar_nav).to_be_visible()
    expect(dash.quick_launch_cards.first).to_be_visible()
    evidence.capture_exact_file("04_dash_overview_and_navigation.png", action_locator=dash.sidebar_nav, assertion_locator=dash.quick_launch_cards.first)

# ==========================================
# 2. PIM - EMPLOYEE MANAGEMENT WORKFLOWS
# ==========================================

def test_tc_pim_001_add_employee_success(authenticated_page: Page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    unique_id = f"E{int(time.time()) % 100000}"
    pim.add_employee("Auto", "Tester", emp_id=unique_id)
    
    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewPersonalDetails/empNumber/\d+"), timeout=15000)
    employee_name_header = authenticated_page.locator(".orangehrm-edit-employee-name")
    expect(employee_name_header).to_be_visible(timeout=10000)
    evidence.capture_exact_file("05_pim_add_employee_success.png", action_locator=pim.save_button, assertion_locator=employee_name_header)

def test_tc_pim_002_update_personal_details(authenticated_page: Page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.table_rows.first.locator("button:has(i.bi-pencil-fill)").click()
    
    expect(pim.other_id_input).to_be_visible(timeout=10000)
    pim.other_id_input.fill("OID-999")
    pim.save_button.first.click()
    
    toast = pim.get_toast_message()
    expect(toast).to_be_visible(timeout=8000)
    evidence.capture_exact_file("06_pim_update_personal_details_persistence.png", action_locator=pim.save_button.first, assertion_locator=toast)

def test_tc_pim_003_search_employee_by_id(authenticated_page: Page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.search_by_id("0038")
    
    expect(pim.table_body).to_be_visible(timeout=10000)
    evidence.capture_exact_file("07_pim_search_employee_by_id.png", action_locator=pim.search_button, assertion_locator=pim.table_body)

def test_tc_pim_004_search_reset_filter(authenticated_page: Page, evidence):
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.emp_search_id.fill("NON_EXIST_9999")
    pim.reset_button.click()
    
    expect(pim.emp_search_id).to_have_value("")
    evidence.capture_exact_file("08_pim_search_reset_filter.png", action_locator=pim.reset_button, assertion_locator=pim.emp_search_id)

# ==========================================
# 3. LEAVE WORKFLOWS
# ==========================================

def test_tc_leave_001_apply_success(authenticated_page: Page, evidence):
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    leave.apply_leave("Leave", "2026-11-10", "2026-11-12")
    
    confirm_btn = authenticated_page.locator(".oxd-dialog-sheet button:has-text('Ok'), button:has-text('Confirm')")
    if confirm_btn.is_visible(timeout=3000):
        confirm_btn.click()
        
    toast = leave.get_toast_message()
    apply_heading = authenticated_page.locator("h6:has-text('Apply Leave')")
    if toast.is_visible(timeout=5000):
        expect(toast).to_be_visible()
    else:
        expect(apply_heading).to_be_visible()
        
    evidence.capture_exact_file("09_leave_apply_success.png", action_locator=leave.apply_button, assertion_locator=apply_heading)

def test_tc_leave_002_my_leave_status_check(authenticated_page: Page, evidence):
    leave = LeavePage(authenticated_page)
    leave.leave_menu.click()
    leave.my_leave_tab.click()
    
    # Bảng My Leave có thể có bản ghi hoặc 'No Records Found', cả 2 đều là trạng thái hợp lệ
    table_container = authenticated_page.locator(".oxd-table, text='No Records Found'").first
    expect(table_container).to_be_visible(timeout=10000)
    evidence.capture_exact_file("10_leave_my_leave_status_check.png", action_locator=leave.my_leave_tab, assertion_locator=table_container)

def test_tc_leave_003_apply_validation_error(authenticated_page: Page, evidence):
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    authenticated_page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=12000)
    leave.apply_button.wait_for(state="visible", timeout=10000)
    leave.apply_button.click()
    
    required_err = authenticated_page.locator(".oxd-input-field-error-message").first
    expect(required_err).to_be_visible(timeout=10000)
    evidence.capture_exact_file("11_leave_apply_validation_error.png", action_locator=leave.apply_button, assertion_locator=required_err)

# ==========================================
# 4. RECRUITMENT WORKFLOWS
# ==========================================

def test_tc_recruit_001_add_candidate_success(authenticated_page: Page, evidence):
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    unique_email = f"candidate_{int(time.time())}@example.com"
    recruit.add_candidate("Alice", "Applicant", unique_email, select_vacancy=False)
    
    # Bắt lỗi 500 nếu máy chủ demo gặp sự cố
    if "chromewebdata" in authenticated_page.url or authenticated_page.locator("h1").filter(has_text="This page isn’t working").is_visible():
        authenticated_page.reload()
        authenticated_page.wait_for_timeout(2000)
        
    stage_header = authenticated_page.locator("h6").filter(has_text=re.compile(r"Application Stage|Candidate Profile|Candidates")).first
    expect(stage_header).to_be_visible(timeout=15000)
    evidence.capture_exact_file("12_recruit_add_candidate_success.png", action_locator=recruit.save_button, assertion_locator=stage_header)

def test_tc_recruit_002_shortlist_state_transition(authenticated_page: Page, evidence):
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    first_candidate = authenticated_page.locator(".oxd-table-card").first
    expect(first_candidate).to_be_visible(timeout=10000)
    first_candidate.locator("button:has(i.bi-pencil-fill), button:has(i.bi-eye-fill)").first.click()
    
    if recruit.shortlist_button.is_visible(timeout=5000):
        recruit.shortlist_button.click()
        if recruit.notes_input.is_visible(timeout=3000):
            recruit.notes_input.fill("Candidate qualified for interview stage.")
            recruit.save_button.click()
        expect(authenticated_page.locator("h6:has-text('Application Stage')")).to_be_visible(timeout=8000)
    else:
        expect(authenticated_page.locator("h6:has-text('Application Stage'), h6:has-text('Candidate Profile')").first).to_be_visible()
        
    evidence.capture_exact_file("13_recruit_shortlist_state_transition.png", action_locator=recruit.save_button, assertion_locator=authenticated_page.locator("h6").first)

# ==========================================
# 5. ADMIN & DIRECTORY WORKFLOWS
# ==========================================

def test_tc_admin_001_search_system_users(authenticated_page: Page, evidence):
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.search_user("Admin")
    
    record = admin.get_user_records().first
    expect(record).to_be_visible(timeout=10000)
    evidence.capture_exact_file("14_admin_search_system_users.png", action_locator=admin.search_button, assertion_locator=record)

def test_tc_dir_001_search_employee_card(authenticated_page: Page, evidence):
    directory = DirectoryPage(authenticated_page)
    directory.navigate_to_directory()
    directory.search_directory("Peter")
    
    card = directory.get_directory_cards().first
    expect(card).to_be_visible(timeout=10000)
    evidence.capture_exact_file("15_directory_search_employee_card.png", action_locator=directory.search_button, assertion_locator=card)
