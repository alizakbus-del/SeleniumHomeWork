"""Central configuration for the E-Commerce E2E automation project."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Application under test
BASE_URL = "https://www.saucedemo.com/"
USERNAME = "standard_user"
PASSWORD = "secret_sauce"

# Products to add to the cart (at least 4)
PRODUCTS_TO_ADD = [
    "Sauce Labs Backpack",
    "Sauce Labs Bike Light",
    "Sauce Labs Bolt T-Shirt",
    "Sauce Labs Fleece Jacket",
]

# Product to remove from the cart
PRODUCT_TO_REMOVE = "Sauce Labs Bike Light"

# Customer details for checkout
FIRST_NAME = "Ali"
LAST_NAME = "Tester"
POSTAL_CODE = "10001"

# Sauce Demo applies a flat 8% tax on the item total
TAX_RATE = 0.08

# Waits / delays
EXPLICIT_WAIT = 10        # seconds for WebDriverWait
DEMO_DELAY = 1            # seconds for time.sleep() so each step is visible
HEADLESS = os.getenv("HEADLESS", "0") == "1"

# Output folders
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
