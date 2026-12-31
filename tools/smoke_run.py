"""Pre-merge smoke test run: tests + Word evidence report.

Usage (from the project folder, with the project's virtual environment):
    python tools/smoke_run.py
    python tools/smoke_run.py --feature "my feature"
    python tools/smoke_run.py --waiver "Gemini key has no billing yet" --approved-by "supervisor name"
    python tools/smoke_run.py --use-running-server      # do not start or stop the server

Steps:
 1. Refuses to run on main, or with uncommitted code changes (a report must match one commit).
 2. Backs up feedback.db.
 3. Starts the app (python app.py) and waits until it answers.
 4. Runs the unit tests, then the GUI smoke tests, with screenshots.
 5. Stops the app and restores feedback.db, so the run leaves no trace in real data.
 6. Writes smoke_tests/reports/<user>/<feature>/<run>/Smoke_Test_Report_<feature>_<run>.docx
    and adds a line to smoke_tests/reports/index.csv.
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
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smoke_common import PROJECT_ROOT, REPORTS_DIR, feature_from_branch, git, slug  # noqa: E402
import smoke_report  # noqa: E402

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


def run_pytest(args, junit, env):
    cmd = [PYTHON, "-m", "pytest", *args, f"--junitxml={junit}", "-p", "no:cacheprovider"]
    print("\n$ " + " ".join(cmd[1:]))
    return subprocess.run(cmd, cwd=PROJECT_ROOT, env=env).returncode


def scrub(path):
    """Remove this computer's name and folder paths from a results file before it is committed."""
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    text = re.sub(r'hostname="[^"]*"', 'hostname="local"', text)
    for folder, label in ((PROJECT_ROOT, "<project>"), (Path.home(), "<home>")):
        for variant in (str(folder), folder.as_posix(), str(folder).replace("\\", "\\\\")):
            text = re.sub(re.escape(variant), label, text, flags=re.IGNORECASE)
    path.write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature", help="feature name (default: taken from the branch name)")
    ap.add_argument("--user", help="tester name (default: git user.name)")
    ap.add_argument("--waiver", help="why the branch may merge although a test failed")
    ap.add_argument("--approved-by", help="who agreed to the waiver (required with --waiver)")
    ap.add_argument("--use-running-server", action="store_true", help="test the app already running")
    ap.add_argument("--allow-dirty", action="store_true", help="run with uncommitted changes (report is marked)")
    a = ap.parse_args()

    if a.waiver and not a.approved_by:
        fail("--waiver needs --approved-by")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch in ("main", "master", "HEAD"):
        fail("smoke tests are run on a feature branch, not on main")
    dirty = [l for l in git("status", "--porcelain").splitlines() if "smoke_tests/" not in l]
    if dirty and not a.allow_dirty:
        fail("uncommitted changes:\n  " + "\n  ".join(dirty) + "\nCommit them first, so the report matches one commit.")

    user = slug(a.user or git("config", "user.name") or os.environ.get("USERNAME", "unknown"))
    feature = slug(a.feature) if a.feature else feature_from_branch(branch)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = REPORTS_DIR / user / feature / stamp
    evidence = run_dir / "evidence"
    evidence.mkdir(parents=True)
    commit = git("rev-parse", "HEAD")
    print(f"Smoke test: user={user} feature={feature} branch={branch} commit={commit[:8]}\nFolder: {run_dir}")

    db = PROJECT_ROOT / "feedback.db"
    backup = run_dir / "feedback_backup.db"
    if db.exists():
        shutil.copy2(db, backup)

    env = dict(os.environ, SMOKE_EVIDENCE_DIR=str(evidence), APP_URL=APP_URL)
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
        run_pytest(["tests/unit"], run_dir / "results_unit.xml", env)
        run_pytest(["-m", "e2e", "tests/e2e"], run_dir / "results_e2e.xml", env)
    finally:
        if proc:
            stop_server(proc, log)
        if backup.exists():
            shutil.copy2(backup, db)
            backup.unlink()
            print("feedback.db restored to its state before the run")
    finished = datetime.now()
    for name in ("results_unit.xml", "results_e2e.xml"):
        scrub(run_dir / name)

    meta = {"run_id": stamp, "user": user, "feature": feature, "branch": branch, "commit": commit,
            "dirty": bool(dirty), "started": started.isoformat(timespec="seconds"),
            "finished": finished.isoformat(timespec="seconds"),
            "waiver": a.waiver, "approved_by": a.approved_by}
    report_name = f"Smoke_Test_Report_{feature}_{stamp}.docx"
    result = smoke_report.build(run_dir, meta, run_dir / report_name)
    meta.update(result)
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    index = REPORTS_DIR / "index.csv"
    new = not index.exists()
    with open(index, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run_id", "date", "user", "feature", "branch", "commit", "verdict",
                        "passed", "failed", "xfailed", "skipped", "report"])
        c = result["counts"]
        w.writerow([stamp, started.date().isoformat(), user, feature, branch, commit[:8], result["verdict"],
                    c["passed"], c["failed"], c["xfailed"], c["skipped"],
                    (run_dir / report_name).relative_to(PROJECT_ROOT).as_posix()])

    c = result["counts"]
    print(f"\nVERDICT: {result['verdict']}  (passed {c['passed']}, failed {c['failed']}, "
          f"known bugs {c['xfailed']}, skipped {c['skipped']})")
    print(f"Report: {(run_dir / report_name).relative_to(PROJECT_ROOT)}")
    sys.exit(0 if result["verdict"].startswith("GO") else 1)


if __name__ == "__main__":
    main()
