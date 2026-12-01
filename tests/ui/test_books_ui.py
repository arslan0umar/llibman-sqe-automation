"""Selenium UI tests for adding, viewing, and removing books."""

import uuid

import pytest

from tests.pages.book_pages import AddBookPage, IndexPage, RemoveBookPage


def _unique_book(prefix="Book"):
    """Return a unique (title, author) pair for test isolation."""
    suffix = uuid.uuid4().hex[:8]
    return f"{prefix}_{suffix}", f"Author_{suffix}"


@pytest.mark.ui
def test_add_book_appears_in_index_table(logged_in_driver, live_server, slow):
    """Verify adding a book displays its title and author in the index table."""
    title, author = _unique_book("CleanCode")
    add_page = AddBookPage(logged_in_driver, live_server, slow=slow)
    index_page = IndexPage(logged_in_driver, live_server, slow=slow)

    add_page.add_book(title, author)
    index_page.text_present(IndexPage.HEADING, "My Library")

    assert (title, author) in index_page.get_books()


@pytest.mark.ui
@pytest.mark.parametrize(
    "title, author, expected_fragment",
    [
        ("", "Some Author", "insert-a-title-not-empty-value"),
        ("Some Title", "", "please-insert-author-of-this-book"),
    ],
)
def test_add_book_empty_fields_shows_apology(
    logged_in_driver, live_server, slow, title, author, expected_fragment
):
    """Verify adding a book with empty title or author displays an apology."""
    add_page = AddBookPage(logged_in_driver, live_server, slow=slow)
    add_page.add_book(title, author)

    src = add_page.get_apology_src()
    assert "/400/" in src
    assert expected_fragment in src


@pytest.mark.ui
def test_remove_book_disappears_from_index(logged_in_driver, live_server, slow):
    """Verify removing a book deletes it from the index table."""
    title, author = _unique_book("ToRemove")
    add_page = AddBookPage(logged_in_driver, live_server, slow=slow)
    remove_page = RemoveBookPage(logged_in_driver, live_server, slow=slow)
    index_page = IndexPage(logged_in_driver, live_server, slow=slow)

    add_page.add_book(title, author)
    index_page.text_present(IndexPage.HEADING, "My Library")
    assert (title, author) in index_page.get_books()

    remove_page.remove_book(title)
    index_page.text_present(IndexPage.HEADING, "My Library")
    assert (title, author) not in index_page.get_books()


@pytest.mark.ui
def test_remove_book_empty_title_shows_apology(logged_in_driver, live_server, slow):
    """Verify submitting /remove with an empty title displays an apology."""
    remove_page = RemoveBookPage(logged_in_driver, live_server, slow=slow)
    remove_page.remove_book("")

    src = remove_page.get_apology_src()
    assert "/400/" in src
    assert "insert-a-title-not-empty-value" in src


@pytest.mark.ui
def test_books_listed_alphabetically_by_title(logged_in_driver, live_server, slow):
    """Verify books on the index page are ordered alphabetically by title."""
    suffix = uuid.uuid4().hex[:6]
    titles = [f"Zebra_{suffix}", f"Alpha_{suffix}", f"Middle_{suffix}"]
    add_page = AddBookPage(logged_in_driver, live_server, slow=slow)
    index_page = IndexPage(logged_in_driver, live_server, slow=slow)

    for title in titles:
        add_page.add_book(title, f"Author_{suffix}")
        index_page.text_present(IndexPage.HEADING, "My Library")

    index_page.open_page()
    displayed_titles = index_page.get_titles()
    assert displayed_titles == sorted(titles)
