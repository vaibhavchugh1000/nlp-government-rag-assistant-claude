# Project rules

## Smoke test before merging: ask first
- Process: `docs/testing/SMOKE_TEST_PROCESS.md`.
- Before opening or merging a pull request for a feature branch, run
  `python scripts/smoke/smoke_run.py --suggest`, then ask the user with AskUserQuestion, **also in auto mode**:
  Run + report / Run only / Skip, with the suggested choice first and its one-line reason.
  Never run the smoke test or create a report without that answer (or the user typing `/smoke-test`).
- Run via `/smoke-test` (`report` for the Word report), then commit the result folder to the branch.
- Merge only with GO, or GO WITH WAIVER where the user gave the reason and approver. If the user chose Skip
  although Run was suggested, say the GitHub check will show a red cross and let the user decide about merging.
- If code changes after a run, the result is out of date: ask again.

## Working rules
- Folders follow business areas (see README, Project Structure). Put new files in the matching folder.
  The architecture document and diagrams are in `docs/architecture/`, not the project root.
- Work on a branch, never commit directly to main; merge through a pull request.
- Never commit secrets (.env) or database files (*.db).
- Tests must not change real data: unit tests use temporary files; the smoke run backs up and
  restores feedback.db. Do not upload documents to the real index during tests.
- Architecture document: follow `/arch-doc`; update it when routes, data models, settings or decisions change.
