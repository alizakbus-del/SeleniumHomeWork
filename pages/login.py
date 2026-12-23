"""Login page object."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "h3[data-test='error']")
    INVENTORY_TITLE = (By.XPATH, "//span[@class='title' and text()='Products']")

    def open(self, url):
        self.driver.get(url)
        self.find(self.LOGIN_BUTTON)
        self.pause()

    def login(self, username, password):
        self.type(self.USERNAME_INPUT, username)
        self.type(self.PASSWORD_INPUT, password)
        self.pause()
        self.click(self.LOGIN_BUTTON)

    def is_login_successful(self):
        """Login succeeded if we land on the inventory page with 'Products' title."""
        if self.is_visible(self.ERROR_MESSAGE, timeout=1):
            print(f"   Login error: {self.get_text(self.ERROR_MESSAGE)}")
            return False
        return "inventory.html" in self.driver.current_url and self.is_visible(
            self.INVENTORY_TITLE
        )
