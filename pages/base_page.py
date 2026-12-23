"""Base page with common Selenium helpers shared by all page objects."""
import os
import time
from datetime import datetime

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.EXPLICIT_WAIT)

    # ---------- element helpers ----------
    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        return self.find(locator).text.strip()

    def is_visible(self, locator, timeout=3):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def wait_for_url(self, fragment):
        return self.wait.until(EC.url_contains(fragment))

    # ---------- utilities ----------
    @staticmethod
    def pause(seconds=None):
        """Demonstration delay so each step can be followed on screen."""
        time.sleep(config.DEMO_DELAY if seconds is None else seconds)

    @staticmethod
    def parse_price(text):
        """Convert strings like '$29.99' or 'Item total: $95.97' to float."""
        return float(text.split("$")[-1].strip())

    def take_screenshot(self, name):
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(config.SCREENSHOT_DIR, f"{name}_{stamp}.png")
        self.driver.save_screenshot(path)
        print(f"   [screenshot] {os.path.relpath(path, config.BASE_DIR)}")
        return path
