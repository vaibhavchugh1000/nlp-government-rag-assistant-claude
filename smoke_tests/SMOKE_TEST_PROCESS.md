# Smoke test process

This document is common to the whole team. Only the reports under `reports/` belong to a user and feature.

**Rule:** no feature branch is merged into main until the smoke test has been run on its latest
commit, with verdict GO (or GO WITH WAIVER), and the report is committed to the branch.
Documentation-only changes are exempt. A GitHub check on every pull request enforces this.

## Run

In Claude Code: `/smoke-test`. Or from the project folder:

```
python tools/smoke_run.py                       # feature name from the branch
python tools/smoke_run.py --feature "login fix"
python tools/smoke_run.py --waiver "reason" --approved-by "name"   # only if tests fail and the reviewer agrees
```

It starts the app, runs the unit tests and the GUI smoke tests with screenshots, stops the app,
restores `feedback.db`, and writes the report. Then commit the new folder.

## Layout

```
smoke_tests/
  SMOKE_TEST_PROCESS.md                          common: this process, the same for everyone
  reports/
    index.csv                                    common: one line per run
    <user>/<feature>/<YYYYMMDD_HHMMSS>/          one folder per run of a feature that user developed
      Smoke_Test_Report_<feature>_<YYYYMMDD_HHMMSS>.docx   the evidence, screenshots inside
      meta.json                                    verdict, commit, counts (read by the GitHub check)
      results_unit.xml, results_e2e.xml            raw pytest results
      evidence/, server.log                        not committed (screenshots are in the .docx)
```

## Verdicts

| Verdict | Meaning | May merge? |
|---|---|---|
| GO | All tests passed (known bugs marked xfail are allowed) | Yes |
| GO WITH WAIVER | Tests failed, and a reviewer approved a written reason | Yes |
| NO-GO | Tests failed, or the GUI tests did not run | No |
