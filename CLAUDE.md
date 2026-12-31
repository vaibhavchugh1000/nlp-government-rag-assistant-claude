# Project rules

## Pre-merge smoke test (mandatory)
- The process is common to everyone: `smoke_tests/SMOKE_TEST_PROCESS.md`. Only reports are per user and feature.
- Before opening or merging a pull request for a feature branch, run `/smoke-test`
  (it calls `python tools/smoke_run.py`) on the branch's latest commit, and commit the
  resulting `smoke_tests/reports/<user>/<feature>/<run>/` folder to the branch.
- Merge only with verdict GO, or GO WITH WAIVER where the user has explicitly approved the
  waiver text and approver. Never invent a waiver or approve one on the user's behalf.
- If code changes after a run, run it again. Documentation-only changes (`docs/...` branches,
  or only .md/.docx files) are exempt.
- The GitHub check "Smoke test evidence" enforces this on every pull request.

## Working rules
- Work on a branch, never commit directly to main; merge through a pull request.
- Never commit secrets (.env) or database files (*.db).
- Tests must not change real data: unit tests use temporary files; the smoke run backs up and
  restores feedback.db. Do not upload documents to the real index during tests.
- Architecture document: follow `/arch-doc`; update it when routes, data models, settings or decisions change.
