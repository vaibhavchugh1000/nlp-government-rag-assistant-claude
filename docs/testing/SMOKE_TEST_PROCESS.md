# Smoke test process

Common to the whole team. Only the results under `reports/smoke/` belong to a user and feature.
Scripts are in `scripts/smoke/`, the browser tests in `tests/smoke/`.

## What a smoke test is

A short check, run before merging, that the application's main paths work at all. It is not full testing.

## What it runs

| Script | Checks |
|---|---|
| `tests/unit/` | Single functions: chunker, cleaner, page classifier, document IDs, feedback rules |
| `tests/smoke/test_gui_smoke.py` | In a browser: sign-in page loads; wrong password is refused; admin dashboard lists documents; user page opens; a question gets an answer with sources |

**Not covered:** uploading documents (OCR, extraction, indexing) and the feedback buttons. Check those by hand when you change them.

## When it runs: ask first

Running costs tokens when Claude does it, so nothing runs without a yes.
Before a merge, Claude suggests **Run** or **Skip** from the changed files, then asks: *Run + report / Run only / Skip*, also in auto mode.

| Changed | Suggestion |
|---|---|
| App code, `src/`, `requirements.txt`, `tests/`, smoke scripts, anything not recognised | Run |
| Upload or extraction code | Run, and also check by hand |
| Only documents and project settings (`.md`, `.docx`, `docs/`, `archive/`, `reports/`, `.github/`, `.claude/`, `.gitignore`) | Skip |

## How to run

| You want | Do this |
|---|---|
| No tokens at all | `python scripts/smoke/smoke_run.py` in your own terminal (add `--report` for the Word report) |
| Claude runs it, no report | `/smoke-test` |
| Claude runs it with the report | `/smoke-test report` |

Needs `pip install -r requirements-dev.txt` once, Microsoft Edge, and the app's `.env`. Commit your code first.
The script starts and stops the app itself and restores `feedback.db` afterwards.

## Verdicts

| Verdict | Meaning | May merge? |
|---|---|---|
| GO | All passed (known bugs marked xfail are allowed) | Yes |
| GO WITH WAIVER | A test failed and a reviewer approved a written reason (`--waiver`, `--approved-by`) | Yes |
| NO-GO | A test failed, or a suite did not run | No |

## Where results go

```
reports/smoke/
  index.csv                               one line per run
  <user>/<feature>/<YYYYMMDD_HHMMSS>/
    meta.json                             always: verdict, counts, commit, failures
    Smoke_Test_Report_<feature>_<run>.docx    only when asked
```

Commit the run folder and `index.csv` to the feature branch. The GitHub check "Smoke test evidence" passes when the
latest code commit has a GO result, or when only documents and settings changed. A skipped run that was needed shows a
red cross; it does not block the Merge button.
