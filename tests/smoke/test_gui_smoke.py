"""GUI smoke tests: quick end-to-end checks that the main screens work in a real browser.

They drive the running application exactly as a user would. They do not upload
documents. Asking a question writes one interaction to feedback.db, as normal use
would; scripts/smoke/smoke_run.py backs the file up and restores it afterwards.

Each test's docstring is its expected result; it is copied into the smoke test report.

How to run:
    python scripts/smoke/smoke_run.py      # full pre-merge run with Word report (recommended)
    pytest -m e2e                  # tests only; start the server first with: python app.py
    HEADED=1                       # environment variable: watch it in a browser window
    APP_URL=http://host:port       # to test another address
"""
import json
import os
import urllib.request
from pathlib import Path

import pytest

pytestmark = pytest.mark.e2e

APP_URL = os.environ.get("APP_URL", "http://127.0.0.1:5000").rstrip("/")
HEADED = os.environ.get("HEADED") == "1"


def server_is_up():
    try:
        urllib.request.urlopen(APP_URL, timeout=3)
        return True
    except OSError:
        return False


@pytest.fixture(scope="module")
def browser():
    if not server_is_up():
        pytest.skip(f"Server not running at {APP_URL}; start it with: python app.py")
    sync_api = pytest.importorskip("playwright.sync_api", reason="pip install -r requirements-dev.txt")
    with sync_api.sync_playwright() as p:
        try:  # use the installed Microsoft Edge; fall back to Playwright's Chromium
            b = p.chromium.launch(channel="msedge", headless=not HEADED, slow_mo=500 if HEADED else 0)
            name = "Microsoft Edge"
        except Exception:
            b = p.chromium.launch(headless=not HEADED)
            name = "Chromium"
        evidence = os.environ.get("SMOKE_EVIDENCE_DIR")
        if evidence:
            Path(evidence).mkdir(parents=True, exist_ok=True)
            (Path(evidence) / "browser.json").write_text(json.dumps({"browser": f"{name} {b.version}"}))
        yield b
        b.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(viewport={"width": 1400, "height": 1000})
    pg = context.new_page()
    yield pg
    context.close()


def login(page, user, password):
    page.goto(APP_URL + "/")
    page.fill("#userId", user)
    page.fill("#password", password)
    page.click("#loginButton")


def test_tc00_login_page_loads(page, snap):
    """The sign-in page opens with the user ID, password and Sign in controls."""
    page.goto(APP_URL + "/")
    snap(page, "login_page", "Sign-in page")
    assert "Sign in" in page.title()
    assert page.is_visible("#loginButton")


def test_wrong_password_shows_error(page, snap):
    """A wrong password shows "Invalid ID or password" and stays on the sign-in page."""
    login(page, "admin", "wrong-password")
    page.wait_for_function("document.querySelector('#result').innerText.trim().length > 0")
    snap(page, "wrong_password", "Error after a wrong password")
    assert "Invalid" in page.inner_text("#result")
    assert page.url.rstrip("/") == APP_URL


def test_tc01_admin_login_opens_dashboard_with_documents(page, snap):
    """Admin sign-in opens the dashboard with the upload control and a non-empty document list."""
    login(page, "admin", "admin")
    page.wait_for_url(APP_URL + "/admin")
    page.wait_for_load_state("networkidle")
    snap(page, "admin_dashboard", "Admin dashboard after signing in")
    assert page.is_visible("#document"), "upload control should be visible"
    assert page.locator("tr[data-document-name]").count() > 0, "document list is empty"


def test_user_login_opens_question_page(page, snap):
    """User sign-in opens the question page; feedback buttons are disabled before any answer."""
    login(page, "user", "user")
    page.wait_for_url(APP_URL + "/user")
    snap(page, "user_page", "Question page after signing in")
    assert page.is_visible("#query")
    assert page.is_disabled("#helpfulFeedback"), "feedback must be disabled before an answer"


def test_tc05_tc06_question_gets_an_answer_with_sources(page, snap):
    """A PM-KISAN question returns HTTP 200, an answer with at least one source, and enables feedback."""
    login(page, "user", "user")
    page.wait_for_url(APP_URL + "/user")
    page.fill("#query", "How much money does a farmer family get each year under PM-KISAN?")
    snap(page, "question_typed", "Question typed before asking")
    with page.expect_response(lambda r: r.url.endswith("/user/query"), timeout=180_000) as response:
        page.click("#askButton")
    status = response.value.status
    page.wait_for_timeout(1000)
    snap(page, "answer", f"Page after asking (HTTP {status})")
    assert status == 200, (f"/user/query returned HTTP {status}; the page shows: "
                           f"{page.inner_text('#message')!r}. Check the server log (for example the Gemini API key).")
    page.wait_for_function("!document.querySelector('#helpfulFeedback').disabled", timeout=30_000)
    assert int(page.inner_text("#sourceCount") or 0) > 0, "no sources shown"
    assert page.inner_text("#answer").strip(), "answer is empty"
