"""Creates and configures the Chrome WebDriver."""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import config


class DriverFactory:
    """Builds a ready-to-use Chrome WebDriver instance."""

    @staticmethod
    def get_driver():
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--window-size=1920,1080")
        # Stop Chrome's password manager / "password found in data breach"
        # popup, which otherwise blocks the page after logging in.
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        })
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        if config.HEADLESS:
            options.add_argument("--headless=new")

        # Selenium Manager (Selenium 4.6+) downloads the matching chromedriver.
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(0)  # rely on explicit waits only
        return driver
