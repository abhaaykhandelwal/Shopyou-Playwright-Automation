from playwright.sync_api import expect
from pages.base_page import BasePage


class AuthPage(BasePage):
    """Login, registration, and authenticated session helpers."""

    def open_login(self):
        self.open_hash("#login")
        expect(self.page.locator("#login-email")).to_be_visible()

    def open_register(self):
        self.open_hash("#register")
        expect(self.page.locator("#reg-name")).to_be_visible()

    def login(self, email: str, password: str):
        self.page.locator("#login-email").fill(email)
        self.page.locator("#login-password").fill(password)
        with self.page.expect_response(lambda r: "/api/auth/login" in r.url):
            self.page.get_by_test_id("login-submit-btn").click()

    def login_as_demo_customer(self):
        self.open_login()
        self.page.locator("#fill-customer-btn").click()
        self.page.get_by_test_id("login-submit-btn").click()
        expect(self.page.locator("#nav-account-link")).to_contain_text("Aarav")

    def login_as_demo_admin(self):
        self.open_login()
        self.page.locator("#fill-admin-btn").click()
        self.page.get_by_test_id("login-submit-btn").click()
        expect(self.page.locator("#nav-account-link")).to_contain_text("Priya")

    def register(self, name: str, email: str, password: str, confirm: str):
        self.page.locator("#reg-name").fill(name)
        self.page.locator("#reg-email").fill(email)
        self.page.locator("#reg-password").fill(password)
        self.page.locator("#reg-confirm").fill(confirm)
        self.page.get_by_test_id("reg-submit-btn").click()

    def logout(self):
        self.open_hash("#account")
        self.page.locator("#logout-btn").click()
        expect(self.page.locator("#nav-account-link")).to_contain_text("Sign In")
