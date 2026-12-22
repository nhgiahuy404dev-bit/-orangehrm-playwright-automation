import pytest
from playwright.sync_api import expect
from pages.dashboard_page import DashboardPage
from utils.visual_evidence import capture_visual_evidence

@pytest.mark.dashboard
class TestDashboard:

    def test_tc_dash_001_verify_widgets_presence(self, authenticated_page, dashboard_page: DashboardPage):
        """TC-DASH-001: Kiểm tra sự hiện diện đầy đủ của các widget trên Dashboard."""
        dashboard_page.open()
        widgets = dashboard_page.get_all_dashboard_widgets()
        expect(widgets.first).to_be_visible()
        assert widgets.count() >= 5
        capture_visual_evidence(
            dashboard_page.page,
            tc_id="TC-DASH-001",
            step_name="all_widgets_verified",
            target_locator=dashboard_page.quick_launch_card,
            color="#10B981"
        )

    def test_tc_dash_002_quick_launch_assign_leave_navigation(self, authenticated_page, dashboard_page: DashboardPage):
        """TC-DASH-002: Điều hướng qua biểu tượng 'Assign Leave' tại Quick Launch."""
        dashboard_page.open()
        capture_visual_evidence(
            dashboard_page.page,
            tc_id="TC-DASH-002",
            step_name="quick_launch_assign_leave_clicked",
            target_locator=dashboard_page.assign_leave_btn,
            color="#E11D48"
        )
        dashboard_page.click_quick_launch_assign_leave()
        dashboard_page.page.wait_for_url("**/leave/assignLeave**", timeout=10000)
        page_header = dashboard_page.page.locator(".oxd-topbar-header-breadcrumb h6")
        expect(page_header).to_contain_text("Leave")
        capture_visual_evidence(
            dashboard_page.page,
            tc_id="TC-DASH-002",
            step_name="navigated_to_assign_leave",
            target_locator=page_header,
            color="#10B981"
        )
