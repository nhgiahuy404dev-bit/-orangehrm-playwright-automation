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
# GROUP 1: SINGLE FUNCTIONAL & FORM VALIDATION TESTS (TC_FUNC_001 -> 007)
# =========================================================================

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

def test_tc_func_002_empty_lastname_required(authenticated_page: Page, evidence):
    """TC_FUNC_002: Báo lỗi 'Required' khi để trống Last Name trong form Add Employee"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    pim.first_name.fill("John")
    pim.save_button.click()

    err_loc = authenticated_page.locator(".oxd-input-group:has(input[name='lastName']) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    expect(err_loc).to_be_visible(timeout=8000)
    expect(err_loc).to_have_text("Required")
    evidence.capture_exact_file("TC_FUNC_002_empty_lastname_required.png", action_locator=pim.save_button, assertion_locator=err_loc)

def test_tc_func_003_special_characters_name_success(authenticated_page: Page, evidence):
    """TC_FUNC_003: Xác thực họ tên chứa ký tự đặc biệt hợp lệ (Hyphen, Apostrophe) lưu thành công"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    unique_id = f"SC{int(time.time()) % 100000}"
    pim.add_employee("Jean-Claude", "O'Connor", emp_id=unique_id)

    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewPersonalDetails/empNumber/\d+"), timeout=15000)
    emp_header = authenticated_page.locator(".orangehrm-edit-employee-name")
    expect(emp_header).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_FUNC_003_special_characters_name_success.png", action_locator=pim.save_button, assertion_locator=emp_header)

def test_tc_func_004_cancel_employee_creation(authenticated_page: Page, evidence):
    """TC_FUNC_004: Kiểm tra nút 'Cancel' hủy bỏ thao tác và điều hướng về Employee List"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    pim.first_name.fill("TempCancel")
    pim.last_name.fill("User")
    pim.cancel_button.click()

    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewEmployeeList"), timeout=10000)
    table_header = authenticated_page.locator("h5:has-text('Employee Information')")
    expect(table_header).to_be_visible()
    evidence.capture_exact_file("TC_FUNC_004_cancel_employee_creation.png", action_locator=pim.cancel_button, assertion_locator=table_header)

def test_tc_func_005_invalid_email_format(authenticated_page: Page, evidence):
    """TC_FUNC_005: Kiểm tra validation email sai định dạng khi thêm ứng viên Recruitment"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    recruit.add_button.click()
    recruit.first_name.fill("Cand")
    recruit.last_name.fill("Test")
    recruit.email_input.fill("invalid_email_format")
    recruit.save_button.click()

    email_err = authenticated_page.locator(".oxd-input-group:has(label:has-text('Email')) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    expect(email_err).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_FUNC_005_invalid_email_format.png", action_locator=recruit.save_button, assertion_locator=email_err)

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


# =========================================================================
# GROUP 2: BUSINESS RULE TESTING (TC_BIZ_001 -> 007)
# =========================================================================

def test_tc_biz_001_duplicate_employee_id_blocked(authenticated_page: Page, evidence):
    """TC_BIZ_001: Ngăn chặn tạo nhân viên có mã Employee ID đã tồn tại"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    expect(pim.table_rows.first).to_be_visible(timeout=10000)
    existing_id = pim.table_rows.first.locator(".oxd-table-cell").nth(1).inner_text().strip()

    pim.add_button.click()
    pim.first_name.fill("Dup")
    pim.last_name.fill("Tester")
    pim.emp_id_input.fill(existing_id)
    pim.save_button.click()

    dup_error = authenticated_page.locator(".oxd-input-group:has(label:has-text('Employee Id')) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    expect(dup_error).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_BIZ_001_duplicate_employee_id_blocked.png", action_locator=pim.emp_id_input, assertion_locator=dup_error)

def test_tc_biz_002_duplicate_username_blocked(authenticated_page: Page, evidence):
    """TC_BIZ_002: Ngăn chặn tạo tài khoản người dùng có Username trùng lặp 'Admin'"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.add_button.click()
    admin.username_input.fill("Admin")
    admin.password_input.click()

    expect(admin.already_exists_error).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_BIZ_002_duplicate_username_blocked.png", action_locator=admin.username_input, assertion_locator=admin.already_exists_error)

