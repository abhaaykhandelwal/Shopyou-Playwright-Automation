import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_tc_cart_001_add_to_cart_opens_drawer_and_updates_badge(home_page, page):
    home_page.open()
    assert home_page.cart_count() == 0
    home_page.add_first_featured_to_cart()
    assert home_page.cart_count() == 1
    expect(page.locator("#cart-drawer")).to_contain_text("Your Cart (1)")


@pytest.mark.regression
def test_tc_cart_002_drawer_quantity_and_close(home_page, cart_page, page):
    home_page.open()
    home_page.add_first_featured_to_cart()
    cart_page.drawer_increase_first()
    expect(page.locator("#cart-drawer")).to_contain_text("Your Cart (2)")
    assert cart_page.cart_count() == 2

    cart_page.drawer_decrease_first()
    expect(page.locator("#cart-drawer")).to_contain_text("Your Cart (1)")
    cart_page.close_cart_drawer()


@pytest.mark.regression
def test_tc_cart_003_full_cart_update_remove_and_clear(home_page, cart_page, page):
    home_page.open()
    home_page.add_first_featured_to_cart()
    cart_page.open_full_cart()
    expect(page.locator("main")).to_contain_text("Shopping Cart (1 item)")

    with page.expect_response(lambda r: "/api/cart" in r.url and r.status == 200):
        page.locator("main button[data-testid^='cart-inc-']").first.click()
    expect(page.locator("main")).to_contain_text("Shopping Cart (2 items)")

    cart_page.remove_first_item()
    expect(page.locator("main")).to_contain_text("empty")

    home_page.open()
    home_page.add_first_featured_to_cart()
    cart_page.open_full_cart()
    cart_page.clear_cart()
    assert cart_page.cart_count() == 0


@pytest.mark.regression
def test_tc_cart_004_promo_codes_valid_and_invalid(home_page, cart_page, page):
    home_page.open()
    home_page.add_first_featured_to_cart()
    cart_page.open_full_cart()

    cart_page.apply_coupon("BADCODE")
    expect(page.locator("main")).to_contain_text('Invalid coupon code "BADCODE"')

    cart_page.apply_coupon("SAVE10")
    expect(page.locator("main")).to_contain_text("SAVE10: 10% off")
    assert cart_page.summary_amounts()["Total"] == 126.14

    cart_page.apply_coupon("SAVE20")
    expect(page.locator("main")).to_contain_text("SAVE20: 20% off")
    assert cart_page.summary_amounts()["Total"] == 113.24

    cart_page.apply_coupon("FREESHIP")
    expect(page.locator("main")).to_contain_text("FREESHIP: Free standard shipping")
    expect(page.locator("main")).to_contain_text("FREE")
    assert cart_page.summary_amounts()["Total"] == 129.06


def test_tc_cart_005_remove_applied_coupon(home_page, cart_page, page):
    home_page.open()
    home_page.add_first_featured_to_cart()
    cart_page.open_full_cart()

    cart_page.apply_coupon("SAVE10")
    expect(page.locator("main")).to_contain_text("SAVE10: 10% off")
    assert cart_page.summary_amounts()["Total"] == 126.14

    cart_page.remove_coupon()
    expect(page.locator("main")).not_to_contain_text("SAVE10: 10% off")
    assert cart_page.summary_amounts()["Total"] == 139.05
