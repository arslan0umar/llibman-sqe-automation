"""Selenium UI tests for registration, login, logout, and access control."""

import pytest
from selenium.webdriver.common.by import By

from tests.pages.auth_pages import LoginPage, RegisterPage
from tests.pages.base_page import BasePage


@pytest.mark.ui
def test_register_login_index_logout_flow(driver, live_server, unique_user, slow):
    """Verify full user lifecycle: register -> login -> index page -> logout -> welcome."""
    reg_page = RegisterPage(driver, live_server, slow=slow)
    login_page = LoginPage(driver, live_server, slow=slow)

    reg_page.register(unique_user["username"], unique_user["password"])
    reg_page.url_contains("/login")

    login_page.type_text(LoginPage.USERNAME_INPUT, unique_user["username"])
    login_page.type_text(LoginPage.PASSWORD_INPUT, unique_user["password"])
    login_page.click(LoginPage.SUBMIT_BUTTON)

    login_page.text_present(LoginPage.MAIN_HEADING, "My Library")
    assert "My Library" in login_page.get_text(LoginPage.MAIN_HEADING)

    login_page.logout()
    login_page.url_contains("/welcome")
    assert "welcome to Libman" in login_page.get_text((By.TAG_NAME, "h1"))


@pytest.mark.ui
def test_register_mismatched_passwords_shows_apology(driver, live_server, unique_user, slow):
    """Verify registering with mismatched passwords displays an apology."""
    reg_page = RegisterPage(driver, live_server, slow=slow)
    reg_page.register(unique_user["username"], "Password123!", "Different123!")

    src = reg_page.get_apology_src()
    assert "/400/" in src
    assert "Passwords" in src


@pytest.mark.ui
@pytest.mark.parametrize(
    "username, password, confirmation",
    [
        ("", "Password123!", "Password123!"),
        ("someone", "", ""),
    ],
)
def test_register_empty_fields_shows_apology(
    driver, live_server, slow, username, password, confirmation
):
    """Verify registering with empty username or password displays an apology."""
    reg_page = RegisterPage(driver, live_server, slow=slow)
    reg_page.register(username, password, confirmation)

    src = reg_page.get_apology_src()
    assert "/400/" in src
    assert "missing-username-or-password" in src


@pytest.mark.ui
def test_register_duplicate_username_shows_apology(driver, live_server, registered_user, slow):
    """Verify registering with an already-taken username displays an apology."""
    reg_page = RegisterPage(driver, live_server, slow=slow)
    reg_page.register(registered_user["username"], registered_user["password"])

    src = reg_page.get_apology_src()
    assert "/400/" in src
    assert "Username-already-taken" in src


@pytest.mark.ui
def test_login_wrong_password_shows_apology(driver, live_server, registered_user, slow):
    """Verify logging in with an incorrect password displays a 403 apology."""
    login_page = LoginPage(driver, live_server, slow=slow)
    login_page.login(registered_user["username"], "WrongPassword!")

    assert login_page.get_apology_alt() == "403"
    assert "invalid-username" in login_page.get_apology_src()


@pytest.mark.ui
def test_protected_url_logged_out_redirects_to_welcome(driver, live_server, slow):
    """Verify visiting a protected URL while logged out lands on /welcome."""
    page = BasePage(driver, live_server, slow=slow)
    page.open("/")
    page.url_contains("/welcome")
    assert "welcome to Libman" in page.get_text((By.TAG_NAME, "h1"))