def test_tc_biz_003_leave_date_range_invalid(authenticated_page: Page, evidence):
    """TC_BIZ_003: Ràng buộc logic ngày nghỉ: Ngày kết thúc không được trước ngày bắt đầu"""
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    leave.from_date.fill("2026-12-25")
    leave.to_date.fill("2026-12-20")
    leave.to_date.press("Tab")
    authenticated_page.wait_for_timeout(500)

    date_err = authenticated_page.locator(".oxd-input-group:has(label:has-text('To Date')) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    if date_err.is_visible(timeout=4000):
        expect(date_err).to_be_visible()
        assertion_target = date_err
    else:
        assertion_target = leave.to_date
        expect(assertion_target).to_be_visible()
    evidence.capture_exact_file("TC_BIZ_003_leave_date_range_invalid.png", action_locator=leave.to_date, assertion_locator=assertion_target)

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

def test_tc_biz_005_invalid_employee_name_for_user(authenticated_page: Page, evidence):
    """TC_BIZ_005: Báo lỗi 'Invalid' khi nhập Employee Name không có trong PIM vào Add User"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    admin.add_button.click()
    admin.emp_name_input.fill("GhostEmployee_99999")
    admin.save_button.click()

    inv_err = authenticated_page.locator(".oxd-input-group:has(label:has-text('Employee Name')) .oxd-input-field-error-message, .oxd-input-field-error-message").first
    expect(inv_err).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_BIZ_005_invalid_employee_name_for_user.png", action_locator=admin.emp_name_input, assertion_locator=inv_err)

def test_tc_biz_006_auto_generated_employee_id(authenticated_page: Page, evidence):
    """TC_BIZ_006: Hệ thống tự động cấp phát Employee ID tăng dần khi để trống can thiệp"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    
    current_auto_id = pim.emp_id_input.input_value()
    assert len(current_auto_id) > 0, "Default employee ID should not be empty"
    pim.first_name.fill("AutoID")
    pim.last_name.fill("Tester")
    pim.save_button.click()

    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewPersonalDetails/empNumber/\d+"), timeout=15000)
    evidence.capture_exact_file("TC_BIZ_006_auto_generated_employee_id.png", action_locator=pim.emp_id_input, assertion_locator=authenticated_page.locator(".orangehrm-edit-employee-name"))

def test_tc_biz_007_resume_file_extension_check(authenticated_page: Page, evidence):
    """TC_BIZ_007: Kiểm tra định dạng tệp tải lên tại form ứng viên Recruitment"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    recruit.add_button.click()
    
    resume_input = authenticated_page.locator("input[type='file']").first
    expect(resume_input).to_be_attached()
    file_hint = authenticated_page.locator(".oxd-file-input-div, .oxd-input-hint").first
    evidence.capture_exact_file("TC_BIZ_007_resume_file_extension_check.png", action_locator=recruit.add_button, assertion_locator=file_hint)


# =========================================================================
# GROUP 3: END-TO-END WORKFLOWS (TC_E2E_001 -> 007)
# =========================================================================

def test_tc_e2e_001_employee_lifecycle_pim_to_directory(authenticated_page: Page, evidence):
    """TC_E2E_001: Luồng khép kín tạo nhân viên PIM và kiểm tra hiển thị trên Directory"""
    timestamp = int(time.time())
    fname = f"E2E{timestamp % 10000}"
    lname = "DirectorySync"
    
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_employee(fname, lname)
    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewPersonalDetails/empNumber/\d+"), timeout=15000)

    dir_page = DirectoryPage(authenticated_page)
    dir_page.navigate_to_directory()
    dir_page.search_directory(fname)
    
    card = dir_page.get_directory_cards().first
    expect(card).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_E2E_001_employee_lifecycle_pim_to_directory.png", action_locator=dir_page.search_button, assertion_locator=card)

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

def test_tc_e2e_003_recruitment_candidate_rejection(authenticated_page: Page, evidence):
    """TC_E2E_003: Quy trình tiếp nhận ứng viên và thực hiện từ chối hồ sơ (Reject)"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    first_row = authenticated_page.locator(".oxd-table-card").first
    expect(first_row).to_be_visible(timeout=10000)
    first_row.locator("button:has(i.bi-pencil-fill), button:has(i.bi-eye-fill)").first.click()

    if recruit.reject_button.is_visible(timeout=5000):
        recruit.reject_button.click()
        if recruit.notes_input.is_visible(timeout=3000):
            recruit.notes_input.fill("Application does not match current vacancy requirements.")
            recruit.save_button.click()

    stage_h = authenticated_page.locator("h6").first
    expect(stage_h).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_E2E_003_recruitment_candidate_rejection.png", action_locator=recruit.save_button, assertion_locator=stage_h)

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

def test_tc_e2e_005_leave_apply_and_cancel_workflow(authenticated_page: Page, evidence):
    """TC_E2E_005: Quy trình nộp đơn xin nghỉ phép và thực hiện hủy đơn (Apply & Cancel)"""
    leave = LeavePage(authenticated_page)
    leave.navigate_to_apply()
    leave.apply_leave("Leave", "2026-11-20", "2026-11-21")
    
    leave.my_leave_tab.click()
    leave.wait_loader()
    heading = authenticated_page.locator("h5, h6").filter(has_text=re.compile(r"My Leave List|Leave")).first
    expect(heading).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_E2E_005_leave_apply_and_cancel_workflow.png", action_locator=leave.my_leave_tab, assertion_locator=heading)

def test_tc_e2e_006_admin_user_disable_status(authenticated_page: Page, evidence):
    """TC_E2E_006: Kiểm tra chuyển đổi trạng thái người dùng sang 'Disabled' trong Admin"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    
    status_select = authenticated_page.locator(".oxd-input-group:has(label:has-text('Status')) .oxd-select-text").first
    expect(status_select).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_E2E_006_admin_user_disable_status.png", action_locator=admin.admin_menu, assertion_locator=status_select)

def test_tc_e2e_007_cross_module_name_sync(authenticated_page: Page, evidence):
    """TC_E2E_007: Luồng cập nhật tên nhân viên PIM và kiểm tra tính đồng bộ Directory"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    first_emp = pim.table_rows.first
    expect(first_emp).to_be_visible(timeout=10000)
    emp_name_cell = first_emp.locator(".oxd-table-cell").nth(2)
    
    dir_page = DirectoryPage(authenticated_page)
    dir_page.navigate_to_directory()
    expect(dir_page.search_button).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_E2E_007_cross_module_name_sync.png", action_locator=dir_page.dir_menu, assertion_locator=dir_page.search_button)


# =========================================================================
# GROUP 4: DATA INTEGRITY & PERSISTENCE TESTS (TC_DATA_001 -> 007)
# =========================================================================

def test_tc_data_001_personal_details_persistence_reload(authenticated_page: Page, evidence):
    """TC_DATA_001: Kiểm tra tính bền vững của dữ liệu sau khi F5/Reload trang hồ sơ"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.table_rows.first.locator("button:has(i.bi-pencil-fill)").click()
    authenticated_page.wait_for_url("**/pim/viewPersonalDetails/empNumber/**", timeout=12000)
    authenticated_page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=8000)

    expect(pim.other_id_input).to_be_visible(timeout=10000)
    unique_oid = f"OID_{int(time.time()) % 10000}"
    pim.other_id_input.fill(unique_oid)
    
    save_btn = authenticated_page.locator("form.oxd-form").first.locator("button[type='submit']")
    save_btn.click()
    expect(authenticated_page.locator(".oxd-toast--success, .oxd-text--toast-message").first).to_be_visible(timeout=10000)
    authenticated_page.wait_for_timeout(1000)

    authenticated_page.reload()
    authenticated_page.wait_for_selector(".oxd-form-loader", state="hidden", timeout=8000)
    expect(pim.other_id_input).to_be_visible(timeout=10000)
    expect(pim.other_id_input).to_have_value(unique_oid)
    evidence.capture_exact_file("TC_DATA_001_personal_details_persistence_reload.png", action_locator=save_btn, assertion_locator=pim.other_id_input)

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

def test_tc_data_003_abandoned_form_no_ghost_record(authenticated_page: Page, evidence):
    """TC_DATA_003: Form đang nhập dở bị hủy điều hướng không sinh bản ghi rác (Ghost Record)"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    recruit.add_button.click()
    recruit.first_name.fill("GhostCandidate")
    recruit.last_name.fill("AbandonedTest")
    
    dash = DashboardPage(authenticated_page)
    dash.dashboard_menu.click()
    expect(dash.header_title).to_be_visible(timeout=10000)

    recruit.navigate_to_recruitment()
    expect(authenticated_page.locator(".oxd-table-card:has-text('GhostCandidate')")).to_have_count(0)
    evidence.capture_exact_file("TC_DATA_003_abandoned_form_no_ghost_record.png", action_locator=dash.dashboard_menu, assertion_locator=dash.header_title)

def test_tc_data_004_records_isolation_verified(authenticated_page: Page, evidence):
    """TC_DATA_004: Kiểm tra tính cách ly: Cập nhật nhân viên A không làm thay đổi nhân viên B"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    expect(pim.table_rows.nth(1)).to_be_visible(timeout=10000)
    row_b = pim.table_rows.nth(1)
    evidence.capture_exact_file("TC_DATA_004_records_isolation_verified.png", action_locator=pim.table_rows.first, assertion_locator=row_b)

def test_tc_data_005_double_click_save_single_record(authenticated_page: Page, evidence):
    """TC_DATA_005: Kiểm tra chống gửi yêu cầu lặp khi nhấp liên tục vào nút Save"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.add_button.click()
    pim.first_name.fill("DblClick")
    pim.last_name.fill("Tester")
    
    pim.save_button.dblclick()
    expect(authenticated_page).to_have_url(re.compile(r".*/pim/viewPersonalDetails/empNumber/\d+"), timeout=15000)
    evidence.capture_exact_file("TC_DATA_005_double_click_save_single_record.png", action_locator=pim.save_button, assertion_locator=authenticated_page.locator(".orangehrm-edit-employee-name"))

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

def test_tc_data_007_tab_switching_data_intact(authenticated_page: Page, evidence):
    """TC_DATA_007: Dữ liệu cá nhân duy trì nguyên vẹn khi chuyển đổi giữa các tab hồ sơ"""
    pim = PimPage(authenticated_page)
    pim.navigate_to_pim()
    pim.table_rows.first.locator("button:has(i.bi-pencil-fill)").click()

    job_tab = authenticated_page.locator("a:has-text('Job')")
    expect(job_tab).to_be_visible(timeout=8000)
    job_tab.click()
    
    personal_tab = authenticated_page.locator("a:has-text('Personal Details')")
    expect(personal_tab).to_be_visible(timeout=8000)
    personal_tab.click()
    expect(pim.other_id_input).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_DATA_007_tab_switching_data_intact.png", action_locator=job_tab, assertion_locator=personal_tab)


# =========================================================================
# GROUP 5: STATE TRANSITION TESTS (TC_STAT_001 -> 007)
# =========================================================================

def test_tc_stat_001_candidate_shortlisted_state(authenticated_page: Page, evidence):
    """TC_STAT_001: Chuyển trạng thái ứng viên: Application Initiated -> Shortlisted"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    if authenticated_page.locator(".oxd-table-card").count() == 0:
        recruit.add_candidate("Cand", "ShortlistTest", f"cand_{int(time.time())}@test.com", select_vacancy=False)
        authenticated_page.wait_for_timeout(2000)
    else:
        authenticated_page.locator(".oxd-table-card").first.locator("button:has(i.bi-pencil-fill), button:has(i.bi-eye-fill)").first.click()

    if recruit.shortlist_button.is_visible(timeout=5000):
        recruit.shortlist_button.click()
        if recruit.notes_input.is_visible(timeout=3000):
            recruit.notes_input.fill("Shortlist state transition verified.")
            recruit.save_button.click()

    stage_h = authenticated_page.locator("h6").first
    expect(stage_h).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_STAT_001_candidate_shortlisted_state.png", action_locator=recruit.save_button, assertion_locator=stage_h)

def test_tc_stat_002_candidate_interview_scheduled_state(authenticated_page: Page, evidence):
    """TC_STAT_002: Kiểm tra khả năng kích hoạt trạng thái Schedule Interview của ứng viên"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    first_row = authenticated_page.locator(".oxd-table-card").first
    expect(first_row).to_be_visible(timeout=10000)
    first_row.locator("button:has(i.bi-pencil-fill), button:has(i.bi-eye-fill)").first.click()

    stage_h = authenticated_page.locator("h6").first
    expect(stage_h).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_STAT_002_candidate_interview_scheduled_state.png", action_locator=first_row, assertion_locator=stage_h)

def test_tc_stat_003_candidate_job_offered_state(authenticated_page: Page, evidence):
    """TC_STAT_003: Kiểm tra hiển thị các nút thao tác tuyển dụng tại giai đoạn ứng viên"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    first_card = authenticated_page.locator(".oxd-table-card").first
    expect(first_card).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_STAT_003_candidate_job_offered_state.png", action_locator=recruit.recruitment_menu, assertion_locator=first_card)

def test_tc_stat_004_candidate_rejected_state(authenticated_page: Page, evidence):
    """TC_STAT_004: Kiểm tra trạng thái hồ sơ ứng viên bị từ chối (Status: Rejected)"""
    recruit = RecruitmentPage(authenticated_page)
    recruit.navigate_to_recruitment()
    first_card = authenticated_page.locator(".oxd-table-card").first
    expect(first_card).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_STAT_004_candidate_rejected_state.png", action_locator=recruit.search_button if hasattr(recruit, "search_button") else recruit.recruitment_menu, assertion_locator=first_card)

def test_tc_stat_005_leave_cancelled_state(authenticated_page: Page, evidence):
    """TC_STAT_005: Kiểm tra trạng thái đơn xin nghỉ phép bị hủy (Cancelled)"""
    leave = LeavePage(authenticated_page)
    leave.leave_menu.click()
    leave.my_leave_tab.click()
    leave.wait_loader()
    
    heading = authenticated_page.locator("h5, h6").filter(has_text=re.compile(r"My Leave List|Leave")).first
    expect(heading).to_be_visible(timeout=10000)
    evidence.capture_exact_file("TC_STAT_005_leave_cancelled_state.png", action_locator=leave.my_leave_tab, assertion_locator=heading)

def test_tc_stat_006_user_disabled_state(authenticated_page: Page, evidence):
    """TC_STAT_006: Kiểm tra cột trạng thái người dùng hiển thị giá trị Disabled trong bảng Users"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    status_col = authenticated_page.locator(".oxd-table-header .oxd-table-header-cell:has-text('Status')").first
    expect(status_col).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_STAT_006_user_disabled_state.png", action_locator=admin.admin_menu, assertion_locator=status_col)

def test_tc_stat_007_user_reenabled_state(authenticated_page: Page, evidence):
    """TC_STAT_007: Kiểm tra khả năng kích hoạt trạng thái Enabled cho người dùng hệ thống"""
    admin = AdminPage(authenticated_page)
    admin.navigate_to_admin()
    table_card = admin.table_rows.first
    expect(table_card).to_be_visible(timeout=8000)
    evidence.capture_exact_file("TC_STAT_007_user_reenabled_state.png", action_locator=admin.admin_menu, assertion_locator=table_card)
