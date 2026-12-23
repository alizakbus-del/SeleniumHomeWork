"""
E-Commerce End-to-End Automation - Sauce Demo
Runs the full customer journey: login -> products -> cart -> pricing ->
bill -> checkout -> order complete, then prints and saves a report.
"""
import os
import traceback
from datetime import datetime

import config
from driver_factory import DriverFactory
from pages import (
    BillCalculator,
    CartPage,
    CheckoutPage,
    InventoryPage,
    LoginPage,
    OrderCompletePage,
)


class ECommerceE2ETest:
    def __init__(self):
        self.driver = None
        self.report = {
            "Login Status": "NOT RUN",
            "Products Added": 0,
            "Products Removed": 0,
            "Remaining Products": 0,
            "Calculated Subtotal": "-",
            "Website Subtotal": "-",
            "Discount/Coupon": "-",
            "Tax": "NOT RUN",
            "Final Total": "NOT RUN",
            "Checkout Status": "NOT RUN",
            "Order Status": "NOT RUN",
        }
        self.selected_products = []
        self.remaining_items = []

    @staticmethod
    def step(title):
        print(f"\n>>> {title}")

    # ---------------- Task 1 ----------------
    def task1_login(self):
        self.step("TASK 1: User Login")
        login = LoginPage(self.driver)
        login.open(config.BASE_URL)
        print(f"   Opened {config.BASE_URL}")
        login.login(config.USERNAME, config.PASSWORD)
        assert login.is_login_successful(), "Login failed"
        print("   Login successful - Products page displayed")
        login.take_screenshot("01_after_login")
        self.report["Login Status"] = "PASS"

    # ---------------- Task 2 ----------------
    def task2_select_products(self):
        self.step("TASK 2: Product Selection")
        inventory = InventoryPage(self.driver)

        all_products = inventory.get_all_products()
        print(f"   {len(all_products)} products available on the website:")
        for p in all_products:
            print(f"     - {p['name']:<36} ${p['price']:.2f}")

        catalogue = {p["name"]: p["price"] for p in all_products}
        for name in config.PRODUCTS_TO_ADD:
            assert name in catalogue, f"Product not found on website: {name}"
            self.selected_products.append({"name": name, "price": catalogue[name], "qty": 1})
        assert len(self.selected_products) >= 4, "At least 4 products must be selected"

        print("   Adding selected products to cart:")
        for product in self.selected_products:
            added = inventory.add_product(product["name"])
            assert added, f"Could not add {product['name']}"
            print(f"     + {product['name']:<36} ${product['price']:.2f}  [added]")

        count = inventory.get_cart_count()
        assert count == len(self.selected_products), (
            f"Cart badge shows {count}, expected {len(self.selected_products)}"
        )
        print(f"   Cart badge count verified: {count}")
        inventory.take_screenshot("02_products_added")
        self.report["Products Added"] = count
        inventory.open_cart()

    # ---------------- Task 3 ----------------
    def task3_manage_cart(self):
        self.step("TASK 3: Shopping Cart Management")
        cart = CartPage(self.driver)

        items = cart.get_cart_items()
        print("   Products in cart:")
        for item in items:
            print(f"     - {item['name']:<36} x{item['qty']}  ${item['price']:.2f}")

        expected = {p["name"]: p["price"] for p in self.selected_products}
        actual = {i["name"]: i["price"] for i in items}
        assert actual == expected, f"Cart mismatch.\n Expected: {expected}\n Actual: {actual}"
        print("   Product names and prices verified against inventory")
        cart.take_screenshot("03_cart_before_remove")

        to_remove = config.PRODUCT_TO_REMOVE
        print(f"   Removing: {to_remove}")
        cart.remove_product(to_remove)

        self.remaining_items = cart.get_cart_items()
        remaining_names = [i["name"] for i in self.remaining_items]
        assert to_remove not in remaining_names, f"{to_remove} is still in the cart"
        print(f"   Verified '{to_remove}' has been removed")

        expected_count = len(self.selected_products) - 1
        badge = cart.get_cart_count()
        assert badge == expected_count == len(self.remaining_items), (
            f"Cart count {badge}, items {len(self.remaining_items)}, expected {expected_count}"
        )
        print(f"   Updated cart count verified: {badge}")
        cart.take_screenshot("04_cart_after_remove")

        self.report["Products Removed"] = len(self.selected_products) - len(self.remaining_items)
        self.report["Remaining Products"] = len(self.remaining_items)

    # ---------------- Task 4 ----------------
    def task4_discount_check(self):
        self.step("TASK 4: Discount and Pricing Verification")
        cart = CartPage(self.driver)
        if cart.has_coupon_feature():
            print("   Coupon/discount element detected on the cart page")
            self.report["Discount/Coupon"] = "Available"
        else:
            print("   LIMITATION: Sauce Demo has no coupon code field or discount")
            print("   functionality. Prices are verified as-is with no discount applied.")
            self.report["Discount/Coupon"] = "Not available (documented)"

        # Cart prices must still equal the catalogue prices (no hidden discount)
        catalogue = {p["name"]: p["price"] for p in self.selected_products}
        for item in self.remaining_items:
            assert item["price"] == catalogue[item["name"]], f"Price changed for {item['name']}"
        print("   Cart prices match catalogue prices (no unexpected discount)")
        cart.click_checkout()

    # ---------------- Task 6 (details) ----------------
    def task6_checkout(self):
        self.step("TASK 6: Checkout Process")
        checkout = CheckoutPage(self.driver)
        print(f"   Entering details: {config.FIRST_NAME} {config.LAST_NAME}, {config.POSTAL_CODE}")
        checkout.enter_customer_details(config.FIRST_NAME, config.LAST_NAME, config.POSTAL_CODE)
        assert checkout.details_accepted(), "Checkout details were rejected"
        print("   Checkout details accepted - Overview page displayed")

        summary = checkout.get_summary_items()
        assert [(i["name"], i["price"]) for i in summary] == [
            (i["name"], i["price"]) for i in self.remaining_items
        ], "Order summary items do not match cart"
        print("   Order summary items match the cart")
        print(f"   Payment info : {checkout.get_payment_info()}")
        print(f"   Shipping info: {checkout.get_shipping_info()}")
        checkout.take_screenshot("05_order_summary")
        self.report["Checkout Status"] = "PASS"
        return checkout

    # ---------------- Task 5 ----------------
    def task5_bill(self, checkout):
        self.step("TASK 5: Bill Calculation")
        bill = BillCalculator(self.remaining_items, config.TAX_RATE)

        site_subtotal = checkout.get_subtotal()
        site_tax = checkout.get_tax()
        site_total = checkout.get_total()
        bill.print_bill(site_subtotal, site_tax, site_total)

        self.report["Calculated Subtotal"] = f"${bill.subtotal():.2f}"
        self.report["Website Subtotal"] = f"${site_subtotal:.2f}"

        assert bill.amounts_match(bill.subtotal(), site_subtotal), "Subtotal mismatch"
        print("   Subtotal verified")

        assert bill.amounts_match(bill.tax(), site_tax), (
            f"Tax mismatch: calculated {bill.tax()}, website {site_tax}"
        )
        self.report["Tax"] = "Verified"
        print(f"   Tax verified ({config.TAX_RATE:.0%})")

        assert bill.amounts_match(bill.total(), site_total), "Total mismatch"
        assert bill.amounts_match(site_subtotal + site_tax, site_total), (
            "Website total is not subtotal + tax"
        )
        self.report["Final Total"] = "Verified"
        print("   Final payable amount verified")

    # ---------------- Task 7 ----------------
    def task7_complete_order(self, checkout):
        self.step("TASK 7: Complete Order")
        checkout.click_finish()
        complete = OrderCompletePage(self.driver)
        header = complete.get_confirmation_header()
        print(f"   Confirmation: {header}")
        print(f"   Message     : {complete.get_confirmation_text()}")
        assert complete.is_order_confirmed(), f"Unexpected confirmation: {header}"
        assert complete.cart_is_empty(), "Cart should be empty after the order"
        complete.take_screenshot("06_order_complete")
        self.report["Order Status"] = "SUCCESS"

    # ---------------- Reporting ----------------
    def build_report(self, passed, error=None):
        bar = "=" * 40
        lines = [bar, "E-COMMERCE AUTOMATION REPORT", bar, ""]
        for key, value in self.report.items():
            lines.append(f"{key}: {value}")
            lines.append("")
        if error:
            lines += [f"ERROR: {error}", ""]
        lines += [bar, "ALL TESTS COMPLETED!" if passed else "TESTS FAILED!", bar]
        return "\n".join(lines)

    def save_report(self, text):
        os.makedirs(config.REPORT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(config.REPORT_DIR, f"report_{stamp}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"Report saved: {os.path.relpath(path, config.BASE_DIR)}")

    # ---------------- Runner ----------------
    def run(self):
        passed = False
        error = None
        try:
            self.driver = DriverFactory.get_driver()
            self.task1_login()
            self.task2_select_products()
            self.task3_manage_cart()
            self.task4_discount_check()
            checkout = self.task6_checkout()
            self.task5_bill(checkout)
            self.task7_complete_order(checkout)
            passed = True
        except AssertionError as e:
            error = f"Assertion failed - {e}"
            print(f"\n[FAIL] {error}")
        except Exception as e:
            error = f"{type(e).__name__}: {e}"
            print(f"\n[ERROR] {error}")
            traceback.print_exc()
        finally:
            if self.driver:
                if not passed:
                    try:
                        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
                        self.driver.save_screenshot(
                            os.path.join(config.SCREENSHOT_DIR, "error_state.png")
                        )
                    except Exception:
                        pass
                self.driver.quit()
                print("\nChrome browser closed successfully")
            report = self.build_report(passed, error)
            print("\n" + report)
            self.save_report(report)
        return passed


if __name__ == "__main__":
    success = ECommerceE2ETest().run()
    raise SystemExit(0 if success else 1)
