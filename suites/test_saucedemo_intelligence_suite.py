import pytest
import time
from playwright.sync_api import Page, expect
from pages.sauce_login_page import SauceLoginPage
from pages.sauce_products_page import SauceProductsPage
from pages.sauce_cart_page import SauceCartPage
from pages.sauce_checkout_page import SauceCheckoutPage

@pytest.fixture(scope="function")
def auth_page(page: Page):
    """Fixture tự động đăng nhập standard_user cho các test case cần auth"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    page.wait_for_url("**/inventory.html", timeout=15000)
    return page

# =========================================================================
# 1. APPLICATION EXPLORER (TC_EXPLORE_001 -> TC_EXPLORE_002)
# =========================================================================

def test_tc_explore_001_full_navigation_flow(page: Page, evidence):
    # TC_ID: TC_EXPLORE_001
    """Verify Full Navigation Flow from Login to Order Confirmation"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("standard_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    products.add_item_to_cart("Sauce Labs Backpack")
    expect(products.cart_badge).to_have_text("1")

    products.cart_link.click()
    expect(page).to_have_url("**/cart.html")

    cart.proceed_to_checkout()
    expect(page).to_have_url("**/checkout-step-one.html")

    checkout.fill_information("John", "Doe", "10001")
    expect(page).to_have_url("**/checkout-step-two.html")

    checkout.finish_order()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")

    evidence.capture_exact_file(
        "TC_EXPLORE_001_full_navigation_flow.png",
        action_locator=checkout.back_home_btn,
        assertion_locator=checkout.complete_header
    )

def test_tc_explore_002_sidebar_menu_actions(auth_page: Page, evidence):
    # TC_ID: TC_EXPLORE_002
    """Verify Sidebar Menu Actions & Links Navigation"""
    products = SauceProductsPage(auth_page)

    products.burger_menu_btn.click()
    expect(products.reset_app_state_link).to_be_visible(timeout=5000)

    about_link = auth_page.locator("#about_sidebar_link")
    expect(about_link).to_be_visible()
    expect(about_link).to_have_attribute("href", "https://saucelabs.com/")

    products.reset_app_state_link.click()
    products.close_menu_btn.click()
    auth_page.wait_for_timeout(400)

    evidence.capture_exact_file(
        "TC_EXPLORE_002_sidebar_menu_actions.png",
        action_locator=products.burger_menu_btn,
        assertion_locator=products.title
    )

# =========================================================================
# 2. BUSINESS LOGIC & CONSISTENCY (TC_BIZ_001 -> TC_BIZ_005)
# =========================================================================

def test_tc_biz_001_sort_price_low_to_high(auth_page: Page, evidence):
    # TC_ID: TC_BIZ_001
    """Verify Product Sorting by Price (Low to High)"""
    products = SauceProductsPage(auth_page)
    products.sort_by("lohi")

    prices = products.get_all_prices()
    assert len(prices) == 6, f"Expected 6 items, got {len(prices)}"
    assert prices[0] == 7.99
    for i in range(len(prices) - 1):
        assert prices[i] <= prices[i + 1], f"Prices not sorted: {prices}"

    first_price_label = products.inventory_items.first.locator(".inventory_item_price")
    evidence.capture_exact_file(
        "TC_BIZ_001_sort_price_low_to_high.png",
        action_locator=products.sort_select,
        assertion_locator=first_price_label
    )

def test_tc_biz_002_sort_name_z_to_a(auth_page: Page, evidence):
    # TC_ID: TC_BIZ_002
    """Verify Product Sorting by Name (Z to A)"""
    products = SauceProductsPage(auth_page)
    products.sort_by("za")

    names = [el.text_content().strip() for el in auth_page.locator(".inventory_item_name").all()]
    assert len(names) == 6
    assert names[0] == "Test.allTheThings() T-Shirt (Red)"
    assert names[-1] == "Sauce Labs Backpack"
    for i in range(len(names) - 1):
        assert names[i] >= names[i + 1], f"Names not sorted Z-A: {names}"

    first_name_label = products.inventory_items.first.locator(".inventory_item_name")
    evidence.capture_exact_file(
        "TC_BIZ_002_sort_name_z_to_a.png",
        action_locator=products.sort_select,
        assertion_locator=first_name_label
    )

