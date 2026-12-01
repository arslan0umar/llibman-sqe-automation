"""Selenium UI tests for navigation, access control, /about, and /welcome."""

import pytest
from selenium.webdriver.common.by import By

from tests.pages.base_page import BasePage


@pytest.mark.ui
@pytest.mark.parametrize("path", ["/", "/add", "/remove", "/search", "/lend"])
def test_unauthenticated_routes_redirect_to_welcome(driver, live_server, slow, path):
    """Verify unauthenticated visits to protected routes redirect to /welcome."""
    page = BasePage(driver, live_server, slow=slow)
    page.open(path)
    page.url_contains("/welcome")
    assert "welcome to Libman" in page.get_text((By.TAG_NAME, "h1"))


@pytest.mark.ui
def test_about_page_displays_content(driver, live_server, slow):
    """Verify /about displays the About Libman heading and description."""
    page = BasePage(driver, live_server, slow=slow)
    page.open("/about")
    assert "About Libman" in page.get_text((By.TAG_NAME, "h1"))
    assert "This is a photo of my library" in page.get_text((By.TAG_NAME, "h4"))


@pytest.mark.ui
def test_welcome_page_shows_mocked_quote(driver, live_server, slow):
    """Verify /welcome displays the welcome banner and mocked quote."""
    page = BasePage(driver, live_server, slow=slow)
    page.open("/welcome")
    assert "welcome to Libman" in page.get_text((By.TAG_NAME, "h1"))
    assert "Test quote -- Tester" in page.get_text((By.TAG_NAME, "main"))


@pytest.mark.ui
@pytest.mark.parametrize(
    "link_text, expected_path",
    [
        ("Add", "/add"),
        ("remove", "/remove"),
        ("lend", "/lend"),
        ("lended books", "/lended"),
        ("search", "/search"),
        ("About", "/about"),
    ],
)
def test_navbar_links_navigate_when_logged_in(
    logged_in_driver, live_server, slow, link_text, expected_path
):
    """Verify each authenticated navbar link navigates to its target route."""
    page = BasePage(logged_in_driver, live_server, slow=slow)
    page.click((By.LINK_TEXT, link_text))
    page.url_contains(expected_path)
    assert expected_path in logged_in_driver.current_url
