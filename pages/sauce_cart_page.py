from playwright.sync_api import Page

class SauceCartPage:
    def __init__(self, page: Page):
        self.page = page
        self.cart_items = page.locator(".cart_item")
        self.checkout_button = page.locator('[data-test="checkout"]')
        self.continue_shopping_btn = page.locator('[data-test="continue-shopping"]')
        self.cart_badge = page.locator(".shopping_cart_badge")

    def remove_item_by_name(self, item_name: str):
        item = self.page.locator(".cart_item", has=self.page.locator(".inventory_item_name", has_text=item_name))
        item.locator("button:has-text('Remove')").click()

    def proceed_to_checkout(self):
        self.checkout_button.click()
