"""Unit tests for book management routes: /, /add, and /remove."""

import pytest


@pytest.mark.unit
@pytest.mark.parametrize("route", ["/", "/add", "/remove"])
def test_book_routes_require_login(client, route):
    """Verify unauthenticated requests to book routes redirect to /welcome."""
    response = client.get(route)
    assert response.status_code == 302
    assert response.location.endswith("/welcome")


@pytest.mark.unit
def test_index_lists_user_books(logged_in_client):
    """Verify GET / queries books for the logged-in user and renders them."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        [
            {"title": "Clean Code", "author": "Robert C. Martin"},
            {"title": "The Pragmatic Programmer", "author": "Andy Hunt"},
        ],
    ]

    response = logged_in_client.get("/")

    assert response.status_code == 200
    assert b"My Library" in response.data
    assert b"Clean Code" in response.data
    assert b"Robert C. Martin" in response.data
    assert b"The Pragmatic Programmer" in response.data
    assert logged_in_client.mock_db.execute.call_args_list[1].args == (
        "SELECT title,author FROM books WHERE user = ? ORDER BY title",
        "talha",
    )


@pytest.mark.unit
def test_add_get_renders_form(logged_in_client):
    """Verify GET /add returns 200 and renders the add-book form."""
    response = logged_in_client.get("/add")
    assert response.status_code == 200
    assert b'name="title"' in response.data
    assert b'name="author"' in response.data


@pytest.mark.unit
@pytest.mark.parametrize(
    "form_data, expected_msg",
    [
        ({"title": "", "author": "Author"}, b"insert-a-title-not-empty-value"),
        ({"author": "Author"}, b"insert-a-title-not-empty-value"),
        ({"title": "Dune", "author": ""}, b"please-insert-author-of-this-book"),
        ({"title": "Dune"}, b"please-insert-author-of-this-book"),
    ],
)
def test_add_post_missing_fields_returns_apology(logged_in_client, form_data, expected_msg):
    """Verify POST /add returns 400 apology when title or author is missing."""
    response = logged_in_client.post("/add", data=form_data)
    assert response.status_code == 400
    assert expected_msg in response.data
    logged_in_client.mock_db.execute.assert_not_called()


@pytest.mark.unit
@pytest.mark.parametrize(
    "title, author",
    [
        ("Dune", "Frank Herbert"),
        ("   Spaces Around   ", "   Author Name   "),
        ("T" * 300, "A" * 300),
        ("C++ & Python: 100% 'Special' #1?", "O'Reilly / Author-2"),
    ],
)
def test_add_post_success_and_boundary_inputs(logged_in_client, title, author):
    """Verify POST /add inserts book for the current user and redirects to /."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        None,
    ]

    response = logged_in_client.post("/add", data={"title": title, "author": author})

    assert response.status_code == 302
    assert response.location.endswith("/")
    assert logged_in_client.mock_db.execute.call_args_list[1].args == (
        "INSERT INTO books (title, author, user) VALUES(?,?, ?)",
        title,
        author,
        "talha",
    )


@pytest.mark.unit
def test_remove_get_renders_form(logged_in_client):
    """Verify GET /remove returns 200 and renders the remove-book form."""
    response = logged_in_client.get("/remove")
    assert response.status_code == 200
    assert b'name="title"' in response.data


@pytest.mark.unit
@pytest.mark.parametrize("form_data", [{"title": ""}, {}])
def test_remove_post_missing_title_returns_apology(logged_in_client, form_data):
    """Verify POST /remove returns 400 apology when title is missing."""
    response = logged_in_client.post("/remove", data=form_data)
    assert response.status_code == 400
    assert b"insert-a-title-not-empty-value" in response.data
    logged_in_client.mock_db.execute.assert_not_called()


@pytest.mark.unit
def test_remove_post_executes_delete_for_user(logged_in_client):
    """Verify POST /remove deletes the matching title for the logged-in user."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        None,
    ]

    response = logged_in_client.post("/remove", data={"title": "Dune"})

    assert response.status_code == 302
    assert response.location.endswith("/")
    assert logged_in_client.mock_db.execute.call_args_list[1].args == (
        "DELETE FROM books WHERE title LIKE ? AND user LIKE ?",
        "Dune",
        "talha",
    )


@pytest.mark.unit
def test_remove_post_like_wildcard_known_bug(logged_in_client):
    """Document known bug: /remove uses SQL LIKE so '%' acts as a wildcard."""
    logged_in_client.mock_db.execute.side_effect = [
        [{"username": "talha"}],
        None,
    ]

    response = logged_in_client.post("/remove", data={"title": "%"})

    # Actual app behavior: '%' is passed unescaped into LIKE ?, matching all books.
    assert response.status_code == 302
    assert logged_in_client.mock_db.execute.call_args_list[1].args == (
        "DELETE FROM books WHERE title LIKE ? AND user LIKE ?",
        "%",
        "talha",
    )
