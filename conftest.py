from datetime import datetime
from pathlib import Path
import re
import time
import pytest
from playwright.sync_api import sync_playwright

from pages.home_page import HomePage
from pages.shop_page import ShopPage
from pages.pdp_page import ProductDetailPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.auth_page import AuthPage
from pages.support_page import SupportPage
from utils.daily_report import write_daily_excel_report

DEFAULT_BASE_URL = "https://shopyou-ashy.vercel.app/"


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", default=False, help="Run browser in headless mode (no visible UI)")
    parser.addoption("--headed", action="store_true", default=False, help="Run browser in headed mode (default)")
    parser.addoption("--browser", action="store", default="chromium", choices=["chromium", "firefox", "webkit"])
    parser.addoption("--slowmo", action="store", type=int, default=150, help="Slow down Playwright actions in ms (default: 150)")
    parser.addoption("--base-url", action="store", default=DEFAULT_BASE_URL, help="Base URL of target site")


def pytest_sessionstart(session):
    session.config._report_records = {}
    session.config._run_started_at = datetime.now()
    session.config._run_start_mono = time.monotonic()


@pytest.fixture(scope="session")
def base_url(request):
    return request.config.getoption("--base-url").rstrip("/") + "/"


@pytest.fixture(scope="session")
def browser(request):
    headless = request.config.getoption("--headless") and not request.config.getoption("--headed")
    browser_name = request.config.getoption("--browser")
    slowmo = request.config.getoption("--slowmo")

    with sync_playwright() as p:
        launcher = getattr(p, browser_name)
        br = launcher.launch(headless=headless, slow_mo=slowmo)
        yield br
        br.close()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

    records = getattr(item.config, "_report_records", None)
    if records is None:
        return

    entry = records.setdefault(
        item.nodeid,
        {
            "nodeid": item.nodeid,
            "name": item.name,
            "module": Path(item.fspath).stem,
            "status": "PASS",
            "duration": 0.0,
            "error": "",
            "screenshot": "",
        },
    )
    entry["duration"] += getattr(rep, "duration", 0.0)

    if rep.failed:
        entry["status"] = "FAIL"
        entry["error"] = rep.longreprtext or str(rep.longrepr)
    elif rep.skipped and entry["status"] != "FAIL":
        entry["status"] = "SKIP"
        if isinstance(rep.longrepr, tuple) and len(rep.longrepr) >= 3:
            entry["error"] = str(rep.longrepr[2])


def pytest_sessionfinish(session, exitstatus):
    records_dict = getattr(session.config, "_report_records", None)
    if not records_dict:
        return

    headless = session.config.getoption("--headless") and not session.config.getoption("--headed")
    browser_name = session.config.getoption("--browser")
    base_url = session.config.getoption("--base-url").rstrip("/") + "/"
    run_started_at = getattr(session.config, "_run_started_at", datetime.now())
    elapsed = time.monotonic() - getattr(session.config, "_run_start_mono", time.monotonic())

    report_path = write_daily_excel_report(
        list(records_dict.values()),
        base_url=base_url,
        browser_name=browser_name,
        headless=headless,
        run_started_at=run_started_at,
        run_duration_sec=elapsed,
    )
    session.config._daily_report_path = report_path


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    report_path = getattr(config, "_daily_report_path", None)
    if report_path:
        terminalreporter.write_sep("-", f"Daily Excel Report saved: {report_path}")


@pytest.fixture
def context(browser):
    ctx = browser.new_context(viewport={"width": 1366, "height": 900})
    yield ctx
    ctx.close()


@pytest.fixture
def page(context, request):
    pg = context.new_page()
    pg.set_default_timeout(30000)
    yield pg
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        screenshots_dir = Path("reports") / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", request.node.name)
        shot_path = screenshots_dir / f"{safe_name}.png"
        pg.screenshot(path=str(shot_path), full_page=True)
        records = getattr(request.config, "_report_records", None)
        if records and request.node.nodeid in records:
            records[request.node.nodeid]["screenshot"] = str(shot_path)


@pytest.fixture
def home_page(page, base_url):
    return HomePage(page, base_url)


@pytest.fixture
def shop_page(page, base_url):
    return ShopPage(page, base_url)


@pytest.fixture
def pdp_page(page, base_url):
    return ProductDetailPage(page, base_url)


@pytest.fixture
def cart_page(page, base_url):
    return CartPage(page, base_url)


@pytest.fixture
def checkout_page(page, base_url):
    return CheckoutPage(page, base_url)


@pytest.fixture
def auth_page(page, base_url):
    return AuthPage(page, base_url)


@pytest.fixture
def support_page(page, base_url):
    return SupportPage(page, base_url)
