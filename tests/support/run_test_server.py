"""Launch the Libman Flask app on a given port with the quote API mocked."""

from pathlib import Path
import sys
from unittest.mock import MagicMock

import requests

# Add repository root so `import application` works when CWD is a temp directory.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _mock_quote_get(*args, **kwargs):
    """Return a deterministic quote response instead of calling api.quotable.io."""
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = {
        "content": "Test quote",
        "author": "Tester",
    }
    return response


requests.get = _mock_quote_get

import application  # noqa: E402


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    application.app.run(
        host="127.0.0.1",
        port=port,
        debug=False,
        use_reloader=False,
    )
