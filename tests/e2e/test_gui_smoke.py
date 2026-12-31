"""GUI smoke tests: quick end-to-end checks that the main screens work in a real browser.

They drive the running application exactly as a user would. They do not upload
documents. Asking a question writes one interaction to the real feedback.db,
as normal use would; no feedback is submitted.

How to run (server must already be running: python app.py):
    pytest -m e2e                  # headless
    set HEADED=1 && pytest -m e2e  # watch it in a browser window (Windows cmd)
    APP_URL=http://host:port       # to test another address
"""
import os
import urllib.request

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
        except Exception:
            b = p.chromium.launch(headless=not HEADED)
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


def test_tc00_login_page_loads(page):
    page.goto(APP_URL + "/")
    assert "Sign in" in page.title()
    assert page.is_visible("#loginButton")


def test_wrong_password_shows_error(page):
    login(page, "admin", "wrong-password")
    page.wait_for_function("document.querySelector('#result').innerText.trim().length > 0")
    assert "Invalid" in page.inner_text("#result")
    assert page.url.rstrip("/") == APP_URL


def test_tc01_admin_login_opens_dashboard_with_documents(page):
    login(page, "admin", "admin")
    page.wait_for_url(APP_URL + "/admin")
    assert page.is_visible("#document"), "upload control should be visible"
    assert page.locator("tr[data-document-name]").count() > 0, "document list is empty"


def test_user_login_opens_question_page(page):
    login(page, "user", "user")
    page.wait_for_url(APP_URL + "/user")
    assert page.is_visible("#query")
    assert page.is_disabled("#helpfulFeedback"), "feedback must be disabled before an answer"


def test_tc05_tc06_question_gets_an_answer_with_sources(page):
    login(page, "user", "user")
    page.wait_for_url(APP_URL + "/user")
    page.fill("#query", "How much money does a farmer family get each year under PM-KISAN?")
    with page.expect_response(lambda r: r.url.endswith("/user/query"), timeout=180_000) as response:
        page.click("#askButton")
    status = response.value.status
    assert status == 200, (f"/user/query returned HTTP {status}; the page shows: "
                           f"{page.inner_text('#message')!r}. Check the server log (for example the Gemini API key).")
    page.wait_for_function("!document.querySelector('#helpfulFeedback').disabled", timeout=30_000)
    assert int(page.inner_text("#sourceCount") or 0) > 0, "no sources shown"
    assert page.inner_text("#answer").strip(), "answer is empty"
