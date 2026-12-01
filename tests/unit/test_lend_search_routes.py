"""Unit tests for /searched, /lend, and /lended routes."""

import pytest


@pytest.mark.unit
@pytest.mark.parametrize("route", ["/searched", "/lend", "/lended"])
def test_lend_and_search_routes_require_login(client, route):
    """Verify unauthenticated requests to search/lend routes redirect to /welcome."""
    response = client.get(route)
    assert response.status_code == 302
    assert response.location.endswith("/welcome")


@pytest.mark.unit
@pytest.mark.parametrize("query_string", ["", "?q="])
def test_searched_empty_query_returns_empty_list(logged_in_client, query_string):
    """Verify GET /searched with empty or missing q returns []."""
    logged_in_client.mock_db.execute.return_value = [{"username": "talha"}]

    response = logged_in_client.get(f"/searched{query_string}")

    assert response.status_code == 200
    assert response.get_json() == []
    logged_in_client.mock_db.execute.assert_called_once_with(
        "SELECT username FROM users WHERE id=?", 1
    )


@pytest.mark.unit
def test_searched_no_match_returns_empty_list(logged_in_client):
    """Verify GET /searched returns [] when no books match the query."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        [],
    ]

    response = logged_in_client.get("/searched?q=NonExistent")

    assert response.status_code == 200
    assert response.get_json() == []


@pytest.mark.unit
@pytest.mark.parametrize(
    "query, returned_books",
    [
        ("Dune", [{"title": "Dune", "author": "Frank Herbert", "user": "talha"}]),
        ("Herbert", [{"title": "Dune", "author": "Frank Herbert", "user": "talha"}]),
        ("C++ & #1?", [{"title": "C++ & #1?", "author": "Author", "user": "talha"}]),
    ],
)
def test_searched_matches_title_or_author_for_logged_in_user(
    logged_in_client, query, returned_books
):
    """Verify GET /searched queries title and author scoped to the logged-in user."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        returned_books,
    ]

    response = logged_in_client.get("/searched", query_string={"q": query})

    assert response.status_code == 200
    assert response.get_json() == returned_books
    assert logged_in_client.mock_db.execute.call_args_list[1].args == (
        "SELECT * FROM books WHERE title LIKE ? AND user LIKE ? OR author LIKE ? AND user LIKE ?",
        f"%{query}%",
        "talha",
        f"%{query}%",
        "talha",
    )


@pytest.mark.unit
def test_lend_get_renders_form(logged_in_client):
    """Verify GET /lend returns 200 and renders the lend form."""
    response = logged_in_client.get("/lend")
    assert response.status_code == 200
    assert b'name="title"' in response.data
    assert b'name="friend"' in response.data


@pytest.mark.unit
@pytest.mark.parametrize("form_data", [{"title": "", "friend": "Ali"}, {"friend": "Ali"}])
def test_lend_post_missing_title_returns_apology(logged_in_client, form_data):
    """Verify POST /lend returns 400 apology when title is missing."""
    response = logged_in_client.post("/lend", data=form_data)
    assert response.status_code == 400
    assert b"insert-a-title-not-empty-value" in response.data
    logged_in_client.mock_db.execute.assert_not_called()


@pytest.mark.unit
def test_lend_post_book_not_found_returns_apology(logged_in_client):
    """Verify POST /lend returns 400 apology when the book is not found."""
    logged_in_client.mock_db.execute.return_value = []

    response = logged_in_client.post(
        "/lend", data={"title": "Unknown Book", "friend": "Ali"}
    )

    assert response.status_code == 400
    assert b"you-don't-have-this-book" in response.data or b"you-don%27t-have-this-book" in response.data


@pytest.mark.unit
def test_lend_post_missing_friend_returns_apology(logged_in_client):
    """Verify POST /lend returns 400 apology when friend is missing."""
    logged_in_client.mock_db.execute.return_value = [{"title": "Dune"}]

    response = logged_in_client.post("/lend", data={"title": "Dune", "friend": ""})

    assert response.status_code == 400
    assert b"please-insert-author-of-this-book" in response.data


@pytest.mark.unit
def test_lend_post_success_moves_book_to_lends_and_redirects(logged_in_client):
    """Verify POST /lend inserts into lends, deletes from books, and redirects to /lended."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"title": "Dune"}],
        [{"username": "talha"}],
        [{"author": "Frank Herbert"}],
        None,
        None,
        [{"title": "Dune", "author": "Frank Herbert", "friend": "Ali"}],
    ]

    response = logged_in_client.post("/lend", data={"title": "Dune", "friend": "Ali"})

    assert response.status_code == 302
    assert response.location.endswith("/lended")
    calls = logged_in_client.mock_db.execute.call_args_list
    assert calls[3].args == (
        "INSERT INTO lends (user, title, author, friend) VALUES(?, ?,?, ?)",
        "talha",
        "Dune",
        "Frank Herbert",
        "Ali",
    )
    assert calls[4].args == (
        "DELETE FROM books WHERE title LIKE ? AND user LIKE ?",
        "Dune",
        "talha",
    )


@pytest.mark.unit
def test_lended_get_lists_lent_books(logged_in_client):
    """Verify GET /lended displays books currently lent out by the user."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        [{"title": "Dune", "author": "Frank Herbert", "friend": "Ali"}],
    ]

    response = logged_in_client.get("/lended")

    assert response.status_code == 200
    assert b"Books Lended" in response.data
    assert b"Dune" in response.data
    assert b"Frank Herbert" in response.data
    assert b"Ali" in response.data


@pytest.mark.unit
def test_lended_post_return_flow_restores_book_and_redirects(logged_in_client):
    """Verify POST /lended deletes from lends, re-inserts into books, and redirects."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        [{"title": "Dune", "author": "Frank Herbert", "friend": "Ali"}],
        [{"author": "Frank Herbert"}],
        None,
        None,
    ]

    response = logged_in_client.post("/lended", data={"title": "Dune"})

    assert response.status_code == 302
    assert response.location.endswith("/lended")
    calls = logged_in_client.mock_db.execute.call_args_list
    assert calls[3].args == (
        "DELETE FROM lends WHERE title=? AND user=?",
        "Dune",
        "talha",
    )
    assert calls[4].args == (
        "INSERT INTO books (user, title, author) VALUES(?, ?, ?)",
        "talha",
        "Dune",
        "Frank Herbert",
    )


@pytest.mark.unit
def test_lended_post_unknown_title_raises_index_error_bug(logged_in_client):
    """Document known bug: POST /lended with an unknown title raises IndexError."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        [],
        [],
    ]

    # Actual app behavior: author = db.execute(...)[0]['author'] raises IndexError
    # when the submitted title does not exist in lends.
    with pytest.raises(IndexError):
        logged_in_client.post("/lended", data={"title": "NotLent"})
