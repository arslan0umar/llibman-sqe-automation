"""Smoke test verifying live Flask server and Chrome WebDriver integration."""

import pytest
from selenium.webdriver.common.by import By

from tests.pages.base_page import BasePage


@pytest.mark.ui
def test_welcome_page_renders_mocked_quote(driver, live_server, slow):
    """Verify /welcome loads in Chrome and displays the mocked quote."""
    page = BasePage(driver, live_server, slow=slow)
    page.open("/welcome")
    heading = page.get_text((By.TAG_NAME, "h1"))
    body_text = page.get_text((By.TAG_NAME, "main"))

    assert "welcome to Libman" in heading
    assert "Test quote -- Tester" in body_text
