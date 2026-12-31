"""Shared helpers for the pre-merge smoke test process.

Used by tools/smoke_run.py (runs the tests and writes the report) and
tools/check_smoke_evidence.py (the GitHub check that blocks merging without a report).
"""
import re
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SMOKE_DIR = PROJECT_ROOT / "smoke_tests"          # common: the process document
REPORTS_DIR = SMOKE_DIR / "reports"               # per user and feature: the evidence

# Branches with these prefixes, or changes touching only these paths, need no smoke run.
DOC_BRANCH_PREFIXES = ("docs/",)
DOC_PATH_PATTERNS = (r"\.md$", r"\.docx$", r"^architecture_diagrams/", r"^architecture_tools/", r"^smoke_tests/")


def git(*args, cwd=PROJECT_ROOT):
    """Run a git command and return its output without surrounding whitespace."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout.strip()


def slug(text):
    """Lower-case name with underscores only, safe for folder and file names."""
    value = re.sub(r"[^0-9A-Za-z]+", "_", text).strip("_").lower()
    return value or "unnamed"


def feature_from_branch(branch):
    """test/basic-test-suite -> basic_test_suite (the part after the last slash)."""
    return slug(branch.rsplit("/", 1)[-1])


def is_doc_only(branch, changed_files):
    if branch.startswith(DOC_BRANCH_PREFIXES):
        return True
    return bool(changed_files) and all(
        any(re.search(p, f) for p in DOC_PATH_PATTERNS) for f in changed_files)


def last_code_commit(ref="HEAD"):
    """Newest commit that changed anything outside smoke_tests/ (the commit a run must cover)."""
    return git("log", "-1", "--format=%H", ref, "--", ".", ":(exclude)smoke_tests")
