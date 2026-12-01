"""Page Objects for lending and returning books (/lend and /lended)."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from tests.pages.base_page import BasePage


class LendPage(BasePage):
    """Page Object for /lend."""

    URL_PATH = "/lend"
    TITLE_INPUT = (By.NAME, "title")
    FRIEND_INPUT = (By.NAME, "friend")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    APOLOGY_IMG = (By.CSS_SELECTOR, "main img")

    def open_page(self):
        """Navigate to the lend page."""
        return self.open(self.URL_PATH)

    def lend_book(self, title, friend):
        """Fill and submit the lend-book form."""
        self.open_page()
        self.type_text(self.TITLE_INPUT, title)
        self.type_text(self.FRIEND_INPUT, friend)
        self.click(self.SUBMIT_BUTTON)

    def get_apology_src(self):
        """Return the memegen image src attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("src")


class LendedPage(BasePage):
    """Page Object for /lended."""

    URL_PATH = "/lended"
    HEADING = (By.TAG_NAME, "h1")
    TABLE_ROWS = (By.CSS_SELECTOR, "table tbody tr")
    RETURN_SELECT = (By.CSS_SELECTOR, "select[name='title']")
    RETURN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

    def open_page(self):
        """Navigate to the lended-books page."""
        return self.open(self.URL_PATH)

    def get_lended_books(self):
        """Return a list of (title, author, friend) tuples from the lended table."""
        self.visible(self.HEADING)
        rows = self.driver.find_elements(*self.TABLE_ROWS)
        items = []
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 3:
                items.append(
                    (
                        cells[0].text.strip(),
                        cells[1].text.strip(),
                        cells[2].text.strip(),
                    )
                )
        return items

    def return_book(self, title):
        """Select a lent book from the dropdown and click Take back."""
        select_elem = self.visible(self.RETURN_SELECT)
        Select(select_elem).select_by_visible_text(title)
        self._pause()
        self.click(self.RETURN_BUTTON)
