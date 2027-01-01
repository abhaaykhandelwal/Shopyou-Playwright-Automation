from playwright.sync_api import Page, expect


class BasePage:
    """Shared navigation, cart drawer, and header/footer actions for the ShopYou SPA."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open_hash(self, hash_route: str = "#home"):
        """Navigate to a SPA hash route without waiting on networkidle."""
        route = hash_route if hash_route.startswith("#") else f"#{hash_route}"
        if self.page.url.startswith(self.base_url):
            self.page.evaluate("(h) => { window.location.hash = h; }", route)
        else:
            self.page.goto(f"{self.base_url}{route}", wait_until="domcontentloaded")
        self.page.locator("main").wait_for(state="visible")

    def open_home(self):
        self.page.goto(f"{self.base_url}#home", wait_until="domcontentloaded")
        self.page.locator("h1").wait_for(state="visible")

    def header_search(self, query: str):
        self.page.locator("#header-search-input").fill(query)
        self.page.get_by_test_id("search-submit-btn").click()

    def cart_count(self) -> int:
        text = self.page.locator("#nav-cart-btn").inner_text()
        digits = "".join(ch for ch in text if ch.isdigit())
        return int(digits) if digits else 0

    def close_cart_drawer(self):
        close_btn = self.page.locator("#cart-drawer-close")
        if close_btn.is_visible():
            close_btn.click()
            expect(self.page.locator("#cart-drawer-backdrop")).to_be_hidden()

    def account_nav_text(self) -> str:
        return self.page.locator("#nav-account-link").inner_text().strip()

    def reset_demo_data(self):
        self.page.once("dialog", lambda d: d.accept())
        self.page.locator("#reset-store-btn").click()
        expect(self.page.locator("#nav-cart-btn")).to_contain_text("0")
