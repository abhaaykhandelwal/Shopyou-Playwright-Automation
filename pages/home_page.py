from playwright.sync_api import expect
from pages.base_page import BasePage


class HomePage(BasePage):
    """Home page hero carousel, categories, featured grid, promo chips, and newsletter."""

    def open(self):
        self.open_home()
        expect(self.page.locator("main h1")).to_be_visible()
        expect(self.page.locator("main button:has-text('Add to Cart')").first).to_be_visible()

    def subscribe_newsletter(self, email: str):
        self.page.locator("#newsletter-email").fill(email)
        self.page.locator("#newsletter-form button[type='submit']").click()

    def add_first_featured_to_cart(self):
        self.page.locator("main button:has-text('Add to Cart')").first.click()
        expect(self.page.locator("#cart-drawer")).to_be_visible()

    def click_nav_link(self, testid: str):
        self.page.get_by_test_id(testid).click()

    def next_hero_slide(self):
        self.page.get_by_test_id("hero-next").click()

    def prev_hero_slide(self):
        self.page.get_by_test_id("hero-prev").click()

    def type_header_search_live(self, query: str):
        inp = self.page.locator("#header-search-input")
        inp.click()
        inp.press_sequentially(query, delay=30)
        expect(self.page.locator("[data-testid^='search-result-']").first).to_be_visible()
