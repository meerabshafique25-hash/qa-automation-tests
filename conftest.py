"""Shared fixtures.

- Raises Playwright's assertion timeout: the issue grid renders after a
  random 0.5-5 s delay, which can exceed the 5 s default.
- Makes sure the app is being served before any test runs. If nothing is
  listening at base_url and APP_DIR is set, a local static server is started
  for the session; otherwise the run stops with a clear message.
"""
import functools
import os
import threading
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import pytest
from playwright.sync_api import Page, expect

from pages.data_issues_page import DataIssuesPage

expect.set_options(timeout=10_000)


def _is_up(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/index.html", timeout=2) as resp:
            return resp.status == 200
    except (urllib.error.URLError, OSError):
        return False


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="session", autouse=True)
def app_server(base_url):
    if _is_up(base_url):
        yield
        return

    app_dir = os.environ.get("APP_DIR")
    if not app_dir:
        pytest.exit(
            f"The app is not reachable at {base_url}/index.html.\n"
            "Start it from the app folder with:  python3 -m http.server 8080\n"
            "or set APP_DIR=/path/to/app so the tests serve it themselves.",
            returncode=1,
        )

    parsed = urlparse(base_url)
    handler = functools.partial(_QuietHandler, directory=os.path.abspath(app_dir))
    server = ThreadingHTTPServer((parsed.hostname, parsed.port or 80), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture
def data_issues(page: Page) -> DataIssuesPage:
    """Start from index.html and land on a fully loaded Data Issues grid."""
    return DataIssuesPage(page).open()
