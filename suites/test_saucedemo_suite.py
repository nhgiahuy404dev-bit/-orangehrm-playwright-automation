import pytest
from playwright.sync_api import Page, expect
from pages.sauce_login_page import SauceLoginPage
from pages.sauce_products_page import SauceProductsPage
from pages.sauce_cart_page import SauceCartPage
from pages.sauce_checkout_page import SauceCheckoutPage

@pytest.fixture(scope="function")
def authenticated_sauce_page(page):
    """Fixture tự động đăng nhập standard_user cho các test case cần auth"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    page.wait_for_url("**/inventory.html", timeout=15000)
    return page

# =========================================================================
# 1. AUTHENTICATION MODULE (3 TEST CASES)
# =========================================================================

def test_tc_auth_001_login_success(page: Page, evidence):
    """TC_AUTH_001: Đăng nhập thành công với standard_user / secret_sauce"""
    login_page = SauceLoginPage(page)
    products_page = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html", timeout=10000)
    expect(products_page.title).to_have_text("Products")
    evidence.capture_exact_file("TC_AUTH_001_login_success.png", action_locator=login_page.login_button, assertion_locator=products_page.title)

def test_tc_auth_002_empty_username_error(page: Page, evidence):
    """TC_AUTH_002: Validation để trống username báo lỗi 'Epic sadface: Username is required'"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("", "secret_sauce")

    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("Epic sadface: Username is required")
    evidence.capture_exact_file("TC_AUTH_002_empty_username_error.png", action_locator=login_page.login_button, assertion_locator=login_page.error_message)

def test_tc_auth_007_locked_out_user_error(page: Page, evidence):
    """TC_AUTH_007: Validation tài khoản bị khóa locked_out_user"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("locked_out_user", "secret_sauce")

    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("Epic sadface: Sorry, this user has been locked out.")
    evidence.capture_exact_file("TC_AUTH_007_locked_out_user_error.png", action_locator=login_page.login_button, assertion_locator=login_page.error_message)


# =========================================================================
# 2. PRODUCTS INVENTORY MODULE (3 TEST CASES)
# =========================================================================

def test_tc_prod_001_inventory_catalog_displayed(authenticated_sauce_page: Page, evidence):
    """TC_PROD_001: Trang inventory hiển thị đủ 6 sản phẩm kèm ảnh, tên và giá"""
    products = SauceProductsPage(authenticated_sauce_page)
    expect(products.inventory_items).to_have_count(6)

    first_item = products.inventory_items.first
    expect(first_item.locator(".inventory_item_name")).to_be_visible()
    expect(first_item.locator(".inventory_item_price")).to_contain_text("$")
    evidence.capture_exact_file("TC_PROD_001_inventory_catalog_displayed.png", action_locator=products.title, assertion_locator=first_item)

def test_tc_prod_002_add_to_cart_and_badge_update(authenticated_sauce_page: Page, evidence):
    """TC_PROD_002: Thêm sản phẩm vào giỏ hàng: badge = 1 và nút đổi thành Remove"""
    products = SauceProductsPage(authenticated_sauce_page)
    remove_btn = products.add_item_to_cart("Sauce Labs Backpack")

    expect(products.cart_badge).to_have_text("1")
    expect(remove_btn).to_be_visible()
    evidence.capture_exact_file("TC_PROD_002_add_to_cart_and_badge_update.png", action_locator=remove_btn, assertion_locator=products.cart_badge)

def test_tc_prod_007_sort_price_low_to_high(authenticated_sauce_page: Page, evidence):
    """TC_PROD_007: Sắp xếp giá từ thấp đến cao (Price low to high)"""
    products = SauceProductsPage(authenticated_sauce_page)
    products.sort_by("lohi")

    prices = products.get_all_prices()
    assert len(prices) == 6
    assert prices[0] == 7.99
    for i in range(len(prices) - 1):
        assert prices[i] <= prices[i + 1]

    first_price_label = products.inventory_items.first.locator(".inventory_item_price")
    evidence.capture_exact_file("TC_PROD_007_sort_price_low_to_high.png", action_locator=products.sort_select, assertion_locator=first_price_label)


# =========================================================================
# 3. SHOPPING CART MODULE (2 TEST CASES)
# =========================================================================

def test_tc_cart_001_view_items_in_cart(authenticated_sauce_page: Page, evidence):
    """TC_CART_001: Mở giỏ hàng, kiểm tra hiển thị đúng sản phẩm và số lượng"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()

    expect(cart.cart_items).to_have_count(1)
    item_name = cart.cart_items.locator(".inventory_item_name")
    expect(item_name).to_have_text("Sauce Labs Backpack")
    evidence.capture_exact_file("TC_CART_001_view_items_in_cart.png", action_locator=products.cart_link, assertion_locator=item_name)

