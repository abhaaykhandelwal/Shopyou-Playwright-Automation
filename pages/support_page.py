from playwright.sync_api import expect
from pages.base_page import BasePage


class SupportPage(BasePage):
    """Help center: order tracking, FAQs, support tickets, and live chat popup."""

    def open(self):
        with self.page.expect_response(lambda r: "/api/support/tickets" in r.url and r.status == 200):
            self.open_hash("#support")
        expect(self.page.locator("#track-input")).to_be_visible()
        expect(self.page.locator("main")).to_contain_text("Submitted Tickets")

    def track_order(self, order_id: str):
        self.page.locator("#track-input").fill(order_id)
        with self.page.expect_response(lambda r: "/api/orders/track/" in r.url):
            self.page.locator("main button:has-text('Track')").click()

    def submit_ticket(
        self,
        email: str,
        order_id: str,
        issue_type: str,
        subject: str,
        message: str,
        file_payload: dict | None = None,
    ):
        self.page.locator("#tk-email").fill(email)
        if order_id:
            self.page.locator("#tk-order").fill(order_id)
        self.page.locator("#tk-type").select_option(label=issue_type)
        self.page.locator("#tk-subject").fill(subject)
        self.page.locator("#tk-message").fill(message)
        if file_payload:
            self.page.locator("#tk-files").set_input_files(file_payload)
        self.page.locator("main button:has-text('Submit Ticket')").click()
        expect(self.page.locator("main")).to_contain_text(subject)
