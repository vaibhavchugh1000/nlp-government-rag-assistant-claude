# Project structure

What each folder holds and where to put a new file. Folders follow business areas.
Many folders are placeholders: they contain only a `README.md` saying what belongs there.

## Top level

```text
├── app.py                 Web application entry point and routes
├── src/                   Application code
├── tests/                 Automated tests, one folder per type
├── evals/                 Quality evaluation of retrieval and answers (placeholder)
├── reports/               Results of test and evaluation runs
├── scripts/               Smoke test, index maintenance and manual check commands
├── docs/                  All documentation
├── config/                Settings per environment (placeholder)
├── deployment/            Containers, pipelines and infrastructure (placeholder)
├── notebooks/             Experiments (placeholder)
├── assets/                Images and templates (placeholder)
├── logs/                  Runtime logs (not committed)
├── archive/               Superseded code and notes, not part of the app
├── .github/               Pull request template and smoke-evidence check
├── .claude/               Claude Code skills and agents
├── CLAUDE.md              Project rules
├── requirements.txt       Packages the app needs
├── requirements-dev.txt   Packages for testing
├── pytest.ini             Test settings
└── .env.example           Template for .env
```

## `src/`

| Folder or file | Holds |
|---|---|
| `ingestion/` | Turning an uploaded document into chunks. `admin_pipeline.py` runs the steps |
| `ingestion/readers/` | PDF, DOCX and TXT loaders |
| `ingestion/digitization/` | Page classification, OCR and vision for scanned or complex pages |
| `ingestion/preparation/` | Cleaning, chunking and document IDs |
| `ingestion/verification/` | Source checking |
| `ingestion/catalogue/` | Listing the uploaded documents |
| `indexing/` | Embeddings and the Chroma vector store |
| `retrieval/` | Language detection and document search |
| `generation/` | Prompt building and the LLM call. `user_pipeline.py` answers a question |
| `feedback/` | Saved questions, answers, retrieved chunks and ratings |
| `api/pages/` | Login, admin and user pages |
| `config.py` | Meant for application settings; none have been moved there yet |

Placeholders: `agents/`, `auth/`, `common/`, `database/`, `guardrails/`, `memory/`, `models/`,
`monitoring/`, `prompts/`, `tools/`.

### How a request moves through the folders

```text
Upload    app.py → ingestion (readers → digitization → preparation) → indexing → vector_db/
Question  app.py → generation/user_pipeline → retrieval → indexing
                 → generation (prompt, LLM) → feedback → feedback.db
```

## `tests/`

There is one folder per test type. **Only `unit/` and `smoke/` contain tests today**; the others
(`integration/`, `system/`, `acceptance/`, `sanity/`, `regression/`, `e2e/`, `api/`,
`performance/load/`, `performance/stress/`, `security/`, `compatibility/`, `usability/`,
`accessibility/`) are placeholders. [tests/README.md](../../tests/README.md) says what each type checks.

| File | Purpose |
|---|---|
| `conftest.py` | Puts the project folder on the import path for every test |
| `fixtures/` | Shared sample data (empty so far) |
| `unit/ingestion/test_chunker.py` | Chunk length, overlap, IDs and metadata |
| `unit/ingestion/test_cleaner.py` | Whitespace clean-up, without changing the input |
| `unit/ingestion/test_ingestion_utils.py` | File hash and document ID |
| `unit/ingestion/test_page_classifier.py` | Which pages are text, scanned or complex |
| `unit/feedback/test_feedback_store.py` | Saving answers and ratings, using a temporary database |
| `smoke/test_gui_smoke.py` | Five browser checks: login page, wrong password, admin dashboard, user page, one question with sources |
| `smoke/conftest.py` | Screenshots for the smoke test report |

The smoke tests are browser end-to-end tests (marked `e2e`) even though they sit in `smoke/`.
`tests/e2e/` is for full user journeys.

### Running

```bash
pip install -r requirements-dev.txt     # once
pytest tests/unit                       # seconds, no server or API key
pytest -m e2e tests/smoke               # start the server first: python app.py
python scripts/smoke/smoke_run.py       # full pre-merge run with report
```

- A plain `pytest` also collects the smoke tests; they are skipped if the server is not running.
- The question test calls the real model and adds one row to `feedback.db`.
  `smoke_run.py` backs that file up and restores it; running `pytest` directly does not.
- Unit tests use temporary files only.

### Known bugs recorded as expected failures (`xfail`)

| ID | Bug |
|---|---|
| UT-02 | A text of exactly 1000 characters gives a second chunk that only repeats the last 150 |
| UT-06 | A blank page is classified as complex and sent to the paid vision model |
| UT-07 | The document ID depends on the full folder path, so moving the project changes every ID |

These are marked strict: once a bug is fixed its test fails, as a reminder to remove the mark.

## `scripts/`

| Folder | Holds |
|---|---|
| `smoke/` | Runs the smoke test, writes its report and checks the evidence |
| `index_maintenance/` | Inspect or remove records in the vector store |
| `manual_checks/` | Print-and-look scripts per area; not automated tests |
| `setup/`, `deployment/`, `data_maintenance/` | Placeholders |

Run them from the project root as modules, for example
`python -m scripts.index_maintenance.inspection.count_vectors`.

## `docs/` and `reports/`

[docs/README.md](../README.md) lists the documentation folders.
`reports/` has one folder per test type plus `evals/`; only `smoke/` has results, stored as
`smoke/<user>/<branch>/<date_time>/` and listed in `smoke/index.csv`.

`docs/architecture/Architecture_Overview.docx` and `docs/architecture/diagrams/` are generated by the
scripts in [build_tools](build_tools/README.md); do not edit them by hand.

## Local only, not committed

| Item | Holds |
|---|---|
| `.env` | API keys |
| `data/documents/` | Uploaded government documents |
| `vector_db/` | Chroma index |
| `feedback.db` | Questions, answers and ratings |
| `.venv/` | Python environment |

## Where to put a new file

| New file | Folder |
|---|---|
| Application code | the matching area in `src/` |
| Automated test | `tests/<type>/<area>/` |
| Test case or plan document | `docs/testing/` |
| One-off command | `scripts/` |
| Architecture document or decision | `docs/architecture/` |
| Code or notes no longer used | `archive/` |
