import re
from playwright.sync_api import expect
from pages.base_page import BasePage


class ShopPage(BasePage):
    """Catalog search, filtering, sorting, pagination, and product grid inspection."""

    def open(self):
        self.open_hash("#shop")
        expect(self.page.locator("#shop-sort")).to_be_visible()
        expect(self.page.locator("main")).to_contain_text("Showing ")

    def _run_and_wait_products(self, action):
        with self.page.expect_response(lambda r: "/api/products" in r.url and r.status == 200):
            action()
        expect(self.page.locator("main")).not_to_contain_text("Loading products...")

    def search(self, keyword: str):
        self._run_and_wait_products(lambda: self.page.locator("#shop-search-input").fill(keyword))

    def select_category(self, category_value: str):
        self._run_and_wait_products(
            lambda: self.page.locator(f"input[name='filter-category'][value='{category_value}']").check()
        )

    def apply_price_range(self, min_price: str = "", max_price: str = ""):
        if min_price:
            self.page.locator("#filter-min-price").fill(min_price)
        if max_price:
            self.page.locator("#filter-max-price").fill(max_price)
        self._run_and_wait_products(lambda: self.page.locator("#apply-price-btn").click())

    def select_min_rating(self, rating_value: str):
        self._run_and_wait_products(lambda: self.page.locator("#filter-rating").select_option(rating_value))

    def toggle_in_stock_only(self, checked: bool = True):
        box = self.page.locator("#filter-instock")
        self._run_and_wait_products(lambda: box.check() if checked else box.uncheck())

    def clear_all_filters(self):
        self._run_and_wait_products(lambda: self.page.locator("#clear-filters-btn").click())

    def sort_by(self, sort_value: str):
        self._run_and_wait_products(lambda: self.page.locator("#shop-sort").select_option(sort_value))

    def set_page_size(self, size: str):
        self._run_and_wait_products(lambda: self.page.locator("#shop-page-size").select_option(size))

    def get_displayed_prices(self) -> list[float]:
        return self.page.evaluate(
            """() => {
                const cards = [...document.querySelectorAll('main article, main .product-card, main [class*="card"]')];
                const out = [];
                for (const c of cards) {
                    if (!c.querySelector("button") || !c.innerText.includes("Add to Cart")) continue;
                    const match = c.innerText.match(/\\$(\\d+(?:\\.\\d{2})?)/);
                    if (match) out.push(parseFloat(match[1]));
                }
                return out;
            }"""
        )

    def get_showing_counts(self) -> tuple[int, int]:
        text = self.page.locator("main").inner_text()
        m = re.search(r"Showing\s+(\d+)\s+of\s+(\d+)\s+products?", text)
        if not m:
            raise AssertionError(f"Showing count text not found in: {text[:300]}")
        return int(m.group(1)), int(m.group(2))
