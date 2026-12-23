"""Order complete page object."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class OrderCompletePage(BasePage):
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    COMPLETE_TEXT = (By.CLASS_NAME, "complete-text")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    EXPECTED_HEADER = "Thank you for your order!"

    def get_confirmation_header(self):
        return self.get_text(self.COMPLETE_HEADER)

    def get_confirmation_text(self):
        return self.get_text(self.COMPLETE_TEXT)

    def is_order_confirmed(self):
        return self.get_confirmation_header() == self.EXPECTED_HEADER

    def cart_is_empty(self):
        return not self.is_visible(self.CART_BADGE, timeout=1)
