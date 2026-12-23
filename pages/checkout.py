"""Checkout pages (step one: information, step two: overview)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    # Step one - customer information
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "h3[data-test='error']")

    # Step two - overview / order summary
    SUMMARY_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    ITEM_QTY = (By.CLASS_NAME, "cart_quantity")
    PAYMENT_INFO = (By.CSS_SELECTOR, "[data-test='payment-info-value']")
    SHIPPING_INFO = (By.CSS_SELECTOR, "[data-test='shipping-info-value']")
    SUBTOTAL_LABEL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX_LABEL = (By.CLASS_NAME, "summary_tax_label")
    TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BUTTON = (By.ID, "finish")

    def enter_customer_details(self, first, last, postal):
        self.type(self.FIRST_NAME, first)
        self.type(self.LAST_NAME, last)
        self.type(self.POSTAL_CODE, postal)
        self.pause()
        self.click(self.CONTINUE_BUTTON)

    def details_accepted(self):
        """Details are accepted when we reach step two with no error banner."""
        if self.is_visible(self.ERROR_MESSAGE, timeout=1):
            print(f"   Checkout error: {self.get_text(self.ERROR_MESSAGE)}")
            return False
        self.wait_for_url("checkout-step-two.html")
        self.pause()
        return True

    def get_summary_items(self):
        items = []
        for row in self.find_all(self.SUMMARY_ITEMS):
            items.append({
                "name": row.find_element(*self.ITEM_NAME).text.strip(),
                "price": self.parse_price(row.find_element(*self.ITEM_PRICE).text),
                "qty": int(row.find_element(*self.ITEM_QTY).text.strip()),
            })
        return items

    def get_payment_info(self):
        return self.get_text(self.PAYMENT_INFO)

    def get_shipping_info(self):
        return self.get_text(self.SHIPPING_INFO)

    def get_subtotal(self):
        return self.parse_price(self.get_text(self.SUBTOTAL_LABEL))

    def get_tax(self):
        return self.parse_price(self.get_text(self.TAX_LABEL))

    def get_total(self):
        return self.parse_price(self.get_text(self.TOTAL_LABEL))

    def click_finish(self):
        self.click(self.FINISH_BUTTON)
        self.wait_for_url("checkout-complete.html")
        self.pause()
