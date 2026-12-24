import pytest
from playwright.sync_api import Page, expect
from pages.sauce_login_page import SauceLoginPage
from pages.sauce_products_page import SauceProductsPage
from pages.sauce_cart_page import SauceCartPage
from pages.sauce_checkout_page import SauceCheckoutPage

# =========================================================================
# DOMAIN 1: AUTHENTICATION & ACCESS (2 TEST CASES)
# =========================================================================

def test_tc_sd_auth_001_login_success(page: Page, evidence):
    """TC_SD_AUTH_001: Đăng nhập thành công với tài khoản chuẩn (standard_user)"""
    login_page = SauceLoginPage(page)
    products_page = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html", timeout=10000)
    expect(products_page.title).to_have_text("Products")
    evidence.capture_exact_file(
        "TC_SD_AUTH_001_login_success.png",
        action_locator=login_page.login_button,
        assertion_locator=products_page.title
    )

def test_tc_sd_auth_002_locked_out_user(page: Page, evidence):
    """TC_SD_AUTH_002: Chặn đăng nhập với tài khoản bị khóa (locked_out_user)"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("locked_out_user", "secret_sauce")

    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("Epic sadface: Sorry, this user has been locked out.")
    evidence.capture_exact_file(
        "TC_SD_AUTH_002_locked_out_user.png",
        action_locator=login_page.login_button,
        assertion_locator=login_page.error_message
    )

# =========================================================================
# DOMAIN 2: SECURITY & BOUNDARY (2 TEST CASES)
# =========================================================================

def test_tc_sd_sec_001_unauthorized_url_redirect(page: Page, evidence):
    """TC_SD_SEC_001: Chặn truy cập trực tiếp URL nội bộ (/inventory.html) khi chưa đăng nhập"""
    login_page = SauceLoginPage(page)
    page.goto("https://www.saucedemo.com/inventory.html", wait_until="networkidle")

    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("You can't access this page without being logged in")
    evidence.capture_exact_file(
        "TC_SD_SEC_001_unauthorized_url_redirect.png",
        action_locator=login_page.login_button,
        assertion_locator=login_page.error_message
    )

def test_tc_sd_auth_005_logout_and_back_protection(page: Page, evidence):
    """TC_SD_AUTH_005: Đăng xuất qua Burger Menu & ngăn chặn quay lại bằng Back button"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    expect(products.title).to_have_text("Products")

    products.logout()
    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.login_button).to_be_visible()

    page.go_back()
    expect(login_page.login_button).to_be_visible()
    evidence.capture_exact_file(
        "TC_SD_AUTH_005_logout_and_back_protection.png",
        action_locator=login_page.username_input,
        assertion_locator=login_page.login_button
    )

# =========================================================================
# DOMAIN 3: CATALOG & DATA INTEGRITY (2 TEST CASES)
# =========================================================================

def test_tc_sd_catalog_001_sort_price_low_to_high(page: Page, evidence):
    """TC_SD_CATALOG_001: Kiểm tra thuật toán sắp xếp giá tăng dần (Price low to high)"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    products.sort_by("lohi")
    prices = products.get_all_prices()
    assert len(prices) == 6
    assert prices[0] == 7.99
    for i in range(len(prices) - 1):
        assert prices[i] <= prices[i + 1]

    first_price_label = products.inventory_items.first.locator(".inventory_item_price")
    evidence.capture_exact_file(
        "TC_SD_CATALOG_001_sort_price_low_to_high.png",
        action_locator=products.sort_select,
        assertion_locator=first_price_label
    )

def test_tc_sd_catalog_003_catalog_details_consistency(page: Page, evidence):
    """TC_SD_CATALOG_003: Tính nhất quán dữ liệu sản phẩm giữa Catalog và Product Details"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    first_item = products.inventory_items.first
    cat_name = first_item.locator(".inventory_item_name").text_content()
    cat_price = first_item.locator(".inventory_item_price").text_content()

    first_item.locator(".inventory_item_name").click()
    expect(page).to_have_url(lambda url: "inventory-item.html" in url)

    expect(products.detail_name).to_have_text(cat_name)
    expect(products.detail_price).to_have_text(cat_price)
    evidence.capture_exact_file(
        "TC_SD_CATALOG_003_catalog_details_consistency.png",
        action_locator=products.back_to_products_btn,
        assertion_locator=products.detail_name
    )

# =========================================================================
# DOMAIN 4: CART & STATE MANAGEMENT (2 TEST CASES)
# =========================================================================

def test_tc_sd_cart_001_add_multiple_items_badge_sync(page: Page, evidence):
    """TC_SD_CART_001: Thêm nhiều sản phẩm vào giỏ và đồng bộ Cart Badge"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")

    expect(products.cart_badge).to_have_text("2")
    products.cart_link.click()

    expect(cart.cart_items).to_have_count(2)
    evidence.capture_exact_file(
        "TC_SD_CART_001_add_multiple_items_badge_sync.png",
        action_locator=products.cart_link,
        assertion_locator=cart.checkout_button
    )

def test_tc_sd_cart_003_cart_persistence_after_f5(page: Page, evidence):
    """TC_SD_CART_003: Giữ nguyên trạng thái giỏ hàng sau khi Refresh (F5) trình duyệt"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")
    expect(products.cart_badge).to_have_text("2")

    page.reload()
    expect(products.cart_badge).to_have_text("2")
    evidence.capture_exact_file(
        "TC_SD_CART_003_cart_persistence_after_f5.png",
        action_locator=products.cart_link,
        assertion_locator=products.cart_badge
    )

