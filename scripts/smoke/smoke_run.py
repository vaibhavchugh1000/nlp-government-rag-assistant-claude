"""Pre-merge smoke test. See docs/testing/SMOKE_TEST_PROCESS.md.

    python scripts/smoke/smoke_run.py              # run, save the result (meta.json); no Word report
    python scripts/smoke/smoke_run.py --report     # also write the short Word report with screenshots
    python scripts/smoke/smoke_run.py --suggest    # only say Run or Skip for this branch's changes
    python scripts/smoke/smoke_run.py --waiver "reason" --approved-by "name"

Refuses to run on main or with uncommitted code. Backs up feedback.db, starts the app, runs the
unit and browser tests, stops the app and restores feedback.db. Prints a few lines only; the
pytest detail is in pytest.log in the run folder.
Exit code 0 = GO (or GO with waiver), 1 = NO-GO, 2 = could not run.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke_common import PROJECT_ROOT, REPORTS_DIR, feature_from_branch, git, slug, suggest  # noqa: E402

APP_URL = "http://127.0.0.1:5000"
PYTHON = sys.executable


def fail(message):
    print(f"\nSMOKE TEST NOT RUN: {message}")
    sys.exit(2)


def server_up():
    try:
        urllib.request.urlopen(APP_URL, timeout=3)
        return True
    except OSError:
        return False


def start_server(log_path):
    log = open(log_path, "w", encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.Popen([PYTHON, "-X", "utf8", "app.py"], cwd=PROJECT_ROOT, stdout=log,
                            stderr=subprocess.STDOUT, env=env,
                            creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    for _ in range(90):  # up to about 3 minutes; the first start loads the embedding model
        if server_up():
            return proc, log
        if proc.poll() is not None:
            break
        time.sleep(2)
    stop_server(proc, log)
    fail(f"the app did not start; see {log_path}")


def stop_server(proc, log):
    if os.name == "nt":  # Flask debug mode runs a child process; stop the whole tree
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
        proc.terminate()
    try:
        proc.wait(timeout=20)
    except subprocess.TimeoutExpired:
        proc.kill()
    log.close()
    for _ in range(10):
        if not server_up():
            return
        time.sleep(1)


def run_pytest(args, junit, env, log_path):
    cmd = [PYTHON, "-m", "pytest", *args, f"--junitxml={junit}", "-p", "no:cacheprovider", "-q", "--tb=short"]
    with open(log_path, "a", encoding="utf-8") as log:
        subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)


def scrub(text):
    """Remove this computer's folder paths from text that will be committed."""
    for folder, label in ((PROJECT_ROOT, "<project>"), (Path.home(), "<home>")):
        for variant in (str(folder), folder.as_posix()):
            text = re.sub(re.escape(variant), label, text, flags=re.IGNORECASE)
    return text


def read_junit(path):
    """Test results from pytest's XML file; the file is deleted afterwards."""
    if not path.exists():
        return []
    cases = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        status, message = "passed", ""
        for child in tc:
            if child.tag in ("failure", "error"):
                status, message = "failed", child.get("message") or ""
            elif child.tag == "skipped":
                status = "xfailed" if "xfail" in child.get("type", "") else "skipped"
                message = child.get("message") or ""
        cases.append({"name": tc.get("name"), "status": status, "message": scrub(message)[:600]})
    path.unlink()
    return cases


def count(cases):
    return {k: sum(c["status"] == k for c in cases) for k in ("passed", "failed", "xfailed", "skipped")}


