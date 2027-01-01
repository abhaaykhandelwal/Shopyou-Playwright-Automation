# ShopYou Python Test Automation Suite

Automated end-to-end test suite for [https://shopyou-ashy.vercel.app/](https://shopyou-ashy.vercel.app/) built with **Python**, **Playwright**, and **Pytest** using the Page Object Model (POM).

## Project Structure

- `TEST_CASES.md` & `test_cases.csv`: 34 documented test cases mapped to automated tests.
- `conftest.py`: Pytest CLI options, isolated browser context per test, automatic failure screenshots (`reports/screenshots/`), and page object fixtures.
- `pages/`: Page Object classes (`BasePage`, `HomePage`, `ShopPage`, `ProductDetailPage`, `CartPage`, `CheckoutPage`, `AuthPage`, `SupportPage`).
- `utils/`: Daily Excel report generator (`daily_report.py`).
- `daily report/`: Auto-generated daily Excel reports (`daily_report_YYYY-MM-DD.xlsx`) with `Summary`, `Test Cases` (`PASS`/`FAIL`/`SKIP`), and `Bugs` sheets created on every test run.
- `tests/`: Modular test suites covering all modules (`test_home_and_nav.py`, `test_shop_catalog.py`, `test_product_detail.py`, `test_cart_and_promos.py`, `test_checkout.py`, `test_auth_and_account.py`, `test_wishlist.py`, `test_support_and_admin.py`).

## Running Tests

Run the full suite (opens visible browser UI by default with `150ms` slow-mo):
```powershell
python -m pytest
```

Run in headless mode (no visible browser window) or adjust slow-motion speed:
```powershell
python -m pytest --headless --slowmo 0
python -m pytest --slowmo 400
```

Run only smoke tests or a specific module:
```powershell
python -m pytest -m smoke
python -m pytest tests/test_checkout.py
```

Run against a different browser (`chromium`, `firefox`, `webkit`) or URL:
```powershell
python -m pytest --browser firefox --base-url https://shopyou-ashy.vercel.app/
```