def test_tc_cart_002_remove_item_from_cart(authenticated_sauce_page: Page, evidence):
    """TC_CART_002: Xóa sản phẩm trực tiếp trong Cart, kiểm tra item biến mất"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.remove_item_by_name("Sauce Labs Backpack")

    expect(cart.cart_items).to_have_count(0)
    expect(cart.cart_badge).not_to_be_visible()
    evidence.capture_exact_file("TC_CART_002_remove_item_from_cart.png", action_locator=cart.checkout_button, assertion_locator=cart.continue_shopping_btn)


# =========================================================================
# 4. CHECKOUT MODULE (4 TEST CASES)
# =========================================================================

def test_tc_chk1_001_valid_information_step2(authenticated_sauce_page: Page, evidence):
    """TC_CHK1_001: Nhập thông tin giao hàng hợp lệ, chuyển sang Step 2"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("John", "Doe", "70000")
    expect(authenticated_sauce_page).to_have_url("https://www.saucedemo.com/checkout-step-two.html")
    expect(products.title).to_have_text("Checkout: Overview")
    evidence.capture_exact_file("TC_CHK1_001_valid_information_step2.png", action_locator=checkout.continue_btn, assertion_locator=products.title)

def test_tc_chk1_002_empty_firstname_error(authenticated_sauce_page: Page, evidence):
    """TC_CHK1_002: Báo lỗi để trống First Name trong Checkout Step 1"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("", "Doe", "70000")
    expect(checkout.error_msg).to_be_visible()
    expect(checkout.error_msg).to_contain_text("Error: First Name is required")
    evidence.capture_exact_file("TC_CHK1_002_empty_firstname_error.png", action_locator=checkout.continue_btn, assertion_locator=checkout.error_msg)

def test_tc_chk2_002_subtotal_tax_calculation(authenticated_sauce_page: Page, evidence):
    """TC_CHK2_002: Kiểm tra công thức Item Total + Tax = Total chính xác"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("John", "Doe", "70000")

    sub, tax, tot = checkout.get_totals()
    assert sub == 29.99
    expected_tax = round(sub * 0.08, 2)
    assert tax == expected_tax
    assert tot == round(sub + tax, 2)
    evidence.capture_exact_file("TC_CHK2_002_subtotal_tax_calculation.png", action_locator=checkout.item_total, assertion_locator=checkout.total_label)

