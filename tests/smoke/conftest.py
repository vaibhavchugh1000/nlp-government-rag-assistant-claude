"""Evidence capture for the GUI smoke tests.

When the environment variable SMOKE_EVIDENCE_DIR is set (scripts/smoke/smoke_run.py sets it),
every test can call snap("step name", "caption") to save a screenshot, and a screenshot
is taken automatically when a test fails. Steps are listed in steps.jsonl for the report.
Without SMOKE_EVIDENCE_DIR, snap() does nothing, so the tests also run on their own.
"""
import json
import os
from pathlib import Path

import pytest

EVIDENCE_DIR = os.environ.get("SMOKE_EVIDENCE_DIR")


def _log(record):
    if EVIDENCE_DIR:
        with open(Path(EVIDENCE_DIR) / "steps.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keep each phase's result on the test item, so fixtures can see if the test failed."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


_counter = {"n": 0}


@pytest.fixture
def snap(request):
    """snap(page, step, caption): save a full-page screenshot as evidence."""
    test = request.node.name
    doc = " ".join((request.function.__doc__ or "").split())
    _log({"type": "test", "test": test, "expected": doc})

    def take(page, step, caption):
        if not EVIDENCE_DIR:
            return
        _counter["n"] += 1
        shots = Path(EVIDENCE_DIR) / "screenshots"
        shots.mkdir(parents=True, exist_ok=True)
        name = f"{_counter['n']:02d}_{test}_{step}.png"
        page.screenshot(path=str(shots / name), full_page=True)
        _log({"type": "step", "test": test, "step": step, "caption": caption, "file": name})

    yield take
    # Automatic screenshot of the failing screen.
    page = request.node.funcargs.get("page")
    rep = getattr(request.node, "rep_call", None)
    if page is not None and rep is not None and rep.failed:
        try:
            take(page, "failure", "Screen at the moment the test failed")
        except Exception:
            pass

