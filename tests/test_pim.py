import time
import pytest
from playwright.sync_api import expect
from pages.pim_page import PimPage
from utils.visual_evidence import capture_visual_evidence

@pytest.mark.pim
class TestPim:

    def test_tc_pim_001_add_employee_basic_success(self, authenticated_page, pim_page: PimPage):
        """TC-PIM-001: Thêm mới nhân viên cơ bản thành công."""
        pim_page.open_add_employee()
        ts = int(time.time())
        first_name = "Auto"
        last_name = f"Tester_{ts}"
        pim_page.fill_add_employee_basic(first_name=first_name, last_name=last_name)
        emp_id = pim_page.employee_id_input.input_value()
        capture_visual_evidence(pim_page.page, "TC-PIM-001", "filled_employee_form", pim_page.save_btn, color="#E11D48")
        pim_page.save_btn.click()
        expect(pim_page.toast_message).to_be_visible(timeout=8000)
        expect(pim_page.toast_message).to_contain_text("Success")
        expect(pim_page.personal_details_header).to_be_visible(timeout=10000)
        capture_visual_evidence(pim_page.page, "TC-PIM-001", "personal_details_loaded", pim_page.personal_details_header, color="#10B981")

    def test_tc_pim_002_add_employee_with_login_details(self, authenticated_page, pim_page: PimPage):
        """TC-PIM-002: Thêm mới nhân viên kèm kích hoạt 'Create Login Details'."""
        pim_page.open_add_employee()
        ts = int(time.time())
        first_name = "Jane"
        last_name = f"QA_{ts}"
        username = f"jane_qa_{ts}"
        pim_page.fill_add_employee_basic(first_name=first_name, last_name=last_name)
        pim_page.create_login_details_toggle.click()
        pim_page.username_input.wait_for(state="visible")
        pim_page.username_input.fill(username)
        pim_page.password_input.fill("Password123!")
        pim_page.confirm_password_input.fill("Password123!")
        capture_visual_evidence(pim_page.page, "TC-PIM-002", "login_details_form_filled", pim_page.save_btn, color="#E11D48")
        pim_page.save_btn.click()
        expect(pim_page.toast_message).to_be_visible(timeout=8000)
        expect(pim_page.personal_details_header).to_be_visible(timeout=10000)
        capture_visual_evidence(pim_page.page, "TC-PIM-002", "emp_with_login_created", pim_page.personal_details_header, color="#10B981")

    def test_tc_pim_003_empty_required_fields_validation(self, authenticated_page, pim_page: PimPage):
        """TC-PIM-003: Bỏ trống trường First Name và Last Name, kiểm tra validation."""
        pim_page.open_add_employee()
        pim_page.first_name_input.fill("")
        pim_page.last_name_input.fill("")
        pim_page.save_btn.click()
        error_messages = pim_page.page.locator(".oxd-input-group__message", has_text="Required")
        expect(error_messages.first).to_be_visible()
        assert error_messages.count() >= 2
        capture_visual_evidence(pim_page.page, "TC-PIM-003", "required_field_errors", error_messages.first, color="#10B981")

    def test_tc_pim_004_search_employee_by_id(self, authenticated_page, pim_page: PimPage):
        """TC-PIM-004: Tìm kiếm nhân viên theo Employee ID trên danh sách PIM."""
        pim_page.open_add_employee()
        ts = int(time.time())
        pim_page.fill_add_employee_basic(first_name="Search", last_name=f"Target_{ts}")
        emp_id = pim_page.employee_id_input.input_value()
        pim_page.save_btn.click()
        expect(pim_page.personal_details_header).to_be_visible(timeout=10000)
        pim_page.open_employee_list()
        capture_visual_evidence(pim_page.page, "TC-PIM-004", "search_emp_id_input", pim_page.search_emp_id_input, color="#E11D48")
        pim_page.search_by_employee_id(emp_id)
        expect(pim_page.table_rows.first).to_be_visible()
        row_content = pim_page.table_rows.first.inner_text()
        assert emp_id in row_content
        capture_visual_evidence(pim_page.page, "TC-PIM-004", "search_result_id_matched", pim_page.table_rows.first, color="#10B981")