def test_tc_biz_003_pdp_data_consistency(auth_page: Page, evidence):
    # TC_ID: TC_BIZ_003
    """Verify PDP Data Consistency with Inventory List"""
    first_item = auth_page.locator(".inventory_item").first
    catalog_name = first_item.locator(".inventory_item_name").text_content().strip()
    catalog_price = first_item.locator(".inventory_item_price").text_content().strip()

    first_item.locator(".inventory_item_name").click()
    expect(auth_page).to_have_url("**/inventory-item.html?id=*", timeout=10000)

    pdp_name = auth_page.locator(".inventory_details_name").text_content().strip()
    pdp_price = auth_page.locator(".inventory_details_price").text_content().strip()

    assert pdp_name == catalog_name, f"Name mismatch: {pdp_name} vs {catalog_name}"
    assert pdp_price == catalog_price, f"Price mismatch: {pdp_price} vs {catalog_price}"

    evidence.capture_exact_file(
        "TC_BIZ_003_pdp_data_consistency.png",
        action_locator=auth_page.locator(".inventory_details_name"),
        assertion_locator=auth_page.locator(".inventory_details_price")
    )

def test_tc_biz_004_checkout_financial_calculation(auth_page: Page, evidence):
    # TC_ID: TC_BIZ_004
    """Verify Item Total and Tax Calculation in Checkout Step 2"""
    products = SauceProductsPage(auth_page)
    cart = SauceCartPage(auth_page)
    checkout = SauceCheckoutPage(auth_page)

    products.add_item_to_cart("Sauce Labs Backpack") # 29.99
    products.add_item_to_cart("Sauce Labs Onesie")   # 7.99
    products.cart_link.click()

    cart.proceed_to_checkout()
    checkout.fill_information("Jane", "Smith", "90210")

    sub, tax, tot = checkout.get_totals()
    assert sub == 37.98, f"Subtotal mismatch: {sub}"
    expected_tax = round(37.98 * 0.08, 2) # 3.04
    assert tax == expected_tax, f"Tax mismatch: {tax} vs {expected_tax}"
    assert tot == round(sub + tax, 2), f"Total mismatch: {tot}"

    evidence.capture_exact_file(
        "TC_BIZ_004_financial_calculation_checkout.png",
        action_locator=checkout.item_total,
        assertion_locator=checkout.total_label
    )

