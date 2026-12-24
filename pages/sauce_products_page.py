from playwright.sync_api import Page, Locator, expect

class SauceProductsPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator(".title")
        self.inventory_items = page.locator(".inventory_item")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")
        self.sort_select = page.locator('[data-test="product-sort-container"]')
        self.burger_menu_btn = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")
        self.reset_app_state_link = page.locator("#reset_sidebar_link")
        self.close_menu_btn = page.locator("#react-burger-cross-btn")

        # Details page locators
        self.detail_name = page.locator(".inventory_details_name")
        self.detail_price = page.locator(".inventory_details_price")
        self.detail_desc = page.locator(".inventory_details_desc")
        self.back_to_products_btn = page.locator('[data-test="back-to-products"]')

    def add_item_to_cart(self, item_name: str) -> Locator:
        item = self.page.locator(".inventory_item", has=self.page.locator(".inventory_item_name", has_text=item_name))
        btn = item.locator("button")
        btn.click()
        return item.locator("button:has-text('Remove')")

    def remove_item_by_name(self, item_name: str):
        item = self.page.locator(".inventory_item", has=self.page.locator(".inventory_item_name", has_text=item_name))
        item.locator("button:has-text('Remove')").click()

    def sort_by(self, option_value: str):
        self.sort_select.select_option(option_value)

    def get_all_prices(self):
        elements = self.page.locator(".inventory_item_price").all()
        prices = []
        for el in elements:
            txt = el.text_content()
            if txt:
                prices.append(float(txt.replace("$", "").strip()))
        return prices

    def reset_app_state(self):
        self.burger_menu_btn.click()
        expect(self.reset_app_state_link).to_be_visible(timeout=5000)
        self.reset_app_state_link.click()
        self.close_menu_btn.click()
        self.page.wait_for_timeout(300)

    def logout(self):
        self.burger_menu_btn.click()
        expect(self.logout_link).to_be_visible(timeout=5000)
        self.logout_link.click()
