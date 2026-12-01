"""Unit tests for authentication routes: /register, /login, and /logout."""

import pytest
from werkzeug.security import check_password_hash, generate_password_hash


@pytest.mark.unit
def test_register_get_renders_form(client):
    """Verify GET /register returns 200 with username, password, and confirmation fields."""
    response = client.get("/register")
    assert response.status_code == 200
    assert b'name="username"' in response.data
    assert b'name="password"' in response.data
    assert b'name="confirmation"' in response.data


@pytest.mark.unit
@pytest.mark.parametrize(
    "form_data, expected_msg",
    [
        (
            {"username": "arslan", "password": "secret", "confirmation": "different"},
            b"Passwords-doesn",
        ),
        (
            {"username": "", "password": "secret", "confirmation": "secret"},
            b"missing-username-or-password",
        ),
        (
            {"username": "arslan", "password": "", "confirmation": ""},
            b"missing-username-or-password",
        ),
    ],
)
def test_register_post_invalid_input_returns_apology(client, form_data, expected_msg):
    """Verify POST /register returns 400 apology on mismatched or missing fields."""
    response = client.post("/register", data=form_data)
    assert response.status_code == 400
    assert expected_msg in response.data
    client.mock_db.execute.assert_not_called()


@pytest.mark.unit
def test_register_post_duplicate_username_returns_apology(client):
    """Verify POST /register rejects an already-registered username with 400."""
    client.mock_db.execute.return_value = [{"id": 1, "username": "arslan"}]

    response = client.post(
        "/register",
        data={"username": "arslan", "password": "secret", "confirmation": "secret"},
    )

    assert response.status_code == 400
    assert b"Username-already-taken" in response.data
    client.mock_db.execute.assert_called_once_with(
        "SELECT * FROM users WHERE username = ?", "arslan"
    )


@pytest.mark.unit
def test_register_post_success_hashes_password_and_redirects(client):
    """Verify POST /register stores a password hash (not plaintext) and redirects to /login."""
    client.mock_db.execute.side_effect = [[], 1]

    response = client.post(
        "/register",
        data={
            "username": "arslan",
            "password": "MySecretPassword!",
            "confirmation": "MySecretPassword!",
        },
    )

    assert response.status_code == 302
    assert response.location.endswith("/login")

    insert_call = client.mock_db.execute.call_args_list[1].args
    assert insert_call[0] == "INSERT INTO users (username, hash) VALUES(?, ?)"
    assert insert_call[1] == "arslan"
    stored_hash = insert_call[2]
    assert stored_hash != "MySecretPassword!"
    assert check_password_hash(stored_hash, "MySecretPassword!")


@pytest.mark.unit
def test_login_get_renders_form(client):
    """Verify GET /login returns 200 with username and password fields."""
    response = client.get("/login")
    assert response.status_code == 200
    assert b'name="username"' in response.data
    assert b'name="password"' in response.data


@pytest.mark.unit
@pytest.mark.parametrize(
    "form_data, expected_msg",
    [
        ({"username": "", "password": "secret"}, b"must-provide-username"),
        ({"password": "secret"}, b"must-provide-username"),
        ({"username": "arslan", "password": ""}, b"must-provide-password"),
        ({"username": "arslan"}, b"must-provide-password"),
    ],
)
def test_login_post_missing_credentials_returns_403(client, form_data, expected_msg):
    """Verify POST /login returns 403 apology when username or password is missing."""
    response = client.post("/login", data=form_data)
    assert response.status_code == 403
    assert expected_msg in response.data
    client.mock_db.execute.assert_not_called()


@pytest.mark.unit
@pytest.mark.parametrize(
    "db_rows",
    [
        [],
        [{"id": 1, "username": "arslan", "hash": generate_password_hash("correct")}],
    ],
)
def test_login_post_invalid_credentials_returns_403(client, db_rows):
    """Verify POST /login returns 403 for unknown user or wrong password."""
    client.mock_db.execute.return_value = db_rows

    response = client.post(
        "/login", data={"username": "arslan", "password": "wrong-password"}
    )

    assert response.status_code == 403
    assert b"invalid-username-and~sor-password" in response.data


@pytest.mark.unit
def test_login_post_success_sets_session_and_redirects(client):
    """Verify POST /login sets session['user_id'] and redirects to /."""
    client.mock_db.execute.return_value = [
        {"id": 7, "username": "arslan", "hash": generate_password_hash("secret123")}
    ]

    response = client.post(
        "/login", data={"username": "arslan", "password": "secret123"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/")
    with client.session_transaction() as sess:
        assert sess["user_id"] == 7


@pytest.mark.unit
def test_logout_clears_session_and_redirects(logged_in_client):
    """Verify GET /logout clears the session and redirects to /."""
    response = logged_in_client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/")
    with logged_in_client.session_transaction() as sess:
        assert "user_id" not in sess
