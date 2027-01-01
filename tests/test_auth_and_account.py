import time
import pytest
from playwright.sync_api import expect


def test_tc_auth_001_password_toggle_and_invalid_login(auth_page, page):
    auth_page.open_login()
    pw = page.locator("#login-password")
    pw.fill("Secret123!")
    assert pw.get_attribute("type") == "password"

    page.locator("#login-pw-toggle").click()
    assert pw.get_attribute("type") == "text"

    auth_page.login("wrong@shopyou.local", "WrongPass!")
    assert "Sign In" in auth_page.account_nav_text()


@pytest.mark.smoke
def test_tc_auth_002_customer_login_account_tabs_and_logout(auth_page, page):
    auth_page.login_as_demo_customer()
    auth_page.open_hash("#account")
    expect(page.locator("main h1")).to_contain_text("Hello, Aarav Sharma")

    page.get_by_test_id("tab-profile").click()
    expect(page.locator("main")).to_contain_text("customer@shopyou.local")

    page.get_by_test_id("tab-addresses").click()
    page.get_by_test_id("tab-orders").click()

    auth_page.logout()
    assert "Sign In" in auth_page.account_nav_text()


def test_tc_auth_003_registration_validation_and_signup(auth_page, page):
    auth_page.open_register()
    auth_page.register("New User", "mismatch@shopyou.local", "Pass123!", "Different123!")
    assert "#register" in page.url

    unique_email = f"qa.{int(time.time())}@shopyou.local"
    auth_page.register("QA Automation", unique_email, "Pass123!", "Pass123!")
    expect(page.locator("#nav-account-link")).to_contain_text("QA")


def test_tc_auth_004_account_orders_filter_view_and_export(auth_page, page):
    auth_page.login_as_demo_customer()
    auth_page.open_hash("#account")
    expect(page.get_by_test_id("orders-table")).to_be_visible()

    page.get_by_test_id("orders-search").fill("ORD-2026-1001")
    expect(page.locator("main")).to_contain_text("ORD-2026-1001")

    page.get_by_test_id("orders-status-filter").select_option("Delivered")
    export_link = page.get_by_test_id("export-orders-csv")
    expect(export_link).to_be_visible()
    assert export_link.get_attribute("href") == "/api/orders/export"

    page.get_by_test_id("view-order-ORD-2026-1001").click()
    expect(page.locator("main, #app-modal")).to_contain_text("ORD-2026-1001")


def test_tc_auth_005_account_profile_update(auth_page, page):
    auth_page.login_as_demo_customer()
    auth_page.open_hash("#account")
    page.get_by_test_id("tab-profile").click()
    page.locator("#prof-phone").fill("+91 90000 12345")
    page.get_by_test_id("profile-save-btn").click()
    expect(page.locator("main")).to_contain_text("Saved")


def test_tc_auth_006_account_add_saved_address(auth_page, page):
    auth_page.login_as_demo_customer()
    auth_page.open_hash("#account")
    page.get_by_test_id("tab-addresses").click()
    page.locator("#ad-label").fill("QA Studio")
    page.locator("#ad-name").fill("Aarav QA")
    page.locator("#ad-phone").fill("+91 9876543210")
    page.locator("#ad-street").fill("99 Residency Road")
    page.locator("#ad-city").fill("Bengaluru")
    page.locator("#ad-state").fill("Karnataka")
    page.locator("#ad-zip").fill("560025")
    page.get_by_test_id("add-address-btn").click()
    expect(page.locator("main")).to_contain_text("QA Studio")