def test_tc_chk2_004_finish_order_success(authenticated_sauce_page: Page, evidence):
    """TC_CHK2_004: Hoàn tất đơn hàng thành công (Finish Order)"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("John", "Doe", "70000")
    checkout.finish_order()

    expect(checkout.complete_header).to_have_text("Thank you for your order!")
    evidence.capture_exact_file("TC_CHK2_004_finish_order_success.png", action_locator=checkout.finish_btn, assertion_locator=checkout.complete_header)


# =========================================================================
# 5. NAVIGATION & MENU MODULE (2 TEST CASES)
# =========================================================================

def test_tc_nav_004_reset_app_state(authenticated_sauce_page: Page, evidence):
    """TC_NAV_004: Nút 'Reset App State' xóa toàn bộ sản phẩm trong giỏ hàng"""
    products = SauceProductsPage(authenticated_sauce_page)
    products.add_item_to_cart("Sauce Labs Backpack")
    expect(products.cart_badge).to_have_text("1")

    products.reset_app_state()
    expect(products.cart_badge).not_to_be_visible()
    evidence.capture_exact_file("TC_NAV_004_reset_app_state.png", action_locator=products.cart_link, assertion_locator=products.title)

def test_tc_nav_005_logout_session_cleared(authenticated_sauce_page: Page, evidence):
    """TC_NAV_005: Logout đăng xuất an toàn, xóa session và điều hướng về trang Login"""
    login_page = SauceLoginPage(authenticated_sauce_page)
    products = SauceProductsPage(authenticated_sauce_page)

    products.logout()
    expect(authenticated_sauce_page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.login_button).to_be_visible()

    authenticated_sauce_page.go_back()
    expect(login_page.login_button).to_be_visible()
    evidence.capture_exact_file("TC_NAV_005_logout_session_cleared.png", action_locator=login_page.username_input, assertion_locator=login_page.login_button)


# =========================================================================
# 6. END-TO-END WORKFLOWS (2 TEST CASES)
# =========================================================================

def test_tc_e2e_001_full_purchasing_journey(page: Page, evidence):
    """TC_E2E_001: Luồng hoàn chỉnh từ Login -> Sắp xếp -> Mua 2 món -> Checkout -> Logout"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    products.sort_by("hilo")
    products.add_item_to_cart("Sauce Labs Fleece Jacket")
    products.add_item_to_cart("Sauce Labs Backpack")
    expect(products.cart_badge).to_have_text("2")

    products.cart_link.click()
    expect(cart.cart_items).to_have_count(2)
    cart.proceed_to_checkout()

    checkout.fill_information("Jane", "Smith", "90210")
    checkout.finish_order()

    checkout.back_home_btn.click()
    products.logout()
    expect(login_page.login_button).to_be_visible()
    evidence.capture_exact_file("TC_E2E_001_full_purchasing_journey.png", action_locator=login_page.login_button, assertion_locator=login_page.username_input)

def test_tc_e2e_002_cart_item_removal_and_checkout(page: Page, evidence):
    """TC_E2E_002: Thêm 2 món, vào giỏ xóa 1 món, Checkout món còn lại"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")

    products.cart_link.click()
    expect(cart.cart_items).to_have_count(2)
    cart.remove_item_by_name("Sauce Labs Backpack")
    expect(cart.cart_items).to_have_count(1)

    cart.proceed_to_checkout()
    checkout.fill_information("Alice", "Wonderland", "12345")
    sub, _, _ = checkout.get_totals()
    assert sub == 9.99
    checkout.finish_order()

    evidence.capture_exact_file("TC_E2E_002_cart_item_removal_and_checkout.png", action_locator=checkout.finish_btn, assertion_locator=checkout.complete_header)


# =========================================================================
# 7. RESPONSIVE TESTING (2 TEST CASES)
# =========================================================================

def test_tc_resp_001_desktop_viewport_1440x900(page: Page, evidence):
    """TC_RESP_001: Kiểm tra giao diện trên Desktop Viewport (1440x900)"""
    page.set_viewport_size({"width": 1440, "height": 900})
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    expect(products.inventory_items.first).to_be_visible()
    scroll_w = page.evaluate("() => document.documentElement.scrollWidth")
    client_w = page.evaluate("() => document.documentElement.clientWidth")
    assert scroll_w <= client_w

    evidence.capture_exact_file("TC_RESP_001_desktop_viewport_1440x900.png", action_locator=products.title, assertion_locator=products.inventory_items.first)

def test_tc_resp_004_mobile_viewport_390x844(page: Page, evidence):
    """TC_RESP_004: Kiểm tra giao diện trên Mobile Viewport (390x844)"""
    page.set_viewport_size({"width": 390, "height": 844})
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    expect(products.burger_menu_btn).to_be_visible()
    expect(products.cart_link).to_be_visible()
    scroll_w = page.evaluate("() => document.documentElement.scrollWidth")
    client_w = page.evaluate("() => document.documentElement.clientWidth")
    assert scroll_w <= client_w

    evidence.capture_exact_file("TC_RESP_004_mobile_viewport_390x844.png", action_locator=products.burger_menu_btn, assertion_locator=products.cart_link)
