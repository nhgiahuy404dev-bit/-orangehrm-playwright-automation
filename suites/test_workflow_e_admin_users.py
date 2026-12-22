from pages.admin_page import AdminPage
from playwright.sync_api import expect

def test_tc_013_create_system_user_success(authenticated_page, evidence):
    admin = AdminPage(authenticated_page)
    admin.admin_menu.click()
    admin.add_button.click()
    
    admin.user_role_select.click()
    admin.page.get_by_role("option", name="Admin").click()
    admin.status_select.click()
    admin.page.get_by_role("option", name="Enabled").click()
    admin.emp_name_input.fill("Linda")
    admin.page.wait_for_timeout(1000)
    admin.page.keyboard.press("ArrowDown")
    admin.page.keyboard.press("Enter")
    
    admin.username_input.fill("AutoUser2026")
    admin.password_input.fill("Password@123")
    admin.confirm_password.fill("Password@123")
    admin.save_button.click()
    
    toast = admin.get_toast_message()
    expect(toast).to_be_visible(timeout=10000)
    evidence.capture_evidence("TC_013", "system_user_created", action_locator=admin.save_button, assertion_locator=toast)

def test_tc_014_duplicate_username_validation(authenticated_page, evidence):
    admin = AdminPage(authenticated_page)
    admin.admin_menu.click()
    admin.add_button.click()
    admin.username_input.fill("Admin")
    admin.username_input.press("Tab")
    
    expect(admin.already_exists_error).to_be_visible(timeout=5000)
    evidence.capture_evidence("TC_014", "duplicate_username_error", action_locator=admin.username_input, assertion_locator=admin.already_exists_error)

def test_tc_015_admin_user_filter_reset(authenticated_page, evidence):
    admin = AdminPage(authenticated_page)
    admin.admin_menu.click()
    admin.username_input.fill("SampleFilterText")
    admin.reset_button.click()
    
    expect(admin.username_input).to_have_value("")
    evidence.capture_evidence("TC_015", "filter_reset_cleared", action_locator=admin.reset_button, assertion_locator=admin.username_input)
