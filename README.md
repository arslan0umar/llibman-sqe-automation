# Libman — UI Test Automation Using pytest, Selenium, and Git

## Overview
Automated unit and Selenium UI test suite for **Libman**, a Flask-based personal library management web application (inspired by CS50 Finance). Users can register, log in, add/remove books, search live with jQuery, and lend/return books.

## Setup
```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements-test.txt
```

## Running Tests
```bash
# Run fast unit tests (no browser)
pytest -m unit

# Run Selenium UI tests (visible Chrome window by default)
pytest -m ui

# Run Selenium UI tests in headless mode (used in CI)
pytest -m ui --headless
```

## Live Demo
UI tests launch a **visible, maximized Chrome window** by default so you can watch each interaction live. Unit tests (`pytest -m unit`) do not open a browser.

```bash
# Run all UI tests in a visible Chrome window
pytest -m ui

# Run all UI tests with a 1-second pause after each browser action
pytest -m ui --slow 1

# Run only authentication UI tests in slow demo mode
pytest tests/ui/test_auth_ui.py --slow 1
```

## Project Structure
```text
llibman/
├── application.py                 # Flask application (unmodified)
├── helpers.py                     # Apology & login_required helpers (unmodified)
├── libman.db                      # Original SQLite database (unmodified)
├── templates/                     # Jinja2 HTML templates
├── static/                        # Static CSS/assets
├── pytest.ini                     # Pytest configuration and markers
├── requirements-test.txt          # Pinned test dependencies
├── .github/workflows/ci.yml       # GitHub Actions CI workflow
└── tests/
    ├── conftest.py                # Shared fixtures (live server, Chrome driver, test client)
    ├── support/
    │   └── run_test_server.py     # Subprocess Flask server with mocked quote API
    ├── pages/                     # Page Object Model (POM) classes
    │   ├── base_page.py
    │   ├── auth_pages.py
    │   ├── book_pages.py
    │   ├── search_page.py
    │   └── lend_pages.py
    ├── unit/                      # Unit tests (@pytest.mark.unit)
    │   ├── test_helpers.py
    │   ├── test_auth_routes.py
    │   ├── test_book_routes.py
    │   └── test_lend_search_routes.py
    └── ui/                        # Selenium UI tests (@pytest.mark.ui)
        ├── test_auth_ui.py
        ├── test_books_ui.py
        ├── test_search_ui.py
        ├── test_lend_ui.py
        └── test_navigation_ui.py
```

## Team & Issues
| # | Issue | Owner | Label |
|---|-------|-------|-------|
| 1 | Project skeleton, pytest.ini, requirements-test.txt, .gitignore, README | Muhammad Arslan (`arslan0umar`) | `infra` |
| 2 | Test fixtures: live Flask server, quote API mock, visible Chrome driver, BasePage | Muhammad Arslan (`arslan0umar`) | `infra` |
| 3 | Unit tests for `helpers.py`: `apology` and `login_required` | Muhammad Arslan (`arslan0umar`) | `unit` |
| 4 | Unit tests for auth routes: `register`, `login`, `logout` | Muhammad Arslan (`arslan0umar`) | `unit` |
| 5 | Auth Page Objects and Selenium UI tests | Muhammad Arslan (`arslan0umar`) | `ui` |
| 6 | GitHub Actions CI workflow: pytest on push and PR to `main` | Muhammad Arslan (`arslan0umar`) | `ci` |
| 7 | Unit tests for book routes: `add` and `remove` incl. boundary & LIKE-wildcard cases | Muhammad Talha (`mtalha055`) | `unit` |
| 8 | Unit tests for `/searched` and `lend`/`lended` routes incl. `IndexError` bug | Muhammad Talha (`mtalha055`) | `unit` |
| 9 | Books Page Objects and UI tests: add and remove a book | Muhammad Talha (`mtalha055`) | `ui` |
| 10 | Search Page Object and UI tests: live jQuery search | Muhammad Talha (`mtalha055`) | `ui` |
| 11 | Lend Page Objects and UI tests: lend, view in `/lended`, return, unowned book | Muhammad Talha (`mtalha055`) | `ui` |
| 12 | Navigation & access-control UI tests, README test summary, coverage report | Muhammad Talha (`mtalha055`) | `ui`, `docs` |

## Test Summary
Total: **106 tests** (**69 unit** + **37 Selenium UI**)

| Suite | Marker | File | Count |
|-------|--------|------|------:|
| Helpers unit tests | `unit` | `tests/unit/test_helpers.py` | 18 |
| Auth routes unit tests | `unit` | `tests/unit/test_auth_routes.py` | 15 |
| Book routes unit tests | `unit` | `tests/unit/test_book_routes.py` | 18 |
| Search & lend routes unit tests | `unit` | `tests/unit/test_lend_search_routes.py` | 18 |
| Live server + driver smoke test | `ui` | `tests/ui/test_smoke.py` | 1 |
| Auth UI tests | `ui` | `tests/ui/test_auth_ui.py` | 7 |
| Books UI tests | `ui` | `tests/ui/test_books_ui.py` | 6 |
| Live jQuery search UI tests | `ui` | `tests/ui/test_search_ui.py` | 5 |
| Lend & return UI tests | `ui` | `tests/ui/test_lend_ui.py` | 5 |
| Navigation & access-control UI tests | `ui` | `tests/ui/test_navigation_ui.py` | 13 |

## Coverage Report
Run unit test coverage (excluding `tests/` via `.coveragerc`):
```bash
pytest -m unit --cov=. --cov-report=term-missing --cov-report=html
```
Open `htmlcov/index.html` in any browser to inspect line-by-line coverage.

| Module | Statements | Missed | Coverage |
|--------|-----------:|-------:|---------:|
| `application.py` | 172 | 10 | 94% |
| `helpers.py` | 18 | 0 | 100% |
| **Total** | **190** | **10** | **95%** |
