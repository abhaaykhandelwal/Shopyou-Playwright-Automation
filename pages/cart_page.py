import re
from playwright.sync_api import expect
from pages.base_page import BasePage


class CartPage(BasePage):
    """Cart drawer and full shopping cart page interactions."""

    def open_full_cart(self):
        drawer_link = self.page.locator("#drawer-cart-link")
        if drawer_link.is_visible():
            drawer_link.click()
        else:
            self.open_hash("#cart")
        expect(self.page.locator("main")).to_contain_text("Shopping Cart")

    def _wait_cart_api(self, action):
        with self.page.expect_response(lambda r: "/api/cart" in r.url):
            action()

    def drawer_increase_first(self):
        self._wait_cart_api(lambda: self.page.locator("#cart-drawer [aria-label='Increase']").first.click())

    def drawer_decrease_first(self):
        self._wait_cart_api(lambda: self.page.locator("#cart-drawer [aria-label='Decrease']").first.click())

    def apply_coupon(self, code: str):
        self.page.locator("#coupon-input").fill(code)
        self._wait_cart_api(lambda: self.page.get_by_test_id("coupon-apply-btn").click())

    def remove_coupon(self):
        self._wait_cart_api(lambda: self.page.get_by_test_id("remove-coupon-btn").click())

    def remove_first_item(self):
        self.page.once("dialog", lambda d: d.accept())
        self._wait_cart_api(lambda: self.page.locator("main button[data-testid^='cart-remove-']").first.click())

    def clear_cart(self):
        def _accept_if_dialog(d):
            d.accept()

        self.page.on("dialog", _accept_if_dialog)
        try:
            self.page.locator("#clear-cart-btn").click()
            expect(self.page.locator("main")).to_contain_text("empty")
        finally:
            self.page.remove_listener("dialog", _accept_if_dialog)

    def summary_amounts(self) -> dict[str, float]:
        text = self.page.locator("main").inner_text()
        amounts = {}
        for label in ["Subtotal", "Estimated Shipping", "Estimated Tax", "Discount", "Total"]:
            m = re.search(rf"{label}[^\n]*\n\s*(-?\$[\d,]+\.\d{{2}})", text)
            if m:
                amounts[label] = float(m.group(1).replace("$", "").replace(",", ""))
        return amounts
