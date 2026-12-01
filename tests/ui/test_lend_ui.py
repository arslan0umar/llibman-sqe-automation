"""Selenium UI tests for lending and returning books (/lend and /lended)."""

import uuid

import pytest

from tests.pages.book_pages import AddBookPage, IndexPage
from tests.pages.lend_pages import LendPage, LendedPage


def _add_book_ui(driver, live_server, slow, title, author):
    """Add a book via the UI and wait until the index page loads."""
    add_page = AddBookPage(driver, live_server, slow=slow)
    index_page = IndexPage(driver, live_server, slow=slow)
    add_page.add_book(title, author)
    index_page.text_present(IndexPage.HEADING, "My Library")


@pytest.mark.ui
def test_lend_book_shows_in_lended_and_disappears_from_index(
    logged_in_driver, live_server, slow
):
    """Verify lending a book moves it from index to /lended with the friend's name."""
    suffix = uuid.uuid4().hex[:8]
    title = f"Lendable_{suffix}"
    author = f"Author_{suffix}"
    friend = f"Friend_{suffix}"

    _add_book_ui(logged_in_driver, live_server, slow, title, author)

    lend_page = LendPage(logged_in_driver, live_server, slow=slow)
    lended_page = LendedPage(logged_in_driver, live_server, slow=slow)
    index_page = IndexPage(logged_in_driver, live_server, slow=slow)

    lend_page.lend_book(title, friend)
    lended_page.text_present(LendedPage.HEADING, "Books Lended")

    assert (title, author, friend) in lended_page.get_lended_books()

    index_page.open_page()
    assert (title, author) not in index_page.get_books()


@pytest.mark.ui
def test_return_book_restores_it_to_index(logged_in_driver, live_server, slow):
    """Verify returning a lent book removes it from /lended and restores it to index."""
    suffix = uuid.uuid4().hex[:8]
    title = f"Returnable_{suffix}"
    author = f"Author_{suffix}"
    friend = f"Friend_{suffix}"

    _add_book_ui(logged_in_driver, live_server, slow, title, author)

    lend_page = LendPage(logged_in_driver, live_server, slow=slow)
    lended_page = LendedPage(logged_in_driver, live_server, slow=slow)
    index_page = IndexPage(logged_in_driver, live_server, slow=slow)

    lend_page.lend_book(title, friend)
    lended_page.text_present(LendedPage.HEADING, "Books Lended")
    assert (title, author, friend) in lended_page.get_lended_books()

    lended_page.return_book(title)
    lended_page.text_present(LendedPage.HEADING, "Books Lended")
    assert (title, author, friend) not in lended_page.get_lended_books()

    index_page.open_page()
    assert (title, author) in index_page.get_books()


@pytest.mark.ui
def test_lend_empty_title_shows_apology(logged_in_driver, live_server, slow):
    """Verify lending with an empty title displays an apology."""
    lend_page = LendPage(logged_in_driver, live_server, slow=slow)
    lend_page.lend_book("", "Ali")

    src = lend_page.get_apology_src()
    assert "/400/" in src
    assert "insert-a-title-not-empty-value" in src


@pytest.mark.ui
def test_lend_empty_friend_shows_apology(logged_in_driver, live_server, slow):
    """Verify lending an owned book with an empty friend displays an apology."""
    suffix = uuid.uuid4().hex[:8]
    title = f"OwnedBook_{suffix}"
    _add_book_ui(logged_in_driver, live_server, slow, title, f"Author_{suffix}")

    lend_page = LendPage(logged_in_driver, live_server, slow=slow)
    lend_page.lend_book(title, "")

    src = lend_page.get_apology_src()
    assert "/400/" in src
    assert "please-insert-author-of-this-book" in src


@pytest.mark.ui
def test_lend_unowned_book_shows_apology(logged_in_driver, live_server, slow):
    """Verify lending a title not in the library shows 'you don't have this book'."""
    lend_page = LendPage(logged_in_driver, live_server, slow=slow)
    lend_page.lend_book(f"Unowned_{uuid.uuid4().hex[:8]}", "Ali")

    src = lend_page.get_apology_src()
    assert "/400/" in src
    assert "you-don" in src
    assert "have-this-book" in src