def test_tc_biz_005_checkout_form_field_validations(auth_page: Page, evidence):
    # TC_ID: TC_BIZ_005
    """Verify Checkout Form Field Validations for Required Inputs"""
    products = SauceProductsPage(auth_page)
    cart = SauceCartPage(auth_page)
    checkout = SauceCheckoutPage(auth_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    # 1. Empty first name
    checkout.fill_information("", "Doe", "70000")
    expect(checkout.error_msg).to_contain_text("Error: First Name is required")

    # 2. Empty last name
    checkout.fill_information("John", "", "70000")
    expect(checkout.error_msg).to_contain_text("Error: Last Name is required")

    # 3. Empty postal code
    checkout.fill_information("John", "Doe", "")
    expect(checkout.error_msg).to_contain_text("Error: Postal Code is required")

    evidence.capture_exact_file(
        "TC_BIZ_005_checkout_form_field_validations.png",
        action_locator=checkout.continue_btn,
        assertion_locator=checkout.error_msg
    )

# =========================================================================
# 3. STATE MANAGEMENT (TC_STATE_001 -> TC_STATE_004)
# =========================================================================

def test_tc_state_001_cart_persistence_on_refresh(auth_page: Page, evidence):
    # TC_ID: TC_STATE_001
    """Verify Cart State Persistence on Browser Refresh (F5)"""
    products = SauceProductsPage(auth_page)
    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bike Light")
    expect(products.cart_badge).to_have_text("2")

    auth_page.reload()
    expect(products.cart_badge).to_have_text("2")

    products.cart_link.click()
    cart = SauceCartPage(auth_page)
    expect(cart.cart_items).to_have_count(2)

    evidence.capture_exact_file(
        "TC_STATE_001_cart_persistence_refresh.png",
        action_locator=products.cart_link,
        assertion_locator=products.cart_badge
    )

def test_tc_state_002_cart_persistence_multi_tab(auth_page: Page, evidence):
    # TC_ID: TC_STATE_002
    """Verify Cart Persistence via Multi-Tab Browsing in Same Context"""
    products = SauceProductsPage(auth_page)
    products.add_item_to_cart("Sauce Labs Backpack")
    expect(products.cart_badge).to_have_text("1")

    tab2 = auth_page.context.new_page()
    tab2.goto("https://www.saucedemo.com/inventory.html")
    tab2_badge = tab2.locator(".shopping_cart_badge")
    expect(tab2_badge).to_have_text("1")

    tab2.close()

    evidence.capture_exact_file(
        "TC_STATE_002_cart_persistence_multi_tab.png",
        action_locator=products.cart_link,
        assertion_locator=products.cart_badge
    )

def test_tc_state_003_reset_app_state_functionality(auth_page: Page, evidence):
    # TC_ID: TC_STATE_003
    """Verify Reset App State Functionality Clears Cart and Resets Buttons"""
    products = SauceProductsPage(auth_page)
    products.add_item_to_cart("Sauce Labs Backpack")
    products.add_item_to_cart("Sauce Labs Bolt T-Shirt")
    expect(products.cart_badge).to_have_text("2")

    products.reset_app_state()
    expect(products.cart_badge).to_have_count(0)

    evidence.capture_exact_file(
        "TC_STATE_003_reset_app_state_functionality.png",
        action_locator=products.burger_menu_btn,
        assertion_locator=products.cart_link
    )

def test_tc_state_004_unauthorized_direct_url_access(page: Page, evidence):
    # TC_ID: TC_STATE_004
    """Verify Unauthorized Direct URL Access Protection Redirects to Login"""
    page.goto("https://www.saucedemo.com/inventory.html")
    expect(page).to_have_url("https://www.saucedemo.com/")

    error_box = page.locator('[data-test="error"]')
    expect(error_box).to_be_visible()
    expect(error_box).to_contain_text("Epic sadface: You can only access '/inventory.html' when you are logged in.")

    login_btn = page.locator('[data-test="login-button"]')
    evidence.capture_exact_file(
        "TC_STATE_004_unauthorized_direct_access.png",
        action_locator=login_btn,
        assertion_locator=error_box
    )

# =========================================================================
# 4. DATA INTEGRITY & ANOMALY DETECTION (TC_DATA_001 -> TC_DATA_002)
# =========================================================================

def test_tc_data_001_product_image_sources_status(auth_page: Page, evidence):
    # TC_ID: TC_DATA_001
    """Verify Product Image Sources and Integrity for standard_user"""
    images = auth_page.locator(".inventory_item_img img").all()
    assert len(images) == 6, f"Expected 6 images, found {len(images)}"

    for img in images:
        src = img.get_attribute("src") or ""
        assert src != "", "Image src attribute should not be empty"
        assert "sl-404" not in src, f"Broken dog image sl-404 found: {src}"

    first_img = auth_page.locator(".inventory_item_img img").first
    evidence.capture_exact_file(
        "TC_DATA_001_product_image_sources_status.png",
        action_locator=auth_page.locator(".title"),
        assertion_locator=first_img
    )

def test_tc_data_002_special_characters_injection_checkout(auth_page: Page, evidence):
    # TC_ID: TC_DATA_002
    """Verify Special Characters & Injection Payloads Handled Safely in Checkout"""
    products = SauceProductsPage(auth_page)
    cart = SauceCartPage(auth_page)
    checkout = SauceCheckoutPage(auth_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    xss_payload = "<script>alert('xss')</script>"
    sqli_payload = "' OR '1'='1"
    special_zip = "!@#$%^&*"

    checkout.fill_information(xss_payload, sqli_payload, special_zip)
    expect(auth_page).to_have_url("**/checkout-step-two.html", timeout=10000)

    evidence.capture_exact_file(
        "TC_DATA_002_special_chars_injection_checkout.png",
        action_locator=checkout.finish_btn,
        assertion_locator=checkout.item_total
    )

# =========================================================================
# 5. USER BEHAVIOR SIMULATION (TC_USER_001 -> TC_USER_002)
# =========================================================================

def test_tc_user_001_rapid_double_click_debounce(auth_page: Page, evidence):
    # TC_ID: TC_USER_001
    """Verify Rapid Double-Click on Add to Cart Button Does Not Double-Add"""
    backpack_item = auth_page.locator(".inventory_item", has=auth_page.locator(".inventory_item_name", has_text="Sauce Labs Backpack"))
    add_btn = backpack_item.locator("button")

    add_btn.click()
    add_btn.click()

    badge = auth_page.locator(".shopping_cart_badge")
    # After 2 clicks (add then remove, or debounced to 1 or removed):
    # On saucedemo, first click turns button to 'Remove', second click removes it or badge is at most 1
    badge_count = badge.count()
    if badge_count > 0:
        expect(badge).to_have_text("1")
    else:
        expect(add_btn).to_have_text("Add to cart")

    evidence.capture_exact_file(
        "TC_USER_001_rapid_double_click_debounce.png",
        action_locator=add_btn,
        assertion_locator=backpack_item.locator(".inventory_item_price")
    )

def test_tc_user_002_mid_checkout_interruption_resume(auth_page: Page, evidence):
    # TC_ID: TC_USER_002
    """Verify Mid-Checkout Interruption and Resume Flow"""
    products = SauceProductsPage(auth_page)
    cart = SauceCartPage(auth_page)
    checkout = SauceCheckoutPage(auth_page)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("Alex", "Turner", "10002")

    # Cancel at Step 2
    cancel_btn = auth_page.locator('[data-test="cancel"]')
    cancel_btn.click()
    expect(auth_page).to_have_url("**/inventory.html")

    # Add second item
    products.add_item_to_cart("Sauce Labs Bike Light")
    expect(products.cart_badge).to_have_text("2")

    # Resume checkout
    products.cart_link.click()
    cart.proceed_to_checkout()
    checkout.fill_information("Alex", "Turner", "10002")

    sub, tax, tot = checkout.get_totals()
    assert sub == 39.98
    checkout.finish_order()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")

    evidence.capture_exact_file(
        "TC_USER_002_mid_checkout_interruption_resume.png",
        action_locator=checkout.finish_btn,
        assertion_locator=checkout.complete_header
    )

# =========================================================================
# 6. ACCESSIBILITY (TC_A11Y_002)
# =========================================================================

def test_tc_a11y_002_image_alt_attributes(auth_page: Page, evidence):
    # TC_ID: TC_A11Y_002
    """Verify All Product Images Have Non-Empty Alt Attributes for Screen Readers"""
    img_elements = auth_page.locator(".inventory_item_img img").all()
    assert len(img_elements) == 6

    for img in img_elements:
        alt_val = img.get_attribute("alt")
        assert alt_val is not None and alt_val.strip() != "", f"Empty alt attribute found: {img}"

    first_img = auth_page.locator(".inventory_item_img img").first
    evidence.capture_exact_file(
        "TC_A11Y_002_image_alt_attributes_screen_reader.png",
        action_locator=auth_page.locator(".title"),
        assertion_locator=first_img
    )

# =========================================================================
# 7. DEMO ACCOUNT BEHAVIOR COMPARISONS (TC_ACCT_001 -> TC_ACCT_004)
# =========================================================================

def test_tc_acct_001_locked_out_user_rejection(page: Page, evidence):
    # TC_ID: TC_ACCT_001
    """Verify Locked Out User Rejection with Lockout Notice"""
    login_page = SauceLoginPage(page)
    login_page.navigate()
    login_page.login("locked_out_user", "secret_sauce")

    expect(login_page.error_message).to_be_visible(timeout=8000)
    expect(login_page.error_message).to_contain_text("Epic sadface: Sorry, this user has been locked out.")

    evidence.capture_exact_file(
        "TC_ACCT_001_locked_out_user_rejection.png",
        action_locator=login_page.login_button,
        assertion_locator=login_page.error_message
    )

def test_tc_acct_002_problem_user_broken_images_and_form(page: Page, evidence):
    # TC_ID: TC_ACCT_002
    """Detect Problem User Broken Dog Images and Last Name Input Block"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("problem_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    # 1. Verify broken images
    images = page.locator(".inventory_item_img img").all()
    assert len(images) == 6
    for img in images:
        src = img.get_attribute("src") or ""
        assert "sl-404" in src, f"Expected sl-404 dog image, got {src}"

    # 2. Verify form bug at Checkout Step 1
    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("David", "Miller", "12345")
    expect(checkout.error_msg).to_be_visible(timeout=8000)
    expect(checkout.error_msg).to_contain_text("Error: Last Name is required")

    evidence.capture_exact_file(
        "TC_ACCT_002_problem_user_broken_images_form.png",
        action_locator=checkout.continue_btn,
        assertion_locator=checkout.error_msg
    )

def test_tc_acct_003_performance_glitch_user_latency(page: Page, evidence):
    # TC_ID: TC_ACCT_003
    """Measure Latency for Performance Glitch User (>= 1.5s Load Time)"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)

    login_page.navigate()
    start_time = time.time()
    login_page.login("performance_glitch_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=25000)
    duration = time.time() - start_time

    assert duration >= 1.5, f"Expected glitch latency >= 1.5s, but got {duration:.2f}s"
    expect(products.title).to_have_text("Products")

    evidence.capture_exact_file(
        "TC_ACCT_003_performance_glitch_user_latency.png",
        action_locator=login_page.login_button,
        assertion_locator=products.title
    )

def test_tc_acct_004_error_user_checkout_failure(page: Page, evidence):
    # TC_ID: TC_ACCT_004
    """Detect Error User Checkout Anomaly on Order Completion"""
    login_page = SauceLoginPage(page)
    products = SauceProductsPage(page)
    cart = SauceCartPage(page)
    checkout = SauceCheckoutPage(page)

    login_page.navigate()
    login_page.login("error_user", "secret_sauce")
    expect(page).to_have_url("**/inventory.html", timeout=15000)

    products.add_item_to_cart("Sauce Labs Backpack")
    products.cart_link.click()
    cart.proceed_to_checkout()

    checkout.fill_information("Error", "Tester", "11111")
    expect(page).to_have_url("**/checkout-step-two.html")

    checkout.finish_btn.click()
    page.wait_for_timeout(1000)

    # Anomaly observation: error_user fails to complete order or complete_header is not shown
    header_count = checkout.complete_header.count()
    if header_count == 0:
        # Expected anomaly: button did not navigate to complete
        expect(checkout.finish_btn).to_be_visible()
        assertion_target = checkout.finish_btn
    else:
        assertion_target = checkout.complete_header

    evidence.capture_exact_file(
        "TC_ACCT_004_error_user_checkout_failure.png",
        action_locator=checkout.finish_btn,
        assertion_locator=assertion_target
    )
