from playwright.sync_api import expect
from pages.base_page import BasePage


class ProductDetailPage(BasePage):
    """Product detail view: variant pickers, quantity controls, wishlist, and reviews."""

    def open_product(self, product_id: int = 3):
        self.open_hash(f"#product/{product_id}")
        expect(self.page.locator("#pdp-add-btn")).to_be_visible()

    def select_variant(self, label: str):
        self.page.locator(f"main button:has-text('{label}')").click()

    def increase_qty(self, times: int = 1):
        for _ in range(times):
            self.page.locator("#pdp-qty-inc").click()

    def decrease_qty(self, times: int = 1):
        for _ in range(times):
            self.page.locator("#pdp-qty-dec").click()

    def quantity_value(self) -> int:
        return int(self.page.locator("#pdp-qty-input").input_value())

    def add_to_cart(self):
        self.page.locator("#pdp-add-btn").click()
        expect(self.page.locator("#cart-drawer")).to_be_visible()

    def buy_now(self):
        self.page.locator("#pdp-buy-btn").click()
        expect(self.page.locator("#co-fullname")).to_be_visible()

    def toggle_wishlist(self):
        with self.page.expect_response(lambda r: "/api/wishlist" in r.url and r.status == 200):
            self.page.locator("#pdp-wish-btn").click()

    def submit_review(
        self,
        author: str,
        rating: str,
        title: str,
        comment: str,
        file_payload: dict | None = None,
    ):
        self.page.locator("#rev-author").fill(author)
        self.page.locator("#rev-rating").select_option(rating)
        self.page.locator("#rev-title").fill(title)
        self.page.locator("#rev-comment").fill(comment)
        if file_payload:
            self.page.locator("#rev-file").set_input_files(file_payload)
        self.page.locator("main button:has-text('Submit Review')").click()
        expect(self.page.locator("main")).to_contain_text(title)
