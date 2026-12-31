---
name: smoke-test
description: Run the pre-merge smoke test now on the current feature branch and save the result (no Word report unless "report" is given). Use only when the user types /smoke-test or has answered yes to running it; never start it on your own.
argument-hint: "[report] [feature name]"
---

<!--
  /smoke-test            run now, save the result, no report
  /smoke-test report     run now and write the short Word report
  The process is in docs/testing/SMOKE_TEST_PROCESS.md (no need to read it to run this).
-->

Arguments: $ARGUMENTS

1. Run from the project folder, with a long timeout:
   `.venv/Scripts/python.exe scripts/smoke/smoke_run.py`
   Add `--report` only if the arguments contain "report" or the user chose the report. Any other words are the feature name: `--feature "<name>"`.
2. If it says it could not run (on main, or uncommitted code), say so and ask what to do. Do not use `--allow-dirty` unless asked.
3. Reply with the verdict line, the cause of each failure in plain words, and the saved path. Keep it short.
   To save tokens, do not read pytest.log or server.log or open screenshots unless a failure cannot be explained from the output, or the user asks.
4. Add `--waiver`/`--approved-by` only with a reason and approver the user gave. Never invent one.
5. Ask before committing the result folder, unless the user already asked to prepare the merge. Commit only the new run folder and `reports/smoke/index.csv`: `test(smoke): <feature> <verdict> <run id>`.
