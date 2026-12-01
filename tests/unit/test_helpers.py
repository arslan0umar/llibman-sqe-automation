"""Unit tests for helpers.py (apology and login_required)."""

from unittest.mock import patch

from flask import session
import pytest

from helpers import apology, login_required


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw, expected_escaped",
    [
        ("-", "--"),
        (" ", "-"),
        ("_", "__"),
        ("?", "~q"),
        ("%", "~p"),
        ("#", "~h"),
        ("/", "~s"),
        ('"', "''"),
        ("a-b c_d?e%f#g/h\"i", "a--b-c__d~qe~pf~hg~sh''i"),
    ],
)
def test_apology_escapes_special_characters(client, raw, expected_escaped):
    """Verify apology escapes memegen special characters before rendering."""
    with patch("helpers.render_template", return_value="rendered") as mock_render:
        body, status = apology(raw)

    assert body == "rendered"
    assert status == 400
    mock_render.assert_called_once_with(
        "apology.html", top=400, bottom=expected_escaped
    )


@pytest.mark.unit
@pytest.mark.parametrize("code", [400, 403, 404, 500])
def test_apology_status_codes_and_template_rendering(client, code):
    """Verify apology renders apology.html with default 400 and custom status codes."""
    import application

    with application.app.test_request_context():
        html, status = apology("bad input", code)

    assert status == code
    assert f'alt="{code}"' in html
    assert f"http://memegen.link/custom/{code}/bad-input.jpg" in html


@pytest.mark.unit
def test_apology_default_status_is_400(client):
    """Verify apology defaults to HTTP 400 when no code is provided."""
    import application

    with application.app.test_request_context():
        html, status = apology("default error")

    assert status == 400
    assert 'alt="400"' in html


@pytest.mark.unit
@pytest.mark.parametrize("message", ["", "x" * 1000])
def test_apology_boundary_messages(client, message):
    """Verify apology handles empty and very long messages without error."""
    import application

    with application.app.test_request_context():
        html, status = apology(message)

    assert status == 400
    assert "http://memegen.link/custom/400/" in html


@pytest.mark.unit
def test_login_required_redirects_when_logged_out(client):
    """Verify login_required redirects to /welcome when session lacks user_id."""
    import application

    called = False

    @login_required
    def protected_view():
        nonlocal called
        called = True
        return "secret"

    with application.app.test_request_context("/"):
        response = protected_view()

    assert not called
    assert response.status_code == 302
    assert response.location.endswith("/welcome")


@pytest.mark.unit
def test_login_required_calls_view_when_logged_in(client):
    """Verify login_required invokes the wrapped view when user_id is in session."""
    import application

    @login_required
    def protected_view(item_id, suffix="!"):
        return f"item-{item_id}{suffix}"

    with application.app.test_request_context("/"):
        session["user_id"] = 42
        result = protected_view(7, suffix="?")

    assert result == "item-7?"
