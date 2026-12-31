"""Short Word report for one smoke test run (only when scripts/smoke/smoke_run.py gets --report).

Uses the run's results (meta) plus the screenshots in <run>/evidence.
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BLUE, GREEN, RED, AMBER = "1F4E79", "2E7D4F", "A32A2A", "B45309"


def table(doc, headers, rows, widths, status_col=None):
    t = doc.add_table(rows=0, cols=len(headers)); t.style = "Table Grid"; t.autofit = False
    for i, row in enumerate([headers] + rows):
        r = t.add_row()
        if i == 0:
            r._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for j, value in enumerate(row):
            c = r.cells[j]; c.width = Inches(widths[j])
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(value)); run.font.size = Pt(9)
            if i == 0:
                run.bold = True; run.font.color.rgb = RGBColor(255, 255, 255)
                shade = OxmlElement("w:shd"); shade.set(qn("w:val"), "clear"); shade.set(qn("w:fill"), BLUE)
                c._tc.get_or_add_tcPr().append(shade)
            elif j == status_col:
                run.bold = True
                run.font.color.rgb = RGBColor.from_string({"passed": GREEN, "failed": RED}.get(value, AMBER))
    return t


def read_evidence(evidence):
    expected, last_shot = {}, {}
    path = evidence / "steps.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["type"] == "test":
                expected[r["test"]] = r["expected"]
            else:
                last_shot[r["test"]] = r  # the last screen of each test (the failure screen if it failed)
    return expected, last_shot


def short(name):
    return name.replace("test_", "", 1).replace("_", " ")


def build(run_dir, meta, out_path):
    evidence = Path(run_dir) / "evidence"
    expected, shots = read_evidence(evidence)

    doc = Document()
    sec = doc.sections[0]
    for m in ("left", "right", "top", "bottom"):
        setattr(sec, f"{m}_margin", Inches(0.6))
    normal = doc.styles["Normal"]; normal.font.name = "Calibri"; normal.font.size = Pt(10)
    doc.styles["Heading 1"].font.color.rgb = RGBColor.from_string(BLUE)
    doc.core_properties.title = f"Smoke Test Report - {meta['feature']}"
    doc.core_properties.author = meta["user"]

    doc.add_heading(f"Smoke Test Report: {meta['feature']}", 1)
    p = doc.add_paragraph(); r = p.add_run(f"VERDICT: {meta['verdict']}"); r.bold = True; r.font.size = Pt(16)
    v = meta["verdict"]
    r.font.color.rgb = RGBColor.from_string(GREEN if v == "GO" else AMBER if "WAIVER" in v else RED)
    c, u = meta["counts"], meta["unit"]
    doc.add_paragraph(f"{meta['reason']}\nBranch {meta['branch']}, commit {meta['commit'][:8]}, "
                      f"tested by {meta['user']} on {meta['started'].replace('T', ' ')}.\n"
                      f"All tests: {c['passed']} passed, {c['failed']} failed, {c['xfailed']} known bugs, "
                      f"{c['skipped']} skipped (unit tests: {u['passed']} passed, {u['failed']} failed).")

    doc.add_heading("Browser tests", 1)
    table(doc, ["Test", "Expected", "Status", "Actual"],
          [[short(t["name"]), expected.get(t["name"], ""), t["status"],
            (t["message"].splitlines() or ["As expected"])[0][:220]] for t in meta["gui_tests"]]
          or [["-", "-", "skipped", "Did not run"]], [1.7, 2.6, 0.7, 2.2], status_col=2)

    unit_failures = [f for f in meta["failures"] if f["name"] not in {t["name"] for t in meta["gui_tests"]}]
    if unit_failures:
        doc.add_heading("Unit test failures", 1)
        table(doc, ["Test", "Message"], [[f["name"], f["message"][:300]] for f in unit_failures], [2.6, 4.6])

    doc.add_heading("Screens", 1)
    images = [s for s in shots.values() if (evidence / "screenshots" / s["file"]).exists()]
    if not images:
        doc.add_paragraph("No screenshots: the browser tests did not run.")
    else:
        grid = doc.add_table(rows=0, cols=2)
        for i in range(0, len(images), 2):
            row = grid.add_row()
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            for cell, s in zip(row.cells, images[i:i + 2]):
                p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(evidence / "screenshots" / s["file"]), width=Inches(3.4))
                cap = cell.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cap.add_run(f"{short(s['test'])}: {s['caption']}"); run.italic = True; run.font.size = Pt(8)

    doc.add_heading("Waiver and sign-off", 1)
    waiver = f"{meta['waiver']} (approved by {meta['approved_by']})" if meta.get("waiver") else "None"
    doc.add_paragraph(f"Waiver: {waiver}\nReviewer: ______________________    Date: ______________")
    doc.save(out_path)
