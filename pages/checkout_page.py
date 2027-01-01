from playwright.sync_api import expect
from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Four-step checkout wizard (Shipping -> Delivery -> Payment -> Review)."""

    def open(self):
        self.close_cart_drawer()
        self.open_hash("#checkout")
        expect(self.page.locator("main h1")).to_contain_text("Checkout")

    def fill_shipping(
        self,
        full_name: str = "Aarav Test",
        email: str = "testuser@shopyou.local",
        phone: str = "+91 9876543210",
        country: str = "India",
        street: str = "123 MG Road",
        city: str = "Bengaluru",
        state: str = "Karnataka",
        zip_code: str = "560001",
    ):
        self.page.locator("#co-fullname").fill(full_name)
        self.page.locator("#co-email").fill(email)
        self.page.locator("#co-phone").fill(phone)
        self.page.locator("#co-country").select_option(label=country)
        self.page.locator("#co-street").fill(street)
        self.page.locator("#co-city").fill(city)
        self.page.locator("#co-state").fill(state)
        self.page.locator("#co-zip").fill(zip_code)

    def next_from_shipping(self):
        self.page.locator("#co-next-1").click()

    def select_delivery(self, method: str = "standard"):
        self.page.get_by_test_id(f"ship-radio-{method}").check()

    def next_from_delivery(self):
        self.page.locator("#co-next-2").click()

    def select_payment_tab(self, tab: str = "card"):
        self.page.get_by_test_id(f"pay-tab-{tab}").click()

    def fill_upi(self, upi_id: str = "testuser@okbank"):
        self.page.locator("#co-upi").fill(upi_id)

    def fill_card(
        self,
        name: str = "Test User",
        number: str = "4111111111114242",
        expiry: str = "12/28",
        cvv: str = "123",
    ):
        self.page.locator("#co-card-name").fill(name)
        self.page.locator("#co-card-num").fill(number)
        self.page.locator("#co-card-exp").fill(expiry)
        self.page.locator("#co-card-cvv").fill(cvv)

    def next_from_payment(self):
        self.page.locator("#co-next-3").click()

    def accept_terms(self):
        self.page.locator("#co-terms").check()

    def place_order(self):
        self.page.locator("#co-place-order-btn").click()
