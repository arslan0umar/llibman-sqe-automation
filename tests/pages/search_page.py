"""Page Object for the live jQuery search page (/search)."""

from selenium.common.exceptions import StaleElementReferenceException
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

    def _ajax_idle(self, driver):
        """Return True when jQuery has no active in-flight AJAX requests."""
        return driver.execute_script("return window.jQuery ? window.jQuery.active === 0 : true;")

    def wait_for_results(self, timeout=BasePage.DEFAULT_TIMEOUT):
        """Wait until AJAX settles, at least one #list li is visible, and return texts."""
        def _read_items(driver):
            if not self._ajax_idle(driver):
                return False
            items = driver.find_elements(*self.RESULT_ITEMS)
            return [item.text for item in items] if items else False

        return WebDriverWait(
            self.driver,
            timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        ).until(_read_items)

    def wait_for_empty_results(self, timeout=BasePage.DEFAULT_TIMEOUT):
        """Wait until AJAX settles and #list has no li items."""
        WebDriverWait(self.driver, timeout).until(
            lambda d: self._ajax_idle(d) and len(d.find_elements(*self.RESULT_ITEMS)) == 0
        )
        return []
