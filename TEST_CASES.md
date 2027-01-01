# ShopYou End-to-End Test Cases

**Target Application:** [https://shopyou-ashy.vercel.app/](https://shopyou-ashy.vercel.app/)  
**Automation Stack:** Python 3.10 + Playwright + Pytest (Page Object Model)  
**Test Accounts (Demo):**
- Customer: `customer@shopyou.local` / `ShopYou123!`
- Admin: `admin@shopyou.local` / `AdminShop123!`

**Promo Codes:** `SAVE10` (10% Off), `SAVE20` (20% Off $100+), `DEAL15` (15% Off $50+ via partner iframe), `FREESHIP` (Free Standard Shipping)

---

## 1. Home & Navigation (`TC_HOME`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_HOME_001 | Home page load & key sections | None | 1. Open `#home`. 2. Verify page title, hero `H1`, 5 category cards, Featured Picks, Top Rated, Promo banner, and console errors. | Title is `ShopYou — Modern Online Store`; all sections render with 0 console errors. | High |
| TC_HOME_002 | Top navigation & category links | On `#home` | 1. Click `Shop All`, `Electronics`, `Support`, `Wishlist`, `Sign In`. | URL hash updates (`#shop`, `#shop?category=Electronics`, `#support`, `#wishlist`, `#login`) and target views render. | High |
| TC_HOME_003 | Header global search | On `#home` | 1. Type `keyboard` in `#header-search-input`. 2. Click Search (`search-submit-btn`). | Navigates to `#shop` filtered to matching products (`KeyCraft Mechanical Keyboard`). | High |
| TC_HOME_004 | Newsletter subscription | On `#home` | 1. Enter valid email in `#newsletter-email`. 2. Click `Subscribe`. | Displays subscription confirmation and `SAVE10` promo feedback without error. | Medium |
| TC_HOME_005 | Terms link & Reset Demo Data | On `#home` | 1. Verify footer `Terms & Return Policy ↗` points to `/terms.html` and returns HTTP 200. 2. Add item to cart, close drawer, and accept `#reset-store-btn`. | Terms page returns 200; Reset Demo Data clears cart count back to `0`. | Low |
| TC_HOME_006 | Hero Carousel Next & Prev navigation | On `#home` | 1. Record initial hero `H1`. 2. Click `hero-next`. 3. Click `hero-prev`. | Slide transitions to second hero headline and returns to initial headline. | Medium |
| TC_HOME_007 | Direct Promo Chips & Partner Deal Iframe (`DEAL15`) | 1 item in cart on `#home` | 1. Click `apply-SAVE10` (`/api/cart/coupon` 200). 2. Click `Claim DEAL15` inside `promo-deal-iframe`. 3. Open `#cart`. | Coupons apply cleanly and `DEAL15` appears in Cart Order Summary. | Medium |
| TC_HOME_008 | Header Live Search Dropdown navigation | On `#home` | 1. Type `Aero` into `#header-search-input`. 2. Click first `[data-testid^='search-result-']`. | Dropdown lists matching items and clicking navigates directly to `#product/<id>`. | High |

---

## 2. Shop Catalog, Filters, Sort & Pagination (`TC_SHOP`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_SHOP_001 | Catalog pagination & count | None | 1. Open `#shop`. 2. Verify `Showing 8 of 18 products`. 3. Click `Next »` then `« Prev`. | Page 1 shows 8 products; pagination switches pages and restores first page items. | High |
| TC_SHOP_002 | Category filter & Clear All Filters | On `#shop` | 1. Select `Electronics` radio filter. 2. Verify filtered items. 3. Click `#clear-filters-btn`. | Only Electronics products display; Clear All restores all 18 products. | High |
| TC_SHOP_003 | Search, Price Range, Rating & In Stock filters | On `#shop` | 1. Search `Keyboard` in `#shop-search-input`. 2. Clear and apply price `50`–`150`. 3. Select `4.5★ & up` and check `In Stock Only`. | Displayed counts and product prices match each applied filter criteria. | High |
| TC_SHOP_004 | Sorting, Page Size & List/Grid toggle | On `#shop` | 1. Sort `price-asc` and `price-desc`. 2. Change `#shop-page-size` to `12`. 3. Click `#view-toggle-btn`. | Prices sort monotonically; 12 products appear per page; view label toggles between Grid and List. | Medium |
| TC_SHOP_005 | Product Quick View modal open & close | On `#shop` | 1. Click `View` (`button[aria-label^='Quick view']`). 2. Click `#app-modal-close`. | Quick View modal opens and closes cleanly. | Medium |
| TC_SHOP_006 | Quick View Full Details & Add to Cart actions | On `#shop` | 1. Open Quick View and click `qv-full-details`. 2. Return to `#shop`, open Quick View, and click `qv-add-to-cart`. | `Full Details` opens `#product/<id>`; `Add to Cart` adds item, opens `#cart-drawer`, and increments cart badge to `1`. | High |
| TC_SHOP_007 | Empty Catalog search state | On `#shop` | 1. Search `"xyznonexistent999"` in `#shop-search-input`. | Displays `shop-empty-state` when 0 products match. | Medium |

---

## 3. Product Detail Page & Reviews (`TC_PDP`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_PDP_001 | PDP details, specs & related products | None | 1. Open `#product/3`. 2. Inspect title, price, stock status, specs, and Related Products. | Displays `KeyCraft Mechanical Keyboard`, `$119.50`, `In Stock`, `Hot-swappable`, and Related Products. | High |
| TC_PDP_002 | Variant selection & quantity controls | On `#product/3` | 1. Select `Slate Black` and `Linear Red`. 2. Click `#pdp-qty-inc` twice and `#pdp-qty-dec` once. | Variant labels update; `#pdp-qty-input` changes `1` → `3` → `2`. | High |
| TC_PDP_003 | Add to Cart & Buy Now from PDP | On `#product/3` | 1. Click `#pdp-add-btn`. 2. Close drawer and click `#pdp-buy-btn`. | `Add to Cart` opens `#cart-drawer`; `Buy Now` navigates to `#checkout`. | High |
| TC_PDP_004 | Wishlist toggle from PDP | On `#product/3` | 1. Click `#pdp-wish-btn`. 2. Open `#wishlist`. | Product appears in `#wishlist`. | Medium |
| TC_PDP_005 | Submit a customer review | On `#product/3` | 1. Fill `#rev-author`, `#rev-rating`, `#rev-title`, `#rev-comment`. 2. Submit review. | New review renders under Customer Reviews. | Medium |
| TC_PDP_006 | Shadow DOM Verified Badge & Review File Upload | On `#product/3` | 1. Verify `shadow-verified-pill` inside `shopyou-verified-badge`. 2. Attach `.txt` file to `#rev-file` and submit review. | Shadow DOM pill displays `Verified Quality`; review with attachment renders cleanly. | Medium |

---

## 4. Cart Drawer, Full Cart & Promo Codes (`TC_CART`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_CART_001 | Add to cart opens drawer & updates badge | Empty cart | 1. Click `Add to Cart` on `#home`. | `#cart-drawer` opens showing `Your Cart (1)` and `#nav-cart-btn` badge shows `1`. | High |
| TC_CART_002 | Cart drawer quantity update & close | 1 item in cart | 1. Click `+` then `−` in `#cart-drawer`. 2. Click `#cart-drawer-close`. | Quantity toggles `1` → `2` → `1`; drawer closes. | High |
| TC_CART_003 | Full Cart update, remove & Clear Cart | Items in cart | 1. Open `#cart` and click `cart-inc-`. 2. Accept confirm dialog on `cart-remove-`. 3. Re-add item and click `#clear-cart-btn`. | Quantity updates to 2 items, remove empties cart, and Clear Cart resets cart count to `0`. | High |
| TC_CART_004 | Promo codes (valid & invalid) | `$119.50` item in `#cart` | 1. Apply `BADCODE`, `SAVE10`, `SAVE20`, and `FREESHIP` in `#coupon-input`. | `BADCODE` rejected; `SAVE10` gives `$126.14`, `SAVE20` gives `$113.24`, `FREESHIP` gives `$129.06` (`FREE` shipping). | High |
| TC_CART_005 | Remove applied coupon from Cart | Item + `SAVE10` in `#cart` | 1. Apply `SAVE10` (`$126.14`). 2. Click `remove-coupon-btn`. | Coupon discount is removed and Total reverts to `$139.05`. | High |

---

## 5. Multi-Step Checkout (`TC_CHK`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_CHK_001 | Step 1 Shipping validation & submission | 1 item in cart | 1. Open `#checkout`. 2. Submit empty form. 3. Fill valid shipping details and click `#co-next-1`. | Empty submit stays on Step 1; valid entry advances to Step 2 Delivery. | High |
| TC_CHK_002 | Step 2 Delivery method changes total | On Step 2 Delivery | 1. Select `ship-radio-express` (`$19.99`). 2. Select `ship-radio-standard` (`$9.99`) and click `#co-next-2`. | Shipping cost updates in Order Summary; advances to Step 3 Payment. | High |
| TC_CHK_003 | Step 3 Payment tabs & card validation | On Step 3 Payment | 1. Switch `upi`, `cod`, `card` tabs. 2. Submit invalid card. 3. Enter `4111111111114242` and click `#co-next-3`. | Tabs switch cleanly; invalid card blocked; valid card advances to Step 4 Review. | High |
| TC_CHK_004 | Step 4 Review Terms check & COD Place Order | On Step 4 Review | 1. Click `#co-place-order-btn` unchecked. 2. Check `#co-terms` and click `#co-place-order-btn`. | Unchecked shows `"Please accept the Terms & Return Policy checkbox first."`; checked confirms `ORD-` order and clears cart. | High |
| TC_CHK_005 | Next-Day Priority delivery method | On Step 2 Delivery | 1. Select `ship-radio-nextday`. | Order Summary shipping updates to `$29.99`. | Medium |
| TC_CHK_006 | UPI / Wallet full checkout & confirmation | 1 item in cart | 1. Complete Step 1–2. 2. Select `pay-tab-upi`, enter `#co-upi`, advance to Step 4, accept terms, and place order. | Order confirmation renders with `ORD-` ID and `UPI` summary. | High |
| TC_CHK_007 | Credit Card full checkout & Invoice (`.txt`) download | 1 item in cart | 1. Complete Step 1–3 with demo card. 2. Place order. 3. Click `download-invoice-btn`. | Order confirmation renders and downloads a `.txt` invoice file. | High |

---

## 6. Authentication, Registration & Customer Account (`TC_AUTH`)

> **Note:** On `https://shopyou-ashy.vercel.app/`, `TC_AUTH_002` and `TC_AUTH_004`–`006` depend on server session persistence across API requests (affected by Vercel serverless in-memory session storage).

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_AUTH_001 | Password toggle & invalid login | On `#login` | 1. Toggle `#login-pw-toggle`. 2. Submit wrong credentials. | Password type toggles `password` ↔ `text`; invalid credentials remain unauthenticated. | High |
| TC_AUTH_002 | Customer Sign In, Account Tabs & Sign Out | On `#login` | 1. Sign in as Demo Customer. 2. Open `#account` and switch `tab-profile`, `tab-addresses`, `tab-orders`. 3. Click `#logout-btn`. | Header shows `Aarav`; `#account` renders `Hello, Aarav Sharma`; Sign Out reverts header to `Sign In`. | High |
| TC_AUTH_003 | Account Registration & validation | On `#register` | 1. Submit mismatched passwords. 2. Submit valid unique customer email & matching passwords. | Mismatch stays on `#register`; valid signup signs user in. | Medium |
| TC_AUTH_004 | Account Orders search, status filter, view & CSV export | Customer logged in on `#account` | 1. Search `#orders-search`, filter `#orders-status-filter`, verify `export-orders-csv` href, and click `view-order-ORD-2026-1001`. | Orders filter accurately, CSV export points to `/api/orders/export`, and order details open. | High |
| TC_AUTH_005 | Account Profile update & save | Customer logged in on `#account` | 1. Open `tab-profile`. 2. Update `#prof-phone` and click `profile-save-btn`. | Profile saves with `"Saved"` confirmation. | Medium |
| TC_AUTH_006 | Saved Addresses creation | Customer logged in on `#account` | 1. Open `tab-addresses`. 2. Fill address fields (`#ad-label`..`#ad-zip`) and click `add-address-btn`. | New saved address appears in `#account`. | Medium |

---

## 7. Wishlist (`TC_WISH`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_WISH_001 | Empty wishlist state | Fresh session | 1. Navigate to `#wishlist`. | Displays `"Your wishlist is empty"` and `Explore Catalog` link. | Medium |
| TC_WISH_002 | Add & clear item via Wishlist | Fresh session | 1. Click heart (`Add to wishlist`) on `#home`. 2. Open `#wishlist`. 3. Click `clear-wishlist-btn`. | Product displays under `Saved Wishlist (1)` and clears back to empty state. | High |

---

## 8. Support, Order Tracking & Live Chat (`TC_SUP`)

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_SUP_001 | Order Tracking (valid & invalid IDs) | On `#support` | 1. Track `ORD-2026-1001`. 2. Track `ORD-INVALID-999`. | Valid ID shows `Delivered`; invalid ID shows `"No order found"`. | High |
| TC_SUP_002 | FAQ Accordions | On `#support` | 1. Click all 3 FAQ questions. | FAQ answers expand (including `$150` free shipping threshold). | Medium |
| TC_SUP_003 | Submit Support Ticket | On `#support` | 1. Fill `#tk-email`, `#tk-order`, `#tk-type`, `#tk-subject`, `#tk-message`. 2. Submit ticket. | Ticket appears under `Submitted Tickets`. | High |
| TC_SUP_004 | Live Chat Popup window | On `#support` | 1. Click `#open-chat-popup`. | Opens popup window loading `/support-chat.html` with non-empty body. | Low |
| TC_SUP_005 | Support Ticket with File Attachment | On `#support` | 1. Fill ticket form and attach `.txt` file to `#tk-files`. 2. Submit ticket. | Ticket submits successfully and appears under `Submitted Tickets`. | Medium |

---

## 9. Admin Console & Role Access (`TC_ADMIN`)

> **Note:** On `https://shopyou-ashy.vercel.app/`, `TC_ADMIN_001`–`005` depend on server session persistence across API requests (affected by Vercel serverless in-memory session storage).

| ID | Title | Preconditions | Steps | Expected Result | Priority |
|---|---|---|---|---|---|
| TC_ADMIN_001 | Unauthenticated & Customer role gate on `#admin` | Guest & Customer session | 1. Open `#admin` as guest. 2. Log in as Customer and open `#admin`. | Displays `Admin Access Required` gate in both cases. | High |
| TC_ADMIN_002 | Admin Sign In & `#admin` access | On `#login` | 1. Sign in as Demo Admin (`admin@shopyou.local`). 2. Verify header shows `Priya` and open `#admin`. | Admin signs in and `#admin` loads. | Medium |
| TC_ADMIN_003 | Admin Orders table & Status Update | Admin logged in on `#admin` | 1. Verify `admin-orders-table`. 2. Change first order status via `admin-status-...` to `Shipped`. | Order status updates (`200 /api/orders/...`) and reflects `Shipped`. | High |
| TC_ADMIN_004 | Admin Inventory edit & stock update | Admin logged in on `#admin` | 1. Open `admin-tab-inventory`. 2. Update first `inv-stock-...` to `30` and click `save-prod-...`. | Updated stock saves (`200 /api/products/...`) and retains `30`. | Medium |
| TC_ADMIN_005 | Admin Add New Product | Admin logged in on `#admin` | 1. Open `admin-tab-inventory` and click `admin-add-product-btn`. 2. Fill `#np-name`..`#np-desc` and click `np-submit-btn`. | New product `"QA Automated Mouse"` is created and listed in inventory. | Medium |
