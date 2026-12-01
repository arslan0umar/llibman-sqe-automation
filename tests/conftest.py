"""Shared pytest fixtures for unit and Selenium UI tests."""

from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from unittest.mock import MagicMock, patch
import uuid

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def pytest_addoption(parser):
    """Register CLI options for headless CI runs and live-demo slow mode."""
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run Chrome in headless mode (used in CI; local runs are visible by default).",
    )
    parser.addoption(
        "--slow",
        type=float,
        default=0.0,
        help="Seconds to pause after each browser action for live demos.",
    )


def _find_free_port():
    """Return an available ephemeral TCP port on localhost."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_server(base_url, process, timeout=15.0):
    """Poll the live server until /welcome responds 200 or raise on timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Test server exited early with code {process.returncode}")
        try:
            resp = requests.get(f"{base_url}/welcome", timeout=1.0)
            if resp.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(0.1)
    raise TimeoutError(f"Live server at {base_url} did not become ready within {timeout}s")


@pytest.fixture(scope="session")
def live_server(tmp_path_factory):
    """Start the Flask app in a subprocess against a temporary copy of libman.db."""
    tmp_dir = tmp_path_factory.mktemp("libman_server")
    shutil.copy2(REPO_ROOT / "libman.db", tmp_dir / "libman.db")

    port = _find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    server_script = REPO_ROOT / "tests" / "support" / "run_test_server.py"

    log_file = open(tmp_dir / "server.log", "w", encoding="utf-8")
    process = subprocess.Popen(
        [sys.executable, str(server_script), str(port)],
        cwd=str(tmp_dir),
        stdout=log_file,
        stderr=subprocess.STDOUT,
    )
    try:
        _wait_for_server(base_url, process)
        yield base_url
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        log_file.close()


@pytest.fixture
def slow(request):
    """Return the configured --slow delay in seconds."""
    return request.config.getoption("--slow")


@pytest.fixture
def driver(request):
    """Provide a fresh Chrome WebDriver per test (visible by default; --headless for CI)."""
    options = webdriver.ChromeOptions()
    options.page_load_strategy = "eager"
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    else:
        options.add_argument("--start-maximized")

    drv = webdriver.Chrome(options=options)
    try:
        yield drv
    finally:
        drv.quit()


@pytest.fixture
def unique_user():
    """Generate a unique username and password pair for test isolation."""
    return {
        "username": f"user_{uuid.uuid4().hex[:10]}",
        "password": "Password123!",
    }


@pytest.fixture
def registered_user(live_server, unique_user):
    """Register a unique user via HTTP against the live server."""
    response = requests.post(
        f"{live_server}/register",
        data={
            "username": unique_user["username"],
            "password": unique_user["password"],
            "confirmation": unique_user["password"],
        },
        timeout=5,
    )
    assert response.status_code == 200
    return unique_user


@pytest.fixture
def logged_in_driver(driver, live_server, registered_user):
    """Log in the registered user through the browser and return the WebDriver."""
    driver.get(f"{live_server}/login")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.NAME, "username"))).send_keys(
        registered_user["username"]
    )
    driver.find_element(By.NAME, "password").send_keys(registered_user["password"])
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.presence_of_element_located((By.LINK_TEXT, "Log Out")))
    return driver


@pytest.fixture
def client():
    """Provide a Flask test client with mocked requests.get and cs50.SQL."""
    mock_quote_response = MagicMock()
    mock_quote_response.status_code = 200
    mock_quote_response.json.return_value = {
        "content": "Test quote",
        "author": "Tester",
    }
    mock_db = MagicMock()

    with patch("requests.get", return_value=mock_quote_response) as mock_get, patch(
        "cs50.SQL", return_value=mock_db
    ):
        import application

        application.app.config["TESTING"] = True
        application.db = mock_db
        mock_db.execute.reset_mock()
        mock_db.execute.side_effect = None
        mock_db.execute.return_value = []

        with patch.object(application.requests, "get", mock_get):
            test_client = application.app.test_client()
            test_client.mock_db = mock_db
            yield test_client


@pytest.fixture
def logged_in_client(client):
    """Provide a Flask test client with an authenticated session user_id."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
    return client
