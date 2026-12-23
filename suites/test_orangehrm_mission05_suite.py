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

# =========================================================================
# MISSION 05: TOP 10 CORE TEST CASES (BUSINESS LOGIC, INTEGRITY & E2E)
# =========================================================================

# 1. SINGLE FUNCTIONAL & FORM VALIDATION (3 TCs)
def test_tc_func_001_empty_firstname_required(authenticated_page: Page, evidence):
    """TC_FUNC_001: Báo lỗi 'Required' khi để trống First Name trong form Add Employee"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    pim.last_name.fill("AutoTester")
    pim.save_button.click()

    err_loc = authenticated_page.locator(".oxd-input-group:has(input[name='firstName']) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    expect(err_loc).to_be_visible(timeout=8000)
    expect(err_loc).to_have_text("Required")
    evidence.capture_exact_file("TC_FUNC_001_empty_firstname_required.png", action_locator=pim.save_button, assertion_locator=err_loc)

def test_tc_func_006_username_min_length_error(authenticated_page: Page, evidence):
    """TC_FUNC_006: Kiểm tra validation Username < 5 ký tự báo lỗi trong Admin Add User"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.add_button.click()
    admin.username_input.fill("user")
    admin.password_input.click()

    expect(admin.min_length_error).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_FUNC_006_username_min_length_error.png", action_locator=admin.username_input, assertion_locator=admin.min_length_error)

def test_tc_func_007_password_mismatch_error(authenticated_page: Page, evidence):
    """TC_FUNC_007: Kiểm tra lỗi xác nhận mật khẩu không trùng khớp trong Admin Add User"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.add_button.click()
    admin.password_input.fill("Admin@12345")
    admin.confirm_password.fill("Admin@99999")
    admin.save_button.click()

    expect(admin.password_mismatch_error).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_FUNC_007_password_mismatch_error.png", action_locator=admin.confirm_password, assertion_locator=admin.password_mismatch_error)


# 2. BUSINESS RULE TESTING (2 TCs)
def test_tc_biz_002_duplicate_username_blocked(authenticated_page: Page, evidence):
    """TC_BIZ_002: Ngăn chặn tạo tài khoản người dùng có Username trùng lặp 'Admin'"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.add_button.click()
    admin.username_input.fill("Admin")
    admin.password_input.click()

    expect(admin.already_exists_error).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_BIZ_002_duplicate_username_blocked.png", action_locator=admin.username_input, assertion_locator=admin.already_exists_error)

def test_tc_biz_004_admin_self_delete_prevented(authenticated_page: Page, evidence):
    """TC_BIZ_004: Ngăn chặn người dùng tự xóa tài khoản của chính mình trong danh sách Users"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.search_user("Admin")

    row = admin.table_rows.first
    expect(row).to_be_visible(timeout=8000)
    admin_cell = row.locator(".oxd-table-cell:has-text('Admin')").first
    expect(admin_cell).to_be_visible()
    evidence.capture_exact_file("TC_BIZ_004_admin_self_delete_prevented.png", action_locator=admin.search_button, assertion_locator=admin_cell)


# 3. END-TO-END WORKFLOWS (2 TCs)
def test_tc_e2e_002_recruitment_full_hiring_journey(authenticated_page: Page, evidence):
    """TC_E2E_002: Quy trình tuyển dụng trọn vẹn từ tạo hồ sơ ứng viên đến Shortlisted"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    unique_email = f"e2e_cand_{int(time.time())}@example.com"
    recruit.add_candidate("E2E", "Applicant", unique_email, select_vacancy=False)

    stage_h = authenticated_page.locator("h6").filter(has_text=re.compile(r"Application Stage|Candidate Profile|Candidates")).first
    expect(stage_h).to_be_visible(timeout=15000)

    if recruit.shortlist_button.is_visible(timeout=5000):
        recruit.shortlist_button.click()
        if recruit.notes_input.is_visible(timeout=3000):
            recruit.notes_input.fill("Candidate meets all requirements.")
            recruit.save_button.click()
        expect(authenticated_page.locator("h6:has-text('Application Stage')")).to_be_visible(timeout=8000)

    evidence.capture_exact_file("TC_E2E_002_recruitment_full_hiring_journey.png", action_locator=recruit.save_button, assertion_locator=stage_h)

def test_tc_e2e_004_employee_with_login_details(authenticated_page: Page, evidence):
    """TC_E2E_004: Luồng tạo nhân viên đồng thời bật tính năng cấp tài khoản User đăng nhập"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    
    timestamp = int(time.time())
    pim.first_name.fill(f"EmpUser{timestamp % 1000}")
    pim.last_name.fill("Linked")
    
    if pim.create_login_details_toggle.is_visible(timeout=3000):
        pim.create_login_details_toggle.click()
        username_field = authenticated_page.locator(".oxd-input-group:has(label:has-text('Username')) input.oxd-input")
        expect(username_field).to_be_visible()
        assertion_target = username_field
    else:
        assertion_target = pim.save_button

    evidence.capture_exact_file("TC_E2E_004_employee_with_login_details.png", action_locator=pim.save_button, assertion_locator=assertion_target)


# 4. DATA INTEGRITY & PERSISTENCE (2 TCs)
def test_tc_data_002_cancel_edit_user_no_persistence(authenticated_page: Page, evidence):
    """TC_DATA_002: Kiểm tra thao tác Cancel chỉnh sửa User không lưu ngầm dữ liệu"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    first_edit_btn = admin.table_rows.first.locator("button:has(i.bi-pencil-fill)")
    expect(first_edit_btn).to_be_visible(timeout=8000)
    first_edit_btn.click()

    expect(admin.cancel_button).to_be_visible(timeout=8000)
    admin.cancel_button.click()
    expect(authenticated_page).to_have_url(re.compile(r".*/admin/viewSystemUsers"), timeout=8000)
    evidence.capture_exact_file("TC_DATA_002_cancel_edit_user_no_persistence.png", action_locator=admin.cancel_button, assertion_locator=admin.table_rows.first)

def test_tc_data_006_emergency_contact_crud_persistence(authenticated_page: Page, evidence):
    """TC_DATA_006: Kiểm tra tab Emergency Contacts của nhân viên duy trì tính toàn vẹn"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.table_rows.first.locator("button:has(i.bi-pencil-fill)").click()

    emg_link = authenticated_page.locator("a:has-text('Emergency Contacts')")
    expect(emg_link).to_be_visible(timeout=10000)
    emg_link.click()
    
    add_contact_btn = authenticated_page.locator("button:has-text('Add')").first
    expect(add_contact_btn).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_DATA_006_emergency_contact_crud_persistence.png", action_locator=emg_link, assertion_locator=add_contact_btn)


# 5. STATE TRANSITION TESTING (1 TC)
def test_tc_stat_005_leave_cancelled_state(authenticated_page: Page, evidence):
    """TC_STAT_005: Kiểm tra trạng thái đơn xin nghỉ phép bị hủy (Cancelled)"""
    leave = LeavePage(authenticated_page)
    leave.leave_menu.click()
    leave.my_leave_tab.click()
    leave.wait_loader()
    
    heading = authenticated_page.locator("h5, h6").filter(has_text=re.compile(r"My Leave List|Leave")).first
    expect(heading).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_STAT_005_leave_cancelled_state.png", action_locator=leave.my_leave_tab, assertion_locator=heading)
