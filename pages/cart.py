"""Shopping cart page object."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class CartPage(BasePage):
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    ITEM_QTY = (By.CLASS_NAME, "cart_quantity")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    # Things that would indicate coupon/discount support
    COUPON_LOCATORS = [
        (By.XPATH, "//input[contains(translate(@id,'COUPON','coupon'),'coupon')]"),
        (By.XPATH, "//input[contains(translate(@name,'PROMO','promo'),'promo')]"),
        (By.XPATH, "//*[contains(translate(text(),'DISCOUNT','discount'),'discount')]"),
        (By.XPATH, "//*[contains(translate(text(),'COUPON','coupon'),'coupon')]"),
        (By.XPATH, "//*[contains(translate(text(),'PROMO','promo'),'promo code')]"),
    ]

    @staticmethod
    def _remove_button(product_name):
        return (
            By.XPATH,
            f"//div[contains(@class,'inventory_item_name') and text()='{product_name}']"
            f"/ancestor::div[@class='cart_item']//button",
        )

    def get_cart_items(self):
        """Return [{'name', 'price', 'qty'}] for each item in the cart."""
        if not self.is_visible(self.CART_ITEMS, timeout=2):
            return []
        items = []
        for row in self.driver.find_elements(*self.CART_ITEMS):
            items.append({
                "name": row.find_element(*self.ITEM_NAME).text.strip(),
                "price": self.parse_price(row.find_element(*self.ITEM_PRICE).text),
                "qty": int(row.find_element(*self.ITEM_QTY).text.strip()),
            })
        return items

    def remove_product(self, product_name):
        locator = self._remove_button(product_name)
        button = self.find(locator)
        button.click()
        self.wait.until(EC.staleness_of(button))
        self.pause()

    def get_cart_count(self):
        if self.is_visible(self.CART_BADGE, timeout=1):
            return int(self.get_text(self.CART_BADGE))
        return 0

    def has_coupon_feature(self):
        """Scan the cart page for any coupon / promo / discount element."""
        for locator in self.COUPON_LOCATORS:
            if self.driver.find_elements(*locator):
                return True
        return False

    def click_checkout(self):
        self.click(self.CHECKOUT_BUTTON)
        self.wait_for_url("checkout-step-one.html")
        self.pause()
