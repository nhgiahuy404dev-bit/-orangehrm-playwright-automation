from pages.recruitment_page import RecruitmentPage
from playwright.sync_api import expect

def test_tc_010_create_new_job_vacancy(authenticated_page, evidence):
    rec = RecruitmentPage(authenticated_page)
    rec.navigate_to_vacancies()
    rec.add_button.click()
    
    rec.vacancy_name.fill("Senior QA Engineer 2026")
    rec.page.locator(".oxd-select-text").first.click()
    rec.page.get_by_role("option", name="QA Lead").click()
    rec.hiring_manager.fill("Linda")
    rec.page.wait_for_timeout(800)
    rec.page.keyboard.press("ArrowDown")
    rec.page.keyboard.press("Enter")
    rec.save_button.click()
    
    toast = rec.get_toast_message()
    expect(toast).to_be_visible(timeout=8000)
    evidence.capture_evidence("TC_010", "vacancy_created", action_locator=rec.save_button, assertion_locator=toast)

def test_tc_011_add_candidate_to_vacancy(authenticated_page, evidence):
    rec = RecruitmentPage(authenticated_page)
    rec.rec_menu.click()
    rec.candidates_tab.click()
    rec.add_button.click()
    
    rec.candidate_fname.fill("Alice")
    rec.candidate_lname.fill("Tester")
    rec.candidate_email.fill("alice.tester@example.com")
    rec.save_button.click()
    
    status_tag = rec.page.locator(".orangehrm-recruitment-status")
    expect(status_tag).to_be_visible(timeout=8000)
    evidence.capture_evidence("TC_011", "candidate_added", action_locator=rec.save_button, assertion_locator=status_tag)

def test_tc_012_shortlist_candidate_status_transition(authenticated_page, evidence):
    rec = RecruitmentPage(authenticated_page)
    rec.rec_menu.click()
    rec.candidates_tab.click()
    rec.page.locator(".oxd-table-body .oxd-table-row").first.click()
    
    rec.shortlist_btn.click()
    rec.save_button.click()
    
    status_badge = rec.page.get_by_text("Status: Shortlisted")
    expect(status_badge).to_be_visible(timeout=8000)
    evidence.capture_evidence("TC_012", "candidate_shortlisted", action_locator=rec.shortlist_btn, assertion_locator=status_badge)
