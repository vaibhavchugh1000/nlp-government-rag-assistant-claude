# Architecture document tools

Scripts that produce `Architecture_Overview.docx` and `architecture_diagrams/`.
Regenerate the document and diagrams with these scripts; do not edit them by hand (see the document's version control rules).

## Rebuild

Run from this folder with the project's virtual environment:

```
..\.venv\Scripts\python.exe figs4.py ..\architecture_diagrams
..\.venv\Scripts\python.exe arc2.py ..\architecture_diagrams ..\Architecture_Overview.docx
powershell -ExecutionPolicy Bypass -File pdf.ps1 "<full path>\Architecture_Overview.docx" "<full path>\Architecture_Overview.pdf"
```

Run `pdf.ps1` every time: python-docx cannot fill in the table of contents or page numbers, and Word does that step. It needs Microsoft Word.

## How the files fit together

| File | Role |
|---|---|
| `figs4.py` | Draws all 19 diagrams; includes `figs3.py` |
| `arc2.py` | Builds the current version; edits and extends `arc.py`, which reuses blocks from `doc.py` |
| `pdf.ps1` | Updates fields in Word and exports a PDF |
| `checks/probe.py` | Test runs behind "Result today" in section 10.5 |
| `checks/pilot2.py` | Retrieval pilot in section 10.6 |

To change the text, edit `arc2.py` for the new sections, or the older blocks in `arc.py` and `doc.py`. A later clean-up could merge the three files into one.

## Running the checks safely

The checks create and delete files and databases. Copy the project's `*.py` files, `gui/` and `ocr_test_image.png` (plus a copy of `vector_db/` for the pilot) into a temporary folder, and run the scripts from there. Never run them inside the real project folder.
