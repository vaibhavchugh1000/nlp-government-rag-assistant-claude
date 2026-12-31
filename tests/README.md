# Automated tests

| Folder | Kind of test | What it checks | Needs |
|---|---|---|---|
| `unit/` | Unit tests | One function at a time: chunker, cleaner, page classifier, IDs, feedback rules | Nothing; uses temporary files only |
| `e2e/` | GUI smoke tests (end-to-end) | The main screens work in a real browser: login, admin page, user page, asking a question | The server running (`python app.py`) and Playwright |

A **smoke test** is a short check that the most important paths work at all, run before deeper testing or a demo.
Together these tests form the start of the **regression suite**: run them after every change to catch anything that broke.

Test names include the IDs used in section 10.5 of `Architecture_Overview.docx`, for example `test_ut02_...`.

## Run

```
pip install -r requirements-dev.txt
pytest tests/unit              # unit tests, a few seconds
pytest -m e2e                  # GUI smoke tests; start the server first
set HEADED=1 && pytest -m e2e  # watch the browser (Windows cmd); PowerShell: $env:HEADED=1; pytest -m e2e
```

## Reading the results

- **passed**: works as expected.
- **xfailed**: a known bug, documented in the architecture document. The test describes the correct behaviour and is expected to fail until the bug is fixed. When it is fixed, pytest reports **XPASS(strict)** as a failure, as a reminder to remove the `xfail` marker.
- **skipped**: the server is not running, so the GUI tests did not run.
- **failed**: something is broken.

The unit tests never touch `feedback.db`, `vector_db` or `data/documents`. The question smoke test adds one interaction to `feedback.db`, as normal use would.
