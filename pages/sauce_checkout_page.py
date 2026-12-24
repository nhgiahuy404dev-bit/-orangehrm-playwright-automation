from playwright.sync_api import Page, expect

class SauceCheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        # Step 1
        self.first_name = page.locator('[data-test="firstName"]')
        self.last_name = page.locator('[data-test="lastName"]')
        self.postal_code = page.locator('[data-test="postalCode"]')
        self.continue_btn = page.locator('[data-test="continue"]')
        self.error_msg = page.locator('[data-test="error"]')

        # Step 2
        self.item_total = page.locator(".summary_subtotal_label")
        self.tax_label = page.locator(".summary_tax_label")
        self.total_label = page.locator(".summary_total_label")
        self.finish_btn = page.locator('[data-test="finish"]')

        # Complete
        self.complete_header = page.locator(".complete-header")
        self.back_home_btn = page.locator('[data-test="back-to-products"]')

    def fill_information(self, first: str, last: str, zip_code: str):
        if first: self.first_name.fill(first)
        if last: self.last_name.fill(last)
        if zip_code: self.postal_code.fill(zip_code)
        self.continue_btn.click()

    def get_totals(self):
        sub_txt = self.item_total.text_content() or ""
        tax_txt = self.tax_label.text_content() or ""
        tot_txt = self.total_label.text_content() or ""

        sub = float(sub_txt.split("$")[1]) if "$" in sub_txt else 0.0
        tax = float(tax_txt.split("$")[1]) if "$" in tax_txt else 0.0
        tot = float(tot_txt.split("$")[1]) if "$" in tot_txt else 0.0
        return sub, tax, tot

    def finish_order(self):
        self.finish_btn.click()
        expect(self.complete_header).to_be_visible(timeout=8000)
