import time
import pytest
from playwright.sync_api import expect
from pages.admin_page import AdminPage
from utils.visual_evidence import capture_visual_evidence

@pytest.mark.admin
class TestAdmin:

    def test_tc_adm_001_search_user_by_username(self, authenticated_page, admin_page: AdminPage):
        """TC-ADM-001: Tìm kiếm người dùng theo Username 'Admin'."""
        admin_page.open()
        capture_visual_evidence(admin_page.page, "TC-ADM-001", "search_form", admin_page.search_username_input, color="#E11D48")
        admin_page.search_user("Admin")
        expect(admin_page.table_rows.first).to_be_visible()
        first_row_text = admin_page.table_rows.first.inner_text()
        assert "Admin" in first_row_text
        capture_visual_evidence(admin_page.page, "TC-ADM-001", "search_result_verified", admin_page.table_rows.first, color="#10B981")

    def test_tc_adm_002_reset_search_filter(self, authenticated_page, admin_page: AdminPage):
        """TC-ADM-002: Kiểm tra chức năng Reset bộ lọc tìm kiếm."""
        admin_page.open()
        admin_page.search_username_input.fill("NonExistingUser999")
        capture_visual_evidence(admin_page.page, "TC-ADM-002", "filled_filter_before_reset", admin_page.reset_btn, color="#E11D48")
        admin_page.reset_search()
        expect(admin_page.search_username_input).to_have_value("")
        capture_visual_evidence(admin_page.page, "TC-ADM-002", "input_reset_verified", admin_page.search_username_input, color="#10B981")

    def test_tc_adm_003_add_user_success(self, authenticated_page, admin_page: AdminPage):
        """TC-ADM-003: Thêm mới tài khoản User hệ thống thành công."""
        admin_page.open()
        admin_page.add_user_btn.click()
        admin_page.page.wait_for_url("**/saveSystemUser**")
        unique_user = f"qa_user_{int(time.time())}"
        admin_page.fill_new_user_form(
            role="ESS",
            emp_name="a",
            status="Enabled",
            username=unique_user,
            password="Password123!",
            confirm_pass="Password123!"
        )
        capture_visual_evidence(admin_page.page, "TC-ADM-003", "filled_add_user_form", admin_page.save_btn, color="#E11D48")
        admin_page.save_btn.click()
        expect(admin_page.toast_message).to_be_visible(timeout=8000)
        expect(admin_page.toast_message).to_contain_text("Success")
        capture_visual_evidence(admin_page.page, "TC-ADM-003", "user_saved_toast_success", admin_page.toast_message, color="#10B981")

    def test_tc_adm_004_username_min_length_validation(self, authenticated_page, admin_page: AdminPage):
        """TC-ADM-004: Kiểm thử giá trị biên: Báo lỗi khi Username dưới 5 ký tự."""
        admin_page.open()
        admin_page.add_user_btn.click()
        admin_page.page.wait_for_url("**/saveSystemUser**")
        admin_page.username_input.fill("test")
        admin_page.page.keyboard.press("Tab")
        error_msg = admin_page.page.locator(".oxd-input-group__message", has_text="Should be at least 5 characters")
        expect(error_msg).to_be_visible()
        capture_visual_evidence(admin_page.page, "TC-ADM-004", "boundary_min_length_error", error_msg, color="#10B981")

    def test_tc_adm_005_confirm_password_mismatch_validation(self, authenticated_page, admin_page: AdminPage):
        """TC-ADM-005: Kiểm tra validation khi Confirm Password không khớp."""
        admin_page.open()
        admin_page.add_user_btn.click()
        admin_page.page.wait_for_url("**/saveSystemUser**")
        admin_page.password_input.fill("Password123!")
        admin_page.confirm_password_input.fill("MismatchPass999!")
        admin_page.page.keyboard.press("Tab")
        mismatch_msg = admin_page.page.locator(".oxd-input-group__message", has_text="Passwords do not match")
        expect(mismatch_msg).to_be_visible()
        capture_visual_evidence(admin_page.page, "TC-ADM-005", "password_mismatch_error", mismatch_msg, color="#10B981")
