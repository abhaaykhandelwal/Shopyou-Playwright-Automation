import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_tc_home_001_home_page_loads_with_sections(home_page, page):
    console_errors = []
    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

    home_page.open()
    expect(page).to_have_title("ShopYou — Modern Online Store")
    expect(page.locator("main h1")).to_contain_text("Everyday Tech Built to Move With You")

    for heading in ["Shop by Category", "Featured Picks", "Save More With Promo Codes", "Top Rated by Customers"]:
        expect(page.locator("main")).to_contain_text(heading)

    for cat in ["Electronics", "Fashion", "Home & Living", "Accessories", "Sports"]:
        expect(page.locator("main h3", has_text=cat).first).to_be_visible()

    assert console_errors == [], f"Unexpected console errors: {console_errors}"


@pytest.mark.smoke
def test_tc_home_002_top_navigation_links(home_page, page):
    home_page.open()

    home_page.click_nav_link("nav-shop")
    expect(page).to_have_url(f"{home_page.base_url}#shop")

    home_page.click_nav_link("nav-cat-electronics")
    assert "#shop?category=Electronics" in page.url

    home_page.click_nav_link("nav-support")
    expect(page.locator("main h1")).to_contain_text("Help & Support Center")

    home_page.click_nav_link("nav-wishlist")
    expect(page.locator("main")).to_contain_text("Your wishlist is empty")

    home_page.click_nav_link("nav-account")
    expect(page.locator("main h1")).to_contain_text("Sign in to ShopYou")


def test_tc_home_003_header_global_search(home_page, page):
    home_page.open()
    home_page.header_search("keyboard")
    expect(page.locator("main")).to_contain_text("KeyCraft Mechanical Keyboard")
    assert "#shop" in page.url


def test_tc_home_004_newsletter_subscription(home_page, page):
    home_page.open()
    home_page.subscribe_newsletter("automation.qa@shopyou.local")
    expect(page.locator("body")).to_contain_text("SAVE10")


def test_tc_home_005_terms_link_and_reset_demo_data(home_page, page):
    home_page.open()
    assert page.get_by_test_id("footer-terms-link").get_attribute("href") == "/terms.html"
    assert page.request.get(f"{home_page.base_url}terms.html").status == 200

    home_page.add_first_featured_to_cart()
    assert home_page.cart_count() == 1
    home_page.close_cart_drawer()
    home_page.reset_demo_data()
    assert home_page.cart_count() == 0


def test_tc_home_006_hero_carousel_navigation(home_page, page):
    home_page.open()
    first_h1 = page.locator("main h1").inner_text().strip()
    home_page.next_hero_slide()
    expect(page.locator("main h1")).not_to_have_text(first_h1)
    home_page.prev_hero_slide()
    expect(page.locator("main h1")).to_have_text(first_h1)


def test_tc_home_007_promo_chips_and_deal_iframe(home_page, cart_page, page):
    home_page.open()
    home_page.add_first_featured_to_cart()
    home_page.close_cart_drawer()

    with page.expect_response(lambda r: "/api/cart/coupon" in r.url and r.status == 200):
        page.get_by_test_id("apply-SAVE10").click()

    deal_frame = page.frame_locator("[data-testid='promo-deal-iframe']")
    claim_btn = deal_frame.locator("button:has-text('Claim DEAL15')")
    expect(claim_btn).to_be_visible()
    with page.expect_response(lambda r: "/api/cart/coupon" in r.url and r.status == 200):
        claim_btn.click()

    cart_page.open_full_cart()
    expect(page.locator("main")).to_contain_text("DEAL15")


def test_tc_home_008_header_live_search_dropdown(home_page, page):
    home_page.open()
    home_page.type_header_search_live("Aero")
    first_result = page.locator("[data-testid^='search-result-']").first
    expect(first_result).to_contain_text("Aero")
    first_result.click()
    expect(page.locator("#pdp-add-btn")).to_be_visible()
    assert "#product/" in page.url
