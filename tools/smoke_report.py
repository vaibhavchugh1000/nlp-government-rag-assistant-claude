"""Builds the Word smoke test report from one run folder.

Called by tools/smoke_run.py. Reads results_unit.xml, results_e2e.xml (pytest JUnit output),
evidence/steps.jsonl, evidence/screenshots/*.png, evidence/browser.json and server.log.
Can also be run alone to rebuild a report:  python tools/smoke_report.py <run folder>
"""
import json
import platform
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BLUE, GREEN, RED, AMBER = "1F4E79", "2E7D4F", "A32A2A", "B45309"


# ---------------------------------------------------------------- reading results
def read_junit(path):
    """List of dicts: name, status (passed/failed/xfailed/skipped), message, time."""
    if not Path(path).exists():
        return []
    cases = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        status, message = "passed", ""
        for child in tc:
            if child.tag in ("failure", "error"):
                status, message = "failed", child.get("message") or ""
            elif child.tag == "skipped":
                kind = child.get("type", "")
                status = "xfailed" if "xfail" in kind else "skipped"
                message = child.get("message") or ""
        cases.append({"name": tc.get("name"), "file": (tc.get("classname") or "").split(".")[-1],
                      "status": status, "message": message, "time": float(tc.get("time") or 0)})
    return cases


def read_steps(evidence):
    tests, steps = {}, []
    path = evidence / "steps.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["type"] == "test":
                tests[r["test"]] = r["expected"]
            else:
                steps.append(r)
    return tests, steps


def environment(run_dir, evidence):
    def grep(file, pattern):
        try:
            m = re.search(pattern, (PROJECT_ROOT / file).read_text(encoding="utf-8"))
            return m.group(1) if m else "unknown"
        except OSError:
            return "unknown"
    browser = "not started"
    if (evidence / "browser.json").exists():
        browser = json.loads((evidence / "browser.json").read_text())["browser"]
    docs = PROJECT_ROOT / "data" / "documents"
    return [
        ("Operating system", f"{platform.system()} {platform.release()} ({platform.version()})"),
        ("Python", platform.python_version()),
        ("Browser", browser),
        ("Answer model", grep("llm_engine.py", r'model="([^"]+)"')),
        ("Vision model", grep("vision_processor.py", r'MODEL_NAME = "([^"]+)"')),
        ("Documents in data/documents", str(len([p for p in docs.iterdir() if p.is_file()])) if docs.exists() else "folder missing"),
        ("Application URL", "http://127.0.0.1:5000"),
    ]


def server_errors(run_dir, limit=25):
    log = run_dir / "server.log"
    if not log.exists():
        return []
    keep = [l.rstrip() for l in log.read_text(encoding="utf-8", errors="replace").splitlines()
            if re.search(r"(Error|Exception|Traceback|\" [45]\d\d )", l)]
    return keep[-limit:]


# ---------------------------------------------------------------- Word helpers
def shade(cell, color):
    e = OxmlElement("w:shd"); e.set(qn("w:val"), "clear"); e.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(e)


def table(doc, headers, rows, widths, status_col=None):
    t = doc.add_table(rows=0, cols=len(headers)); t.style = "Table Grid"; t.autofit = False
    for i, row in enumerate([headers] + rows):
        r = t.add_row()
        if i == 0:
            r._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for j, value in enumerate(row):
            c = r.cells[j]; c.width = Inches(widths[j])
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(value)); run.font.size = Pt(9)
            if i == 0:
                run.bold = True; run.font.color.rgb = RGBColor(255, 255, 255); shade(c, BLUE)
            elif j == status_col:
                run.bold = True
                color = {"passed": GREEN, "failed": RED, "xfailed": AMBER}.get(value, "5B6472")
                run.font.color.rgb = RGBColor.from_string(color)
    doc.add_paragraph()
    return t


def field(paragraph, code):
    r = paragraph.add_run()
    for kind, text in (("begin", None), ("instr", code), ("separate", None), ("end", None)):
        if kind == "instr":
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = text
        else:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind)
        r._r.append(e)


