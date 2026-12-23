"""Inventory (products) page object."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class InventoryPage(BasePage):
    INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    @staticmethod
    def _add_button(product_name):
        # XPath: find the item card containing the product name, then its button
        return (
            By.XPATH,
            f"//div[contains(@class,'inventory_item_name') and text()='{product_name}']"
            f"/ancestor::div[@class='inventory_item']//button",
        )

    def get_all_products(self):
        """Return a list of {'name', 'price'} dicts for every product on the page."""
        products = []
        for item in self.find_all(self.INVENTORY_ITEMS):
            name = item.find_element(*self.ITEM_NAME).text.strip()
            price = self.parse_price(item.find_element(*self.ITEM_PRICE).text)
            products.append({"name": name, "price": price})
        return products

    def add_product(self, product_name):
        button_locator = self._add_button(product_name)
        button = self.find(button_locator)
        if button.text.strip().lower() == "add to cart":
            button.click()
        self.pause(0.5)
        # After adding, the same button should switch to "Remove"
        return self.find(button_locator).text.strip().lower() == "remove"

    def get_cart_count(self):
        if self.is_visible(self.CART_BADGE, timeout=1):
            return int(self.get_text(self.CART_BADGE))
        return 0

    def open_cart(self):
        self.click(self.CART_LINK)
        self.wait_for_url("cart.html")
        self.pause()
