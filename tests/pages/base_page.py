"""Base Page Object with explicit Selenium waits and optional demo slow-down."""

import time

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Shared base class for all Libman Page Objects."""

    DEFAULT_TIMEOUT = 10

    def __init__(self, driver, base_url, slow=0.0):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.slow = float(slow or 0.0)

    def _pause(self):
        """Optional pause for live TA demos (--slow); skipped when slow is 0."""
        if self.slow > 0:
            time.sleep(self.slow)

    def open(self, path=""):
        """Navigate to base_url + path."""
        target = f"{self.base_url}{path}"
        self.driver.get(target)
        self._pause()
        return self

    def visible(self, locator, timeout=DEFAULT_TIMEOUT):
        """Wait until element is visible and return it."""
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def clickable(self, locator, timeout=DEFAULT_TIMEOUT):
        """Wait until element is clickable and return it."""
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def url_contains(self, fragment, timeout=DEFAULT_TIMEOUT):
        """Wait until the current URL contains the given fragment."""
        return WebDriverWait(self.driver, timeout).until(
            EC.url_contains(fragment)
        )

    def text_present(self, locator, text, timeout=DEFAULT_TIMEOUT):
        """Wait until the given text is present in the located element."""
        return WebDriverWait(self.driver, timeout).until(
            EC.text_to_be_present_in_element(locator, text)
        )

    def click(self, locator, timeout=DEFAULT_TIMEOUT):
        """Wait for element to be clickable, click it, and optionally pause."""
        element = self.clickable(locator, timeout=timeout)
        element.click()
        self._pause()

    def type_text(self, locator, text, clear=True, timeout=DEFAULT_TIMEOUT):
        """Wait for element to be visible, optionally clear it, and send keys."""
        element = self.visible(locator, timeout=timeout)
        if clear:
            element.clear()
        if text:
            element.send_keys(text)
        self._pause()

    def get_text(self, locator, timeout=DEFAULT_TIMEOUT):
        """Wait for element to be visible and return its text."""
        return self.visible(locator, timeout=timeout).text
