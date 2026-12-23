"""Page Object Model classes for Sauce Demo."""
from pages.base_page import BasePage
from pages.login import LoginPage
from pages.inventory import InventoryPage
from pages.cart import CartPage
from pages.bill_calculator import BillCalculator
from pages.checkout import CheckoutPage
from pages.order_complete import OrderCompletePage

__all__ = [
    "BasePage",
    "LoginPage",
    "InventoryPage",
    "CartPage",
    "BillCalculator",
    "CheckoutPage",
    "OrderCompletePage",
]
