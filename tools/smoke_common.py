"""Shared helpers for the pre-merge smoke test (see test_management/smoke_test/SMOKE_TEST_PROCESS.md).

Used by tools/smoke_run.py (runs the tests) and tools/check_smoke_evidence.py (the GitHub check),
so both always give the same Run / Skip answer.
"""
import re
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SMOKE_DIR = PROJECT_ROOT / "test_management" / "smoke_test"   # common: the process document
REPORTS_DIR = SMOKE_DIR / "reports"                           # per user and feature: results

# Changes touching only these paths cannot affect the running app.
SKIP_PATTERNS = (r"\.md$", r"\.docx$", r"^architecture_diagrams/", r"^architecture_tools/",
                 r"^project_documents/", r"^test_management/", r"^\.github/", r"^\.claude/", r"^\.gitignore$")
# Upload and extraction code: the browser tests upload nothing, so they do not exercise it.
INGESTION = {"admin_pipeline.py", "pdf_loader.py", "docx_loader.py", "txt_loader.py", "ocr_processor.py",
             "vision_processor.py", "page_classifier.py", "cleaner.py", "chunker.py", "ingestion_utils.py",
             "embedding_model.py", "vector_store.py"}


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


def suggest(changed_files):
    """('RUN' or 'SKIP', reason) from the names of the changed files."""
    needs = [f for f in changed_files if not any(re.search(p, f) for p in SKIP_PATTERNS)]
    if not needs:
        return "SKIP", "only documents or project settings changed" if changed_files else "nothing changed"
    reason = f"{len(needs)} file(s) that can affect the app changed, e.g. {needs[0]}"
    ingestion = [f for f in needs if f in INGESTION]
    if ingestion:
        reason += (f". NOTE: {', '.join(ingestion)} is upload/extraction code; the browser tests upload "
                   "nothing, so check it manually too")
    return "RUN", reason


def last_code_commit(ref="HEAD"):
    """Newest commit that changed anything outside test_management/ (the commit a run must cover)."""
    return git("log", "-1", "--format=%H", ref, "--", ".", ":(exclude)test_management")
