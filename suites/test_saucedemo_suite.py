import pytest
import time
from playwright.sync_api import Page, expect
from pages.sauce_login_page import SauceLoginPage
from pages.sauce_products_page import SauceProductsPage
from pages.sauce_cart_page import SauceCartPage
from pages.sauce_checkout_page import SauceCheckoutPage

@pytest.fixture(scope="function")
def authenticated_sauce_page(page: Page):
    """Fixture tự động đăng nhập standard_user cho các test case cần auth"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    page.wait_for_url("**/inventory.html", timeout=15000)
    return page

# =========================================================================
# 10 CORE BEHAVIORS (TC_BEHAVIOR_01 -> TC_BEHAVIOR_10)
# =========================================================================

def test_tc_behavior_01_login_success(page: Page, evidence):
    """TC_BEHAVIOR_01: Đăng nhập thành công với tài khoản chuẩn standard_user"""
    login_page = SauceLoginPage(page)
    products_page = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")

    expect(page).to_have_url("https://www.saucedemo.com/inventory.html", timeout=15000)
    expect(products_page.title).to_have_text("Products")
    evidence.capture_exact_file("TC_BEHAVIOR_01_login_success.png", action_locator=login_page.login_button, assertion_locator=products_page.title)

def test_tc_behavior_02_sort_price_low_to_high(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_02: Sắp xếp danh mục từ giá thấp đến cao (Price low to high)"""
    products = SauceProductsPage(authenticated_sauce_page)
    products.sort_by("lohi")

    prices = products.get_all_prices()
    assert len(prices) == 6
    assert prices[0] == 7.99
    for i in range(len(prices) - 1):
        assert prices[i] <= prices[i + 1]

    first_price_label = products.inventory_items.first.locator(".inventory_item_price")
    evidence.capture_exact_file("TC_BEHAVIOR_02_sort_price_low_to_high.png", action_locator=products.sort_select, assertion_locator=first_price_label)

