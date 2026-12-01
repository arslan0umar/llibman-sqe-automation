"""Page Object for the live jQuery search page (/search)."""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from tests.pages.base_page import BasePage


class SearchPage(BasePage):
    """Page Object for /search."""

    URL_PATH = "/search"
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder='Search']")
    RESULT_LIST = (By.ID, "list")
    RESULT_ITEMS = (By.CSS_SELECTOR, "#list li")

    def open_page(self):
        """Navigate to the search page."""
        return self.open(self.URL_PATH)

    def search(self, query):
        """Type a search query into the search box (triggers keyup)."""
        self.type_text(self.SEARCH_INPUT, query)

    def clear_search(self):
        """Select all and backspace so keyup fires and clears #list."""
        element = self.visible(self.SEARCH_INPUT)
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.BACK_SPACE)
        self._pause()

    def wait_for_results(self, timeout=BasePage.DEFAULT_TIMEOUT):
        """Wait until at least one #list li item is visible and return their texts."""
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.find_elements(*self.RESULT_ITEMS)) > 0
        )
        return [item.text for item in self.driver.find_elements(*self.RESULT_ITEMS)]

    def wait_for_empty_results(self, timeout=BasePage.DEFAULT_TIMEOUT):
        """Wait until #list has no li items."""
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.find_elements(*self.RESULT_ITEMS)) == 0
        )
        return []