# =========================================================================
# DOMAIN 5: CHECKOUT & BUSINESS MATH (2 TEST CASES)
# =========================================================================

def test_tc_sd_checkout_001_step_one_mandatory_validation(page: Page, evidence):
    """TC_SD_CHECKOUT_001: Validation các trường bắt buộc tại Checkout Step One (FN, LN, Zip)"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    # Bỏ trống cả 3 trường
    checkout.fill_information("", "", "")
    expect(checkout.error_msg).to_contain_text("Error: First Name is required")

    # Nhập First Name, bỏ trống Last Name
    checkout.fill_information("John", "", "")
    expect(checkout.error_msg).to_contain_text("Error: Last Name is required")

    evidence.capture_exact_file(
        "TC_SD_CHECKOUT_001_step_one_mandatory_validation.png",
        action_locator=checkout.continue_btn,
        assertion_locator=checkout.error_msg
    )

def test_tc_sd_checkout_002_tax_and_total_calculation(page: Page, evidence):
    """TC_SD_CHECKOUT_002: Tính toán chính xác Item Total, Tax (~8%), và Grand Total tại Step Two"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    products.add_item_to_cart("Sauce Labs Backpack") # 29.99
    products.add_item_to_cart("Sauce Labs Bike Light") # 9.99
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("Alice", "Smith", "90210")
    expect(page).to_have_url("https://www.saucedemo.com/checkout-step-two.html")

    sub, tax, tot = checkout.get_totals()
    assert sub == 39.98
    expected_tax = round(sub * 0.08, 2)
    assert tax == expected_tax
    assert tot == round(sub + tax, 2)

    evidence.capture_exact_file(
        "TC_SD_CHECKOUT_002_tax_and_total_calculation.png",
        action_locator=checkout.item_total,
        assertion_locator=checkout.total_label
    )

# =========================================================================
# DOMAIN 6: PERSONA ANOMALIES & DEFECT DISCOVERY (2 TEST CASES)
# =========================================================================

def test_tc_sd_persona_001_problem_user_broken_images(page: Page, evidence):
    """TC_SD_PERSONA_001: Phát hiện lỗi vỡ ảnh của problem_user (src trỏ về sl-404)"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("problem_user", "secret_sauce")
    expect(products.title).to_have_text("Products")

    # Xác thực defect: tất cả ảnh sản phẩm của problem_user đều trỏ về sl-404
    images = page.locator(".inventory_item_img img").all()
    assert len(images) > 0
    for img in images:
        src = img.get_attribute("src") or ""
        assert "sl-404" in src

    first_broken_img = page.locator(".inventory_item_img img").first
    evidence.capture_exact_file(
        "TC_SD_PERSONA_001_problem_user_broken_images.png",
        action_locator=products.title,
        assertion_locator=first_broken_img
    )

def test_tc_sd_persona_002_problem_user_lastname_bug(page: Page, evidence):
    """TC_SD_PERSONA_002: Phát hiện lỗi không thể nhập trường Last Name của problem_user"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("problem_user", "secret_sauce")
    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.first_name.fill("Tester")
    checkout.last_name.fill("LastNameVal")
    checkout.postal_code.fill("12345")
    checkout.continue_btn.click()

    # Xác thực defect: problem_user ném lỗi Last Name is required hoặc không chấp nhận giá trị
    expect(checkout.error_msg).to_be_visible()
    expect(checkout.error_msg).to_contain_text("Error: Last Name is required")

    evidence.capture_exact_file(
        "TC_SD_PERSONA_002_problem_user_lastname_bug.png",
        action_locator=checkout.continue_btn,
        assertion_locator=checkout.error_msg
    )

# =========================================================================
# DOMAIN 7: ACCESSIBILITY & UX RESILIENCY (2 TEST CASES)
# =========================================================================

def test_tc_sd_a11y_001_keyboard_navigation_tab_enter(page: Page, evidence):
    """TC_SD_A11Y_001: Điều hướng form đăng nhập hoàn toàn bằng bàn phím (Tab & Enter)"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    # Click trang để nhận focus rồi điều hướng bàn phím
    page.locator("body").click()
    page.keyboard.press("Tab")
    page.keyboard.type("standard_user")
    page.keyboard.press("Tab")
    page.keyboard.type("secret_sauce")
    page.keyboard.press("Enter")

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html", timeout=10000)
    expect(products.title).to_have_text("Products")

    evidence.capture_exact_file(
        "TC_SD_A11Y_001_keyboard_navigation_tab_enter.png",
        action_locator=login_page.username_input,
        assertion_locator=products.title
    )

def test_tc_sd_a11y_002_dismiss_error_banner_button(page: Page, evidence):
    """TC_SD_A11Y_002: Đóng thông báo lỗi bằng nút 'X' dismiss"""
    login_page = SauceLoginPage(page)
    login_page.navigate()

    # Kích hoạt thông báo lỗi
    login_page.login_button.click()
    expect(login_page.error_message).to_be_visible()

    # Click nút dismiss 'X'
    login_page.error_button.click()
    expect(login_page.error_message).not_to_be_visible()

    evidence.capture_exact_file(
        "TC_SD_A11Y_002_dismiss_error_banner_button.png",
        action_locator=login_page.login_button,
        assertion_locator=login_page.username_input
    )
