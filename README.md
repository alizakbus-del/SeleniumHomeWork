# E-Commerce End-to-End Automation (Selenium + Python)

Automates a complete shopping journey on https://www.saucedemo.com/ using the
Page Object Model.

## Setup & run

```bash
pip install -r requirements.txt
python main.py              # visible Chrome window
HEADLESS=1 python main.py   # headless (PowerShell: $env:HEADLESS="1"; python main.py)
```

Selenium 4.6+ downloads the matching ChromeDriver automatically; Google Chrome
must be installed.

## Project structure

| File | Purpose |
|------|---------|
| `main.py` | Test runner: executes Tasks 1-7, prints and saves the report |
| `config.py` | URL, credentials, products, customer details, tax rate, waits |
| `driver_factory.py` | Builds the Chrome WebDriver (disables password-breach popup) |
| `pages/base_page.py` | Shared helpers: explicit waits, click/type, screenshots, price parsing |
| `pages/login.py` | Login page |
| `pages/inventory.py` | Product listing, add to cart, cart badge |
| `pages/cart.py` | Cart items, remove product, coupon detection, checkout button |
| `pages/bill_calculator.py` | Subtotal / tax / total maths and terminal bill |
| `pages/checkout.py` | Customer details + order overview (subtotal, tax, total) |
| `pages/order_complete.py` | Confirmation message |
| `screenshots/` | PNGs captured at each key step (and `error_state.png` on failure) |
| `reports/` | Timestamped text report from each run |

## Test flow

1. **Login** – `standard_user` / `secret_sauce`, verify the Products page, screenshot.
2. **Products** – read all 6 product names and prices, add 4 (Backpack, Bike Light,
   Bolt T-Shirt, Fleece Jacket), verify each button switches to *Remove* and the
   badge shows 4, screenshot.
3. **Cart** – list items, verify names and prices against the catalogue, remove the
   Bike Light, verify it is gone and the badge shows 3.
4. **Discount check** – scan the cart for coupon / promo / discount elements (see below).
5. **Bill** – compute subtotal with Python (`29.99 + 15.99 + 49.99 = $95.97`),
   8% tax (`$7.68`) and total (`$103.65`) and compare with the website values.
6. **Checkout** – enter first name, last name and postal code, verify the overview page
   loads and its items match the cart.
7. **Finish** – verify "Thank you for your order!", verify the cart is empty,
   screenshot, close Chrome.

Steps 5 and 6 run in the order checkout → bill, because Sauce Demo shows the
subtotal, tax and total only on the checkout overview page.

## Task 4 – Discount & coupon findings

**Limitation:** Sauce Demo has **no coupon code field, promo input or discount
logic** anywhere in the cart or checkout. The test scans the cart page for any
coupon, promo or discount element, records "Not available (documented)", and
checks that cart prices equal the catalogue prices with nothing changed.
Pricing is verified as: item total = sum of item prices, tax = 8% of item total,
and total = item total + tax.

### Bonus – how I would test coupon codes on a site that supports them

Functional cases:
- **Valid code**: percentage (e.g. `SAVE10` → 10% off) and fixed-amount (e.g. `$5 OFF`)
  codes reduce the subtotal by exactly the expected amount, rounded to the cent.
- **Invalid / expired / not-yet-active code**: a clear error message and no change to the price.
- **Case sensitivity and whitespace**: `save10`, `" SAVE10 "`.
- **Minimum-spend rules**: rejected below the threshold; removed again if the cart
  later drops below it.
- **Product or category limits**: the discount applies only to the items it covers.
- **Stacking**: a second code is rejected (or combined correctly if the site allows stacking).
- **Single-use / per-user limits**: reuse after an order has been placed is rejected.
- **Order of tax and discount**: tax is calculated on the discounted subtotal (or as
  the site's rules say); shipping discounts are handled separately.
- **Removing the code** restores the original totals.
- **Discount never goes below $0**, e.g. a $50 coupon on a $30 cart.
- **The discount carries through** to the order summary, confirmation and invoice.

Automation approach:
- Add a `CouponComponent` page object (`apply_code`, `remove_code`, `get_discount`,
  `get_error`).
- Run the cases from a data table with `pytest.mark.parametrize`, for example
  `(code, cart, expected_discount, expected_message)`.
- Extend `BillCalculator` with `apply_discount(type, value, rules)` so expected totals
  are calculated independently of the UI, using `Decimal` to avoid float rounding errors.
- Check the coupon API directly (status codes, tampered amounts) as well as the UI,
  and confirm the server recalculates prices instead of trusting values from the client.
