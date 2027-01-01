import pytest
from playwright.sync_api import expect


def test_tc_wish_001_empty_wishlist_state(home_page, page):
    home_page.open_hash("#wishlist")
    expect(page.locator("main")).to_contain_text("Your wishlist is empty")
    expect(page.locator("main a", has_text="Explore Catalog")).to_be_visible()


@pytest.mark.smoke
def test_tc_wish_002_add_and_remove_wishlist_item(home_page, page):
    home_page.open()
    with page.expect_response(lambda r: "/api/wishlist" in r.url and r.status == 200):
        page.locator("main button[aria-label='Add to wishlist']").first.click()

    home_page.open_hash("#wishlist")
    expect(page.locator("main")).to_contain_text("Saved Wishlist (1)")
    expect(page.locator("main")).to_contain_text("KeyCraft Mechanical Keyboard")

    with page.expect_response(lambda r: "/api/wishlist" in r.url and r.status == 200):
        page.get_by_test_id("clear-wishlist-btn").click()
    expect(page.locator("main")).to_contain_text("Your wishlist is empty")
