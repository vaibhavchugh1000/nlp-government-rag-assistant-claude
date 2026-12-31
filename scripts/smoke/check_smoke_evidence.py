"""Pre-merge gate: does this branch have a passing smoke result for its latest code commit?

Run by GitHub Actions on every pull request (.github/workflows/smoke-evidence.yml), and locally:
    python scripts/smoke/check_smoke_evidence.py --branch <branch> --base origin/main
Exit code 0 = OK, 1 = result missing, out of date or NO-GO. A Word report is not required.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke_common import REPORTS_DIR, feature_from_branch, git, last_code_commit, suggest  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--head", default="HEAD")
    a = ap.parse_args()

    changed = [f for f in git("diff", "--name-only", f"{a.base}...{a.head}").splitlines() if f]
    advice, why = suggest(changed)
    if advice == "SKIP":
        print(f"OK: no smoke test needed ({why}).")
        return 0

    commit = last_code_commit(a.head)
    feature = feature_from_branch(a.branch)
    runs = sorted(REPORTS_DIR.glob(f"*/{feature}/*/meta.json"))
    print(f"Branch {a.branch}, feature folder '{feature}', latest code commit {commit[:8]}")
    print(f"Smoke runs found for this feature: {len(runs)}")
    for path in reversed(runs):
        meta = json.loads(path.read_text(encoding="utf-8"))
        if meta.get("commit") != commit:
            continue
        if meta.get("dirty"):
            print(f"FAIL: {path.parent.name} was run with uncommitted changes. Commit, then rerun /smoke-test.")
            return 1
        if meta.get("verdict", "").startswith("GO"):
            print(f"OK: {meta['verdict']} in {path.parent.as_posix()}")
            return 0
        print(f"FAIL: latest run for this commit is {meta.get('verdict')} ({path.parent.as_posix()}).")
        return 1
    print("FAIL: no smoke test result for the latest code commit. Run /smoke-test (or "
          "python scripts/smoke/smoke_run.py) on this branch and commit the new result folder.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
