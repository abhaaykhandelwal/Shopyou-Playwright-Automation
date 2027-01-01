import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_tc_sup_001_order_tracking_valid_and_invalid(support_page, page):
    support_page.open()
    support_page.track_order("ORD-2026-1001")
    expect(page.locator("main")).to_contain_text("ORD-2026-1001")
    expect(page.locator("main")).to_contain_text("Delivered")

    support_page.track_order("ORD-INVALID-999")
    expect(page.locator("main")).to_contain_text("No order found")


def test_tc_sup_002_faq_accordions(support_page, page):
    support_page.open()
    for question in [
        "How do I get free shipping?",
        "What is the return policy?",
        "Which promo codes work right now?",
    ]:
        page.locator("main", has_text=question).locator(f"text={question}").click()
    expect(page.locator("main")).to_contain_text("$150")


@pytest.mark.regression
def test_tc_sup_003_submit_support_ticket(support_page, page):
    support_page.open()
    support_page.submit_ticket(
        email="qa.support@shopyou.local",
        order_id="ORD-2026-1001",
        issue_type="Delivery Issue",
        subject="Automated Support Check",
        message="Verifying ticket submission via Playwright.",
    )
    expect(page.locator("main")).to_contain_text("Automated Support Check")


def test_tc_sup_004_live_chat_popup_trigger(support_page, page):
    support_page.open()
    chat_btn = page.locator("#open-chat-popup")
    expect(chat_btn).to_be_visible()
    with page.expect_popup() as popup_info:
        chat_btn.click()
    popup = popup_info.value
    popup.wait_for_load_state("domcontentloaded")
    assert "support-chat.html" in popup.url
    expect(popup.locator("body")).not_to_be_empty()
    popup.close()


def test_tc_sup_005_support_ticket_with_attachment(support_page, page):
    support_page.open()
    support_page.submit_ticket(
        email="qa.attach@shopyou.local",
        order_id="ORD-2026-1002",
        issue_type="Damaged Product",
        subject="Ticket With Attachment",
        message="Attached receipt text file for verification.",
        file_payload={"name": "receipt.txt", "mimeType": "text/plain", "buffer": b"Receipt #1002"},
    )
    expect(page.locator("main")).to_contain_text("Ticket With Attachment")


@pytest.mark.regression
def test_tc_admin_001_admin_route_gated_for_guest_and_customer(auth_page, page):
    auth_page.open_hash("#admin")
    expect(page.locator("main")).to_contain_text("Admin Access Required")

    auth_page.login_as_demo_customer()
    auth_page.open_hash("#admin")
    expect(page.locator("main")).to_contain_text("Admin Access Required")


def test_tc_admin_002_admin_login_succeeds(auth_page, page):
    auth_page.login_as_demo_admin()
    assert "Priya" in auth_page.account_nav_text()
    auth_page.open_hash("#admin")
    expect(page.locator("main")).to_be_visible()


def test_tc_admin_003_admin_orders_and_status_update(auth_page, page):
    auth_page.login_as_demo_admin()
    auth_page.open_hash("#admin")
    expect(page.get_by_test_id("admin-orders-table")).to_be_visible()

    status_sel = page.locator("select[id^='admin-status-']").first
    expect(status_sel).to_be_visible()
    with page.expect_response(lambda r: "/api/orders/" in r.url and r.status == 200):
        status_sel.select_option("Shipped")
    expect(status_sel).to_have_value("Shipped")


def test_tc_admin_004_admin_inventory_edit(auth_page, page):
    auth_page.login_as_demo_admin()
    auth_page.open_hash("#admin")
    page.get_by_test_id("admin-tab-inventory").click()
    expect(page.get_by_test_id("admin-inventory-table")).to_be_visible()

    stock_input = page.locator("input[id^='inv-stock-']").first
    stock_input.fill("30")
    with page.expect_response(lambda r: "/api/products/" in r.url and r.status == 200):
        page.locator("button[id^='save-prod-']").first.click()
    expect(stock_input).to_have_value("30")


def test_tc_admin_005_admin_add_new_product(auth_page, page):
    auth_page.login_as_demo_admin()
    auth_page.open_hash("#admin")
    page.get_by_test_id("admin-tab-inventory").click()
    page.get_by_test_id("admin-add-product-btn").click()
    page.locator("#np-name").fill("QA Automated Mouse")
    page.locator("#np-brand").fill("KeyCraft")
    page.locator("#np-cat").select_option("Electronics")
    page.get_by_test_id("np-price").fill("59.00")
    page.get_by_test_id("np-stock").fill("15")
    page.locator("#np-desc").fill("Added via automated admin test.")
    page.get_by_test_id("np-submit-btn").click()
    expect(page.locator("main")).to_contain_text("QA Automated Mouse")