def judge(unit, e2e, waiver):
    ran = all(any(c["status"] in ("passed", "failed") for c in suite) for suite in (unit, e2e))
    failed = count(unit + e2e)["failed"]
    if ran and not failed:
        return "GO", "All smoke tests passed."
    if ran and waiver:
        return "GO WITH WAIVER", "Tests failed; merging allowed only by the recorded waiver."
    if not ran:
        return "NO-GO", "The unit or browser tests did not run; see pytest.log."
    return "NO-GO", f"{failed} test(s) failed."


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", action="store_true", help="also write the Word report with screenshots")
    ap.add_argument("--suggest", action="store_true", help="say Run or Skip for this branch, run nothing")
    ap.add_argument("--feature", help="feature name (default: taken from the branch name)")
    ap.add_argument("--user", help="tester name (default: git user.name)")
    ap.add_argument("--waiver", help="why the branch may merge although a test failed")
    ap.add_argument("--approved-by", help="who agreed to the waiver (required with --waiver)")
    ap.add_argument("--use-running-server", action="store_true", help="test the app already running")
    ap.add_argument("--allow-dirty", action="store_true", help="run with uncommitted changes (report is marked)")
    a = ap.parse_args()

    if a.suggest:
        base = "origin/main" if git("branch", "-r", "--list", "origin/main") else "main"
        advice, why = suggest(git("diff", "--name-only", f"{base}...HEAD").splitlines())
        print(f"SUGGEST {advice}: {why}")
        return
    if a.waiver and not a.approved_by:
        fail("--waiver needs --approved-by")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "master", "HEAD"):
        fail("smoke tests are run on a feature branch, not on main")
    dirty = [l for l in git("status", "--porcelain").splitlines() if "reports/" not in l]
    if dirty and not a.allow_dirty:
        fail("uncommitted changes:\n  " + "\n  ".join(dirty) + "\nCommit them first, so the report matches one commit.")

    user = slug(a.user or git("config", "user.name") or os.environ.get("USERNAME", "unknown"))
    feature = slug(a.feature) if a.feature else feature_from_branch(branch)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = REPORTS_DIR / user / feature / stamp
    evidence = run_dir / "evidence"
    run_dir.mkdir(parents=True)
    commit = git("rev-parse", "HEAD")
    db = PROJECT_ROOT / "feedback.db"
    backup = run_dir / "feedback_backup.db"
    if db.exists():
        shutil.copy2(db, backup)

    env = dict(os.environ, APP_URL=APP_URL)
    env.pop("SMOKE_EVIDENCE_DIR", None)
    if a.report:  # screenshots are only needed for the Word report
        env["SMOKE_EVIDENCE_DIR"] = str(evidence)
    proc = log = None
    started = datetime.now()
    try:
        if a.use_running_server:
            if not server_up():
                fail(f"no server at {APP_URL}")
        else:
            if server_up():
                fail(f"something is already running at {APP_URL}; stop it or use --use-running-server")
            proc, log = start_server(run_dir / "server.log")
        run_pytest(["tests/unit"], run_dir / "results_unit.xml", env, run_dir / "pytest.log")
        run_pytest(["-m", "e2e", "tests/smoke"], run_dir / "results_e2e.xml", env, run_dir / "pytest.log")
    finally:
        if proc:
            stop_server(proc, log)
        if backup.exists():
            shutil.copy2(backup, db)
            backup.unlink()
    unit = read_junit(run_dir / "results_unit.xml")
    e2e = read_junit(run_dir / "results_e2e.xml")
    verdict, reason = judge(unit, e2e, a.waiver)
    total = count(unit + e2e)
    meta = {"run_id": stamp, "user": user, "feature": feature, "branch": branch, "commit": commit,
            "dirty": bool(dirty), "started": started.isoformat(timespec="seconds"),
            "verdict": verdict, "reason": reason, "counts": total, "unit": count(unit), "gui_tests": e2e,
            "failures": [c for c in unit + e2e if c["status"] == "failed"],
            "waiver": a.waiver, "approved_by": a.approved_by, "report": None}

    if a.report:
        import smoke_report  # needs python-docx only when a report is asked for
        meta["report"] = f"Smoke_Test_Report_{feature}_{stamp}.docx"
        smoke_report.build(run_dir, meta, run_dir / meta["report"])
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    index = REPORTS_DIR / "index.csv"
    new = not index.exists()
    saved = run_dir / (meta["report"] or "meta.json")
    with open(index, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_id", "date", "user", "feature", "branch", "commit", "verdict",
                        "passed", "failed", "xfailed", "skipped", "report"])
        w.writerow([stamp, started.date().isoformat(), user, feature, branch, commit[:8], verdict,
                    total["passed"], total["failed"], total["xfailed"], total["skipped"],
                    saved.relative_to(PROJECT_ROOT).as_posix() if meta["report"] else ""])

    print(f"VERDICT: {verdict}  passed {total['passed']}, failed {total['failed']}, "
          f"known bugs {total['xfailed']}, skipped {total['skipped']}")
    for c in meta["failures"]:
        print(f"  FAIL {c['name']}: {(c['message'].splitlines() or [''])[0][:160]}")
    print(f"Saved: {saved.relative_to(PROJECT_ROOT).as_posix()}")
    sys.exit(0 if verdict.startswith("GO") else 1)


if __name__ == "__main__":
    main()
