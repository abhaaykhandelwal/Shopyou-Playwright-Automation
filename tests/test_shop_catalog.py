import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_tc_shop_001_catalog_count_and_pagination(shop_page, page):
    shop_page.open()
    shown, total = shop_page.get_showing_counts()
    assert shown == 8
    assert total == 18

    with page.expect_response(lambda r: "/api/products" in r.url and r.status == 200):
        page.locator("main button:has-text('Next »')").click()
    expect(page.locator("main")).to_contain_text("Showing 8 of 18 products")

    with page.expect_response(lambda r: "/api/products" in r.url and r.status == 200):
        page.locator("main button:has-text('« Prev')").click()
    expect(page.locator("main")).to_contain_text("KeyCraft Mechanical Keyboard")


@pytest.mark.regression
def test_tc_shop_002_category_filter_and_clear_all(shop_page, page):
    shop_page.open()
    shop_page.select_category("Electronics")
    _, total = shop_page.get_showing_counts()
    assert 0 < total < 18
    expect(page.locator("main")).to_contain_text("Electronics")

    shop_page.clear_all_filters()
    shown_after, total_after = shop_page.get_showing_counts()
    assert shown_after == 8
    assert total_after == 18


@pytest.mark.regression
def test_tc_shop_003_search_price_rating_and_instock_filters(shop_page, page):
    shop_page.open()
    shop_page.search("Keyboard")
    _, total = shop_page.get_showing_counts()
    assert total >= 1
    expect(page.locator("main")).to_contain_text("KeyCraft Mechanical Keyboard")

    shop_page.clear_all_filters()
    shop_page.apply_price_range(min_price="50", max_price="150")
    prices = shop_page.get_displayed_prices()
    assert prices and all(50.0 <= p <= 150.0 for p in prices), f"Prices out of range: {prices}"

    shop_page.select_min_rating("4.5")
    shop_page.toggle_in_stock_only(True)
    _, filtered_total = shop_page.get_showing_counts()
    assert filtered_total >= 1


@pytest.mark.regression
def test_tc_shop_004_sorting_page_size_and_view_toggle(shop_page, page):
    shop_page.open()
    shop_page.sort_by("price-asc")
    asc_prices = shop_page.get_displayed_prices()
    assert asc_prices == sorted(asc_prices), f"Expected ascending prices, got {asc_prices}"

    shop_page.sort_by("price-desc")
    desc_prices = shop_page.get_displayed_prices()
    assert desc_prices == sorted(desc_prices, reverse=True), f"Expected descending prices, got {desc_prices}"

    shop_page.set_page_size("12")
    shown, _ = shop_page.get_showing_counts()
    assert shown == 12

    toggle_btn = page.locator("#view-toggle-btn")
    initial_label = toggle_btn.inner_text().strip()
    toggle_btn.click()
    assert toggle_btn.inner_text().strip() != initial_label


def test_tc_shop_005_quick_view_modal(shop_page, page):
    shop_page.open()
    page.locator("button[aria-label^='Quick view']").first.click()
    modal_close = page.locator("#app-modal-close")
    expect(modal_close).to_be_visible()
    modal_close.click()
    expect(modal_close).to_be_hidden()


def test_tc_shop_006_quick_view_actions(shop_page, page):
    shop_page.open()
    page.locator("button[aria-label^='Quick view']").first.click()
    expect(page.get_by_test_id("qv-full-details")).to_be_visible()
    page.get_by_test_id("qv-full-details").click()
    expect(page.locator("#pdp-add-btn")).to_be_visible()
    assert "#product/" in page.url

    shop_page.open()
    page.locator("button[aria-label^='Quick view']").first.click()
    page.get_by_test_id("qv-add-to-cart").click()
    expect(page.locator("#cart-drawer")).to_be_visible()
    assert shop_page.cart_count() == 1


def test_tc_shop_007_empty_catalog_search_state(shop_page, page):
    shop_page.open()
    shop_page.search("xyznonexistent999")
    expect(page.get_by_test_id("shop-empty-state")).to_be_visible()
