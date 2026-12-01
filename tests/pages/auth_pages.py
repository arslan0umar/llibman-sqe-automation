"""Page Objects for authentication pages (/register and /login)."""

from selenium.webdriver.common.by import By

from tests.pages.base_page import BasePage


class RegisterPage(BasePage):
    """Page Object for /register."""

    URL_PATH = "/register"
    USERNAME_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.NAME, "password")
    CONFIRMATION_INPUT = (By.NAME, "confirmation")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    APOLOGY_IMG = (By.CSS_SELECTOR, "main img")

    def open_page(self):
        """Navigate to the registration page."""
        return self.open(self.URL_PATH)

    def register(self, username, password, confirmation=None):
        """Fill and submit the registration form."""
        confirm_value = password if confirmation is None else confirmation
        self.open_page()
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.type_text(self.CONFIRMATION_INPUT, confirm_value)
        self.click(self.SUBMIT_BUTTON)

    def get_apology_src(self):
        """Return the memegen image src attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("src")


class LoginPage(BasePage):
    """Page Object for /login."""

    URL_PATH = "/login"
    USERNAME_INPUT = (By.NAME, "username")
    PASSWORD_INPUT = (By.NAME, "password")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    LOGOUT_LINK = (By.LINK_TEXT, "Log Out")
    MAIN_HEADING = (By.TAG_NAME, "h1")
    APOLOGY_IMG = (By.CSS_SELECTOR, "main img")

    def open_page(self):
        """Navigate to the login page."""
        return self.open(self.URL_PATH)

    def login(self, username, password):
        """Fill and submit the login form."""
        self.open_page()
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.SUBMIT_BUTTON)

    def logout(self):
        """Click the Log Out link in the navbar."""
        self.click(self.LOGOUT_LINK)

    def get_apology_src(self):
        """Return the memegen image src attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("src")

    def get_apology_alt(self):
        """Return the status code alt attribute from an apology page."""
        return self.visible(self.APOLOGY_IMG).get_attribute("alt")