# ---------------------------------------------------------------- report
def build(run_dir, meta, out_path):
    run_dir, evidence = Path(run_dir), Path(run_dir) / "evidence"
    unit, e2e = read_junit(run_dir / "results_unit.xml"), read_junit(run_dir / "results_e2e.xml")
    expected, steps = read_steps(evidence)
    every = unit + e2e
    counts = {k: sum(c["status"] == k for c in every) for k in ("passed", "failed", "xfailed", "skipped")}
    e2e_ran = any(c["status"] in ("passed", "failed") for c in e2e)

    if counts["failed"] == 0 and e2e_ran:
        verdict = "GO"
    elif meta.get("waiver") and e2e_ran:
        verdict = "GO WITH WAIVER"
    else:
        verdict = "NO-GO"
    reason = ("All smoke tests passed." if verdict == "GO" else
              "Tests failed; merging allowed only by the waiver below." if verdict == "GO WITH WAIVER" else
              "The GUI smoke tests did not run." if not e2e_ran else
              f"{counts['failed']} test(s) failed. Fix them, or rerun with a waiver approved by the reviewer.")

    doc = Document()
    sec = doc.sections[0]
    for m in ("left", "right", "top", "bottom"):
        setattr(sec, f"{m}_margin", Inches(0.8))
    normal = doc.styles["Normal"]; normal.font.name = "Calibri"; normal.font.size = Pt(10.5)
    for k in (1, 2):
        doc.styles[f"Heading {k}"].font.color.rgb = RGBColor.from_string(BLUE)
    foot = sec.footer.paragraphs[0]; foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    foot.add_run(f"Smoke Test Report  |  {meta['feature']}  |  Page "); field(foot, "PAGE")
    foot.add_run(" of "); field(foot, "NUMPAGES")
    doc.core_properties.title = f"Smoke Test Report - {meta['feature']}"; doc.core_properties.author = meta["user"]

    doc.add_heading("Smoke Test Report", 0)
    p = doc.add_paragraph(); r = p.add_run(f"VERDICT: {verdict}"); r.bold = True; r.font.size = Pt(20)
    r.font.color.rgb = RGBColor.from_string(GREEN if verdict == "GO" else AMBER if "WAIVER" in verdict else RED)
    doc.add_paragraph(reason)
    table(doc, ["Item", "Value"], [
        ["Feature", meta["feature"]], ["Branch", meta["branch"]],
        ["Commit", meta["commit"] + ("  (with uncommitted changes)" if meta.get("dirty") else "")],
        ["Tested by", meta["user"]], ["Started", meta["started"]], ["Finished", meta["finished"]],
        ["Run ID", meta["run_id"]]], [1.8, 5.0])

    doc.add_heading("1. Summary", 1)
    table(doc, ["Suite", "Passed", "Failed", "Known bugs (xfail)", "Skipped"], [
        [name] + [sum(c["status"] == k for c in cases) for k in ("passed", "failed", "xfailed", "skipped")]
        for name, cases in (("Unit tests", unit), ("GUI smoke tests", e2e))], [2.0, 1.1, 1.1, 1.5, 1.1])
    doc.add_paragraph("Rule: a feature branch may be merged only with verdict GO, or GO WITH WAIVER "
                      "approved by the reviewer. Known bugs (xfail) do not block merging.")

    doc.add_heading("2. Environment", 1)
    table(doc, ["Item", "Value"], [list(x) for x in environment(run_dir, evidence)], [2.2, 4.6])

    doc.add_heading("3. GUI smoke test cases", 1)
    rows = []
    for c in e2e:
        shots = ", ".join(str(i + 1) for i, s in enumerate(steps) if s["test"] == c["name"])
        rows.append([c["name"].replace("test_", "", 1), expected.get(c["name"], ""), c["status"],
                     c["message"][:300] or "As expected", shots or "-"])
    table(doc, ["Test", "Expected result", "Status", "Actual result", "Screenshots"], rows or [["-", "Not run", "skipped", "", ""]],
          [1.5, 2.2, 0.7, 1.8, 0.7], status_col=2)

    doc.add_heading("4. Unit tests", 1)
    table(doc, ["Test", "File", "Status", "Note"],
          [[c["name"], c["file"], c["status"], c["message"][:200]] for c in unit] or [["-", "-", "skipped", "Not run"]],
          [2.6, 1.4, 0.7, 2.1], status_col=2)

    known = [c for c in every if c["status"] == "xfailed"]
    if known:
        doc.add_heading("5. Known bugs (expected failures)", 1)
        doc.add_paragraph("These tests describe correct behaviour that the code does not have yet. "
                          "They are listed in section 10.5 of Architecture_Overview.docx.")
        table(doc, ["Test", "Reason"], [[c["name"], c["message"]] for c in known], [2.6, 4.2])

    failed = [c for c in every if c["status"] == "failed"]
    if failed:
        doc.add_heading("6. Failures", 1)
        for c in failed:
            doc.add_paragraph(c["name"], style="List Bullet").runs[0].bold = True
            doc.add_paragraph(c["message"][:1500])
        errors = server_errors(run_dir)
        if errors:
            doc.add_paragraph("Server log, error lines:").runs[0].bold = True
            p = doc.add_paragraph(); r = p.add_run("\n".join(errors)[:6000]); r.font.name = "Consolas"; r.font.size = Pt(7.5)

    doc.add_heading("7. Screenshots", 1)
    if not steps:
        doc.add_paragraph("No screenshots: the GUI smoke tests did not run.")
    for i, s in enumerate(steps, 1):
        img = evidence / "screenshots" / s["file"]
        if not img.exists():
            continue
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(img), width=Inches(5.6))
        cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"Screenshot {i}. {s['test'].replace('test_', '', 1)}: {s['caption']}")
        r.italic = True; r.font.size = Pt(9)

    doc.add_heading("8. Waiver and sign-off", 1)
    table(doc, ["Item", "Value"], [
        ["Waiver reason", meta.get("waiver") or "None"], ["Waiver approved by", meta.get("approved_by") or "-"],
        ["Tester", meta["user"]], ["Reviewer", ""], ["Date", ""]], [2.2, 4.6])

    doc.save(out_path)
    return {"verdict": verdict, "counts": counts, "report": Path(out_path).name}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    m = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    print(build(folder, m, folder / f"Smoke_Test_Report_{m['feature']}_{m['run_id']}.docx"))
