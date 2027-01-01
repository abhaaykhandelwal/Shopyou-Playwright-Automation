import pytest
from playwright.sync_api import expect


def _start_checkout(home_page, checkout_page, step: str = "shipping"):
    """Add a product to cart and advance the checkout wizard to the target step."""
    home_page.open()
    home_page.add_first_featured_to_cart()
    checkout_page.open()
    if step == "shipping":
        return
    checkout_page.fill_shipping()
    checkout_page.next_from_shipping()
    if step == "delivery":
        return
    checkout_page.next_from_delivery()


@pytest.mark.regression
def test_tc_chk_001_shipping_validation_and_advance(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="shipping")

    checkout_page.next_from_shipping()
    expect(page.locator("#co-fullname")).to_be_visible()

    checkout_page.fill_shipping()
    checkout_page.next_from_shipping()
    expect(page.locator("main")).to_contain_text("Choose Delivery Method")


@pytest.mark.regression
def test_tc_chk_002_delivery_method_updates_order_summary(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="delivery")

    checkout_page.select_delivery("express")
    expect(page.locator("main")).to_contain_text("$19.99")

    checkout_page.select_delivery("standard")
    expect(page.locator("main")).to_contain_text("$9.99")
    checkout_page.next_from_delivery()
    expect(page.locator("main")).to_contain_text("Payment Method")


@pytest.mark.regression
def test_tc_chk_003_payment_tabs_and_card_validation(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="payment")

    checkout_page.select_payment_tab("upi")
    checkout_page.select_payment_tab("cod")
    checkout_page.select_payment_tab("card")

    checkout_page.fill_card(name="Test", number="1234", expiry="12/28", cvv="12")
    checkout_page.next_from_payment()
    expect(page.locator("#co-card-num")).to_be_visible()

    checkout_page.fill_card()
    checkout_page.next_from_payment()
    expect(page.locator("main")).to_contain_text("Review & Place Order")


@pytest.mark.smoke
def test_tc_chk_004_review_terms_gate_and_place_order(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="payment")
    checkout_page.select_payment_tab("cod")
    checkout_page.next_from_payment()

    checkout_page.place_order()
    expect(page.locator("main")).to_contain_text("Please accept the Terms & Return Policy checkbox first.")

    checkout_page.accept_terms()
    checkout_page.place_order()
    expect(page.locator("main")).to_contain_text("Thank You! Order Confirmed")
    expect(page.locator("main")).to_contain_text("ORD-")
    assert checkout_page.cart_count() == 0


def test_tc_chk_005_nextday_delivery_updates_total(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="delivery")
    checkout_page.select_delivery("nextday")
    expect(page.locator("main")).to_contain_text("$29.99")


def test_tc_chk_006_upi_full_checkout_confirmation(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="payment")
    checkout_page.select_payment_tab("upi")
    checkout_page.fill_upi("qa.user@okbank")
    checkout_page.next_from_payment()

    checkout_page.accept_terms()
    checkout_page.place_order()
    expect(page.locator("main")).to_contain_text("Thank You! Order Confirmed")
    expect(page.locator("main")).to_contain_text("UPI")


def test_tc_chk_007_card_checkout_and_invoice_download(home_page, checkout_page, page):
    _start_checkout(home_page, checkout_page, step="payment")
    checkout_page.select_payment_tab("card")
    checkout_page.fill_card()
    checkout_page.next_from_payment()

    checkout_page.accept_terms()
    checkout_page.place_order()
    expect(page.locator("main")).to_contain_text("Thank You! Order Confirmed")

    with page.expect_download() as dl_info:
        page.get_by_test_id("download-invoice-btn").click()
    assert dl_info.value.suggested_filename.endswith(".txt")
