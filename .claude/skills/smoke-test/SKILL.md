---
name: smoke-test
description: Run the mandatory pre-merge smoke test on the current feature branch - starts the app, runs unit and GUI smoke tests with screenshots, restores feedback.db, and writes a Word evidence report under smoke_tests/reports/<user>/<feature>/. Use before opening or merging any feature pull request.
argument-hint: "[feature name] [--waiver \"reason\" --approved-by \"name\"]"
---

<!--
  /smoke-test                 -> run on the current branch, feature name taken from the branch
  /smoke-test login fix       -> run with an explicit feature name
  The rule itself is in CLAUDE.md and smoke_tests/SMOKE_TEST_PROCESS.md. This file tells Claude how to run it.
-->

# Pre-merge smoke test

Arguments from the user: $ARGUMENTS

<!-- 1. Preconditions: one report must match one commit on a feature branch. -->
1. Check the current branch. If it is `main`, stop and say smoke tests run on feature branches.
2. Check `git status`. If code changes are uncommitted, ask the user whether to commit them first. Do not run with `--allow-dirty` unless the user asks.
3. Make sure nothing else is serving port 5000 (for example a server Claude started earlier); stop only servers Claude started.

<!-- 2. Run: the script does all the work and returns 0 = GO, 1 = NO-GO, 2 = could not run. -->
4. Run from the project folder with the project environment:
   `.venv/Scripts/python.exe tools/smoke_run.py` plus `--feature "<name>"` if the user gave a feature name.
   It can take a few minutes (model loading, Gemini calls). Use a long timeout.
   Add `--waiver "<reason>" --approved-by "<name>"` only when the user has given both in this conversation. Never make up or approve a waiver yourself.

<!-- 3. Check the evidence by eye before reporting. -->
5. Open two or three screenshots from the run's `evidence/screenshots/` folder (including any `failure` screenshot) and confirm they show what the report claims.

<!-- 4. Report and hand over. -->
6. Tell the user: verdict, counts (passed, failed, known bugs, skipped), the cause of any failure in plain words, and the report path.
7. Ask before committing. Commit only the new `smoke_tests/reports/...` run folder and `smoke_tests/reports/index.csv`, with the message `test(smoke): <feature> <verdict> <run id>`.
8. NO-GO: do not open or merge a pull request. Offer to fix the cause, or explain the waiver option.
