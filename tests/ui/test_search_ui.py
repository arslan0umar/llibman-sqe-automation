"""Selenium UI tests for live jQuery search (/search)."""

import uuid

import pytest
import requests

from tests.pages.book_pages import AddBookPage, IndexPage
from tests.pages.search_page import SearchPage


def _add_book_ui(driver, live_server, slow, title, author):
    """Add a book via the UI and wait until the index page loads."""
    add_page = AddBookPage(driver, live_server, slow=slow)
    index_page = IndexPage(driver, live_server, slow=slow)
    add_page.add_book(title, author)
    index_page.text_present(IndexPage.HEADING, "My Library")


@pytest.mark.ui
def test_search_by_title_shows_matching_results(logged_in_driver, live_server, slow):
    """Verify typing a title shows matching '#list li' results."""
    suffix = uuid.uuid4().hex[:8]
    title = f"Pragmatic_{suffix}"
    author = f"Hunt_{suffix}"
    _add_book_ui(logged_in_driver, live_server, slow, title, author)

    search_page = SearchPage(logged_in_driver, live_server, slow=slow)
    search_page.open_page()
    search_page.search(title)
    results = search_page.wait_for_results()

    assert results == [f"{title} by {author}"]


@pytest.mark.ui
def test_search_by_author_shows_matching_results(logged_in_driver, live_server, slow):
    """Verify typing an author name shows matching '#list li' results."""
    suffix = uuid.uuid4().hex[:8]
    title = f"Refactoring_{suffix}"
    author = f"Fowler_{suffix}"
    _add_book_ui(logged_in_driver, live_server, slow, title, author)

    search_page = SearchPage(logged_in_driver, live_server, slow=slow)
    search_page.open_page()
    search_page.search(author)
    results = search_page.wait_for_results()

    assert results == [f"{title} by {author}"]


@pytest.mark.ui
def test_search_no_match_shows_empty_list(logged_in_driver, live_server, slow):
    """Verify searching for a non-existent query leaves '#list li' empty."""
    search_page = SearchPage(logged_in_driver, live_server, slow=slow)
    search_page.open_page()
    search_page.search(f"NoSuchBook_{uuid.uuid4().hex[:8]}")

    assert search_page.wait_for_empty_results() == []


@pytest.mark.ui
def test_clearing_search_input_empties_results(logged_in_driver, live_server, slow):
    """Verify clearing the search input empties '#list li'."""
    suffix = uuid.uuid4().hex[:8]
    title = f"CleanArch_{suffix}"
    author = f"Martin_{suffix}"
    _add_book_ui(logged_in_driver, live_server, slow, title, author)

    search_page = SearchPage(logged_in_driver, live_server, slow=slow)
    search_page.open_page()
    search_page.search(title)
    assert len(search_page.wait_for_results()) == 1

    search_page.clear_search()
    assert search_page.wait_for_empty_results() == []


@pytest.mark.ui
def test_search_shows_only_current_users_books(logged_in_driver, live_server, slow):
    """Verify search results are scoped to the currently logged-in user."""
    suffix = uuid.uuid4().hex[:8]
    other_user = f"other_{suffix}"
    other_title = f"SecretBook_{suffix}"

    # Register another user and add a book under that user via HTTP.
    session = requests.Session()
    session.post(
        f"{live_server}/register",
        data={
            "username": other_user,
            "password": "Password123!",
            "confirmation": "Password123!",
        },
        timeout=5,
    )
    session.post(
        f"{live_server}/login",
        data={"username": other_user, "password": "Password123!"},
        timeout=5,
    )
    session.post(
        f"{live_server}/add",
        data={"title": other_title, "author": "OtherAuthor"},
        timeout=5,
    )

    own_title = f"MyBook_{suffix}"
    _add_book_ui(logged_in_driver, live_server, slow, own_title, "MyAuthor")

    search_page = SearchPage(logged_in_driver, live_server, slow=slow)
    search_page.open_page()
    search_page.search(suffix)
    results = search_page.wait_for_results()

    assert results == [f"{own_title} by MyAuthor"]
    assert all(other_title not in item for item in results)