def test_tc_behavior_03_add_to_cart_badge_update(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_03: Thêm 2 sản phẩm vào giỏ từ Catalog và kiểm tra badge = 2"""
    products = SauceProductsPage(authenticated_sauce_page)
    remove_btn1 = products.add_item_to_cart("Sauce Labs Backpack")
    remove_btn2 = products.add_item_to_cart("Sauce Labs Bike Light")

    expect(products.cart_badge).to_have_text("2")
    expect(remove_btn1).to_be_visible()
    expect(remove_btn2).to_be_visible()
    evidence.capture_exact_file("TC_BEHAVIOR_03_add_to_cart_badge_update.png", action_locator=remove_btn2, assertion_locator=products.cart_badge)

def test_tc_behavior_04_remove_item_from_cart(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_04: Xóa sản phẩm khỏi giỏ hàng từ trang Cart, badge giảm còn 1"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")
    products.cart_link.click()

    expect(cart.cart_items).to_have_count(2)
    cart.remove_item_by_name("Sauce Labs Bike Light")

    expect(cart.cart_items).to_have_count(1)
    expect(cart.cart_badge).to_have_text("1")
    remaining_item = cart.cart_items.locator(".inventory_item_name")
    expect(remaining_item).to_have_text("Sauce Labs Backpack")
    evidence.capture_exact_file("TC_BEHAVIOR_04_remove_item_from_cart.png", action_locator=cart.checkout_button, assertion_locator=remaining_item)

def test_tc_behavior_05_sync_button_catalog_detail(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_05: Đồng bộ trạng thái Add/Remove giữa trang Catalog và trang Detail"""
    products = SauceProductsPage(authenticated_sauce_page)
    
    authenticated_sauce_page.locator(".inventory_item_name", has_text="Sauce Labs Backpack").click()
    expect(authenticated_sauce_page).to_have_url("**/inventory-item.html?id=4")
    
    detail_add_btn = authenticated_sauce_page.locator('[data-test="add-to-cart"]')
    detail_add_btn.click()
    detail_remove_btn = authenticated_sauce_page.locator('[data-test="remove"]')
    expect(detail_remove_btn).to_be_visible()
    expect(products.cart_badge).to_have_text("1")

    authenticated_sauce_page.locator('[data-test="back-to-products"]').click()
    expect(authenticated_sauce_page).to_have_url("**/inventory.html")
    catalog_backpack = authenticated_sauce_page.locator(".inventory_item", has=authenticated_sauce_page.locator(".inventory_item_name", has_text="Sauce Labs Backpack"))
    catalog_remove_btn = catalog_backpack.locator("button:has-text('Remove')")
    expect(catalog_remove_btn).to_be_visible()
    evidence.capture_exact_file("TC_BEHAVIOR_05_sync_button_catalog_detail.png", action_locator=catalog_remove_btn, assertion_locator=products.cart_badge)

def test_tc_behavior_06_cart_persistence_on_reload(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_06: Xác thực tính toàn vẹn giỏ hàng khi F5 Reload trình duyệt"""
    products = SauceProductsPage(authenticated_sauce_page)
    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bolt T-Shirt")
    expect(products.cart_badge).to_have_text("2")

    authenticated_sauce_page.reload()
    expect(products.cart_badge).to_have_text("2")
    evidence.capture_exact_file("TC_BEHAVIOR_06_cart_persistence_on_reload.png", action_locator=products.cart_link, assertion_locator=products.cart_badge)

def test_tc_behavior_07_checkout_form_validation(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_07: Kiểm tra Validation bắt buộc tại Checkout Step One"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("", "Doe", "70000")
    expect(checkout.error_msg).to_be_visible()
    expect(checkout.error_msg).to_contain_text("Error: First Name is required")
    evidence.capture_exact_file("TC_BEHAVIOR_07_checkout_form_validation.png", action_locator=checkout.continue_btn, assertion_locator=checkout.error_msg)

def test_tc_behavior_08_financial_calculations(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_08: Kiểm định tính toán Item Total, Tax 8% và Total chính xác từng cent"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("John", "Doe", "70000")

    sub, tax, tot = checkout.get_totals()
    assert sub == 39.98
    expected_tax = round(sub * 0.08, 2)
    assert tax == expected_tax
    assert tot == round(sub + tax, 2)
    evidence.capture_exact_file("TC_BEHAVIOR_08_financial_calculations.png", action_locator=checkout.item_total, assertion_locator=checkout.total_label)

def test_tc_behavior_09_order_completion_e2e(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_09: Hoàn tất đơn hàng thanh toán thành công (Finish Order)"""
    products = SauceProductsPage(authenticated_sauce_page)
    cart = SauceCartPage(authenticated_sauce_page)
    checkout = SauceCheckoutPage(authenticated_sauce_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("John", "Doe", "70000")
    checkout.finish_order()

    expect(checkout.complete_header).to_have_text("Thank you for your order!")
    evidence.capture_exact_file("TC_BEHAVIOR_09_order_completion_e2e.png", action_locator=checkout.finish_btn, assertion_locator=checkout.complete_header)

def test_tc_behavior_10_logout_and_back_button_trap(authenticated_sauce_page: Page, evidence):
    """TC_BEHAVIOR_10: Đăng xuất an toàn và chặn Back button phục hồi phiên"""
    login_page = SauceLoginPage(authenticated_sauce_page)
    products = SauceProductsPage(authenticated_sauce_page)

    products.logout()
    expect(authenticated_sauce_page).to_have_url("https://www.saucedemo.com/")
    expect(login_page.login_button).to_be_visible()

    authenticated_sauce_page.go_back()
    expect(login_page.login_button).to_be_visible()
    evidence.capture_exact_file("TC_BEHAVIOR_10_logout_and_back_button_trap.png", action_locator=login_page.username_input, assertion_locator=login_page.login_button)

# =========================================================================
# 5 ANOMALIES (TC_ANOMALY_01 -> TC_ANOMALY_05)
# =========================================================================

def test_tc_anomaly_01_locked_out_user_rejection(page: Page, evidence):
    """TC_ANOMALY_01: Dị thường tài khoản locked_out_user bị từ chối với thông báo khóa"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("locked_out_user", "secret_sauce")

    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("Epic sadface: Sorry, this user has been locked out.")
    evidence.capture_exact_file("TC_ANOMALY_01_locked_out_user_rejection.png", action_locator=login_page.login_button, assertion_locator=login_page.error_message)

def test_tc_anomaly_02_problem_user_broken_images(page: Page, evidence):
    """TC_ANOMALY_02: Dị thường tráo ảnh sản phẩm bằng ảnh chó lỗi sl-404 của problem_user"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("problem_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    images = page.locator(".inventory_item_img img").all()
    assert len(images) == 6
    for img in images:
        src = img.get_attribute("src") or ""
        assert "sl-404" in src

    first_broken_img = page.locator(".inventory_item_img img").first
    evidence.capture_exact_file("TC_ANOMALY_02_problem_user_broken_images.png", action_locator=products.title, assertion_locator=first_broken_img)

def test_tc_anomaly_03_problem_user_checkout_input_trap(page: Page, evidence):
    """TC_ANOMALY_03: Dị thường kẹt nhập liệu trường Last Name tại Checkout của problem_user"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("problem_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("David", "Miller", "12345")
    expect(checkout.error_msg).to_be_visible(timeout=8000)
    expect(checkout.error_msg).to_contain_text("Error: Last Name is required")
    evidence.capture_exact_file("TC_ANOMALY_03_problem_user_checkout_input_trap.png", action_locator=checkout.continue_btn, assertion_locator=checkout.error_msg)

def test_tc_anomaly_04_performance_glitch_user_latency(page: Page, evidence):
    """TC_ANOMALY_04: Dị thường độ trễ tải trang nghiêm trọng (>2.0s) của performance_glitch_user"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    start_time = time.time()
    login_page.login("performance_glitch_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=25000)
    duration = time.time() - start_time

    assert duration >= 2.0, f"Expected glitch delay >= 2.0s, but got {duration:.2f}s"
    expect(products.title).to_have_text("Products")
    evidence.capture_exact_file("TC_ANOMALY_04_performance_glitch_user_latency.png", action_locator=login_page.login_button, assertion_locator=products.title)

def test_tc_anomaly_05_error_user_remove_button_glitch(page: Page, evidence):
    """TC_ANOMALY_05: Dị thường nút Remove bị lỗi không xóa được sản phẩm đối với error_user"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    login_page.login("error_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    remove_btn = products.add_item_to_cart("Sauce Labs Onesie")
    expect(products.cart_badge).to_have_text("1")

    remove_btn.click()
    page.wait_for_timeout(1000)
    
    expect(products.cart_badge).to_have_text("1")
    evidence.capture_exact_file("TC_ANOMALY_05_error_user_remove_button_glitch.png", action_locator=remove_btn, assertion_locator=products.cart_badge)
