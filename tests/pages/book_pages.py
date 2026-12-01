"""Page Objects for book management pages (/, /add, and /remove)."""

from selenium.webdriver.common.by import By

from tests.pages.base_page import BasePage


class IndexPage(BasePage):
    """Page Object for / (My Library table)."""

    URL_PATH = "/"
    HEADING = (By.TAG_NAME, "h1")
    TABLE_ROWS = (By.CSS_SELECTOR, "table tbody tr")

    def open_page(self):
        """Navigate to the library index page."""
        return self.open(self.URL_PATH)

    def get_books(self):
        """Return a list of (title, author) tuples from the library table."""
        self.visible(self.HEADING)
        rows = self.driver.find_elements(*self.TABLE_ROWS)
        books = []
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 2:
                books.append((cells[0].text.strip(), cells[1].text.strip()))
        return books

    def get_titles(self):
        """Return the ordered list of book titles displayed on the index page."""
        return [title for title, _ in self.get_books()]


class AddBookPage(BasePage):
    """Page Object for /add."""

    URL_PATH = "/add"
    TITLE_INPUT = (By.NAME, "title")
    AUTHOR_INPUT = (By.NAME, "author")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    APOLOGY_IMG = (By.CSS_SELECTOR, "main img")

    def open_page(self):
        """Navigate to the add-book page."""
        return self.open(self.URL_PATH)

    def add_book(self, title, author):
        """Fill and submit the add-book form."""
        self.open_page()
        self.type_text(self.TITLE_INPUT, title)
        self.type_text(self.AUTHOR_INPUT, author)
        self.click(self.SUBMIT_BUTTON)

    def get_apology_src(self):
        """Return the memegen image src attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("src")


class RemoveBookPage(BasePage):
    """Page Object for /remove."""

    URL_PATH = "/remove"
    TITLE_INPUT = (By.NAME, "title")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    APOLOGY_IMG = (By.CSS_SELECTOR, "main img")

    def open_page(self):
        """Navigate to the remove-book page."""
        return self.open(self.URL_PATH)

    def remove_book(self, title):
        """Fill and submit the remove-book form."""
        self.open_page()
        self.type_text(self.TITLE_INPUT, title)
        self.click(self.SUBMIT_BUTTON)

    def get_apology_src(self):
        """Return the memegen image src attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("src")
