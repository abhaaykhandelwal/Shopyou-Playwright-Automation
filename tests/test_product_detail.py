import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_tc_pdp_001_product_details_specs_and_related(pdp_page, page):
    pdp_page.open_product(3)
    expect(page.locator("main h1")).to_contain_text("KeyCraft Mechanical Keyboard")
    expect(page.locator("main")).to_contain_text("$119.50")
    expect(page.locator("main")).to_contain_text("In Stock")
    expect(page.locator("main")).to_contain_text("Hot-swappable")
    expect(page.locator("main")).to_contain_text("Related Products")


@pytest.mark.regression
def test_tc_pdp_002_variant_selection_and_quantity(pdp_page, page):
    pdp_page.open_product(3)
    pdp_page.select_variant("Slate Black")
    pdp_page.select_variant("Linear Red")
    expect(page.locator("main")).to_contain_text("Color: Slate Black")
    expect(page.locator("main")).to_contain_text("Option / Size: Linear Red")

    assert pdp_page.quantity_value() == 1
    pdp_page.increase_qty(2)
    assert pdp_page.quantity_value() == 3
    pdp_page.decrease_qty(1)
    assert pdp_page.quantity_value() == 2


@pytest.mark.regression
def test_tc_pdp_003_add_to_cart_and_buy_now(pdp_page, page):
    pdp_page.open_product(3)
    pdp_page.add_to_cart()
    expect(page.locator("#cart-drawer")).to_contain_text("KeyCraft Mechanical Keyboard")
    pdp_page.close_cart_drawer()

    pdp_page.buy_now()
    assert "#checkout" in page.url


def test_tc_pdp_004_wishlist_toggle_from_pdp(pdp_page, page):
    pdp_page.open_product(3)
    pdp_page.toggle_wishlist()
    pdp_page.open_hash("#wishlist")
    expect(page.locator("main")).to_contain_text("KeyCraft Mechanical Keyboard")


def test_tc_pdp_005_submit_customer_review(pdp_page, page):
    pdp_page.open_product(3)
    pdp_page.submit_review(
        author="QA Automation",
        rating="5",
        title="Great tactile switches",
        comment="Verified via automated Playwright test run.",
    )
    expect(page.locator("main")).to_contain_text("Great tactile switches")
    expect(page.locator("main")).to_contain_text("QA Automation")


def test_tc_pdp_006_shadow_dom_badge_and_review_upload(pdp_page, page):
    pdp_page.open_product(3)
    shadow_pill = page.get_by_test_id("shadow-verified-pill")
    expect(shadow_pill).to_be_visible()
    expect(shadow_pill).to_contain_text("Verified Quality")

    pdp_page.submit_review(
        author="QA Upload",
        rating="5",
        title="Review with attachment",
        comment="Uploaded sample proof file via Playwright.",
        file_payload={"name": "proof.txt", "mimeType": "text/plain", "buffer": b"ShopYou QA proof"},
    )
    expect(page.locator("main")).to_contain_text("Review with attachment")
