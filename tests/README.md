# Tests

| Type | Checks | Tests | Test cases | Results |
|---|---|---|---|---|
| unit | one function or class on its own | `tests/unit/` | `docs/testing/test_cases/unit/` | `reports/unit/` |
| integration | modules working together, for example ingestion with the vector store | `tests/integration/` | `docs/testing/test_cases/integration/` | `reports/integration/` |
| system | the whole application against its requirements | `tests/system/` | `docs/testing/test_cases/system/` | `reports/system/` |
| acceptance | user acceptance (UAT): does it meet what users asked for | `tests/acceptance/` | `docs/testing/test_cases/acceptance/` | `reports/acceptance/` |
| smoke | a short check that the main paths work at all | `tests/smoke/` | `docs/testing/test_cases/smoke/` | `reports/smoke/` |
| sanity | a narrow check of one fix or change | `tests/sanity/` | `docs/testing/test_cases/sanity/` | `reports/sanity/` |
| regression | checks that fixed bugs and working features stay that way | `tests/regression/` | `docs/testing/test_cases/regression/` | `reports/regression/` |
| e2e | complete user journeys through the browser | `tests/e2e/` | `docs/testing/test_cases/e2e/` | `reports/e2e/` |
| api | requests and responses of each web route | `tests/api/` | `docs/testing/test_cases/api/` | `reports/api/` |
| performance | speed and behaviour under load | `tests/performance/` | `docs/testing/test_cases/performance/` | `reports/performance/` |
| security | sign-in, access control, unsafe input and uploads | `tests/security/` | `docs/testing/test_cases/security/` | `reports/security/` |
| compatibility | browsers, operating systems and file formats | `tests/compatibility/` | `docs/testing/test_cases/compatibility/` | `reports/compatibility/` |
| usability | how easy the screens are to use | `tests/usability/` | `docs/testing/test_cases/usability/` | `reports/usability/` |
| accessibility | keyboard, screen reader and contrast checks | `tests/accessibility/` | `docs/testing/test_cases/accessibility/` | `reports/accessibility/` |

Today only `unit/` and `smoke/` contain tests. Shared sample data goes in `fixtures/`.

## Running

Install the testing tools once: `pip install -r requirements-dev.txt`

```bash
pytest tests/unit          # unit tests, a few seconds
pytest -m e2e tests/smoke  # browser tests; start the server first with: python app.py
```

The full pre-merge run is described in `docs/testing/SMOKE_TEST_PROCESS.md`.
Unit tests use temporary files only. The smoke question test adds one interaction to `feedback.db`.
A test marked xfail is a known bug.
