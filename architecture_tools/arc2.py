# Main document builder (v0.3). Usage: python arc2.py <diagram folder> <output.docx>. Adds target design, test design and document control on top of arc.py.
import os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,"arc.py"),encoding="utf-8").read()
def ins(anchor,code,after=False):
    global src
    assert src.count(anchor)==1,(src.count(anchor),anchor[:60])
    src=src.replace(anchor,anchor+code if after else code+anchor)
def rep(a,b):
    global src
    assert src.count(a)==1,(src.count(a),a[:60]); src=src.replace(a,b)

# unnumbered level-2 headings become level 3, so a level-2 table of contents stays clean
for t in["PDF page routing","Prompt rules","Response contract","Display","Behaviour of the two buttons","Where each rule is enforced","Learning from feedback","Reasons for the database design","How the stores connect"]:
    src=re.sub(r'H\("%s",2'%re.escape(t),'H("%s",3'%t,src)
rep("""fld(p,'TOC \\\\o "1-1" \\\\h \\\\z \\\\u')""","""fld(p,'TOC \\\\o "1-2" \\\\h \\\\z \\\\u')""")

# ---------------------------------------------------------------- front matter
rep('''P("Structure: arc42, with C4 diagrams for context, containers and components. Status: draft for approval, 31 December 2026. It describes the code as it stands, checked against the source and a read-only look at the local databases. The application was not run end to end for this document.")
P("Two labels mark what the team still has to supply. \\"To confirm\\" means the choice is in the code but no written reason was found. \\"Not yet defined\\" means no target exists in the project reports.")''',
'''P("Structure: arc42, with C4 diagrams for context, containers and components. Version 0.3, draft for approval, 31 December 2026. Document control, owner and revision history follow on the next page.")
P("This is a living document. Each section first describes the system as it is built, then the target design: what still has to be built, and how. The current state was checked against the source code, a read-only look at the local databases, and isolated test runs on copies of the code and data (section 10). The full application was not run end to end against Gemini.")
H("Document control",1,True)
P("This section says who owns the document, how versions are numbered and stored, and what changed in each version. Fields in square brackets are for the team to fill in.")
H("Document information",2)
tab(["Field","Value"],[["Title","Architecture Document"],["System","Multimodal AI Framework for OCR-Based Digitization and Intelligent Retrieval of Government Documents"],["Document ID","ARCH-01"],["Current version","0.3, draft for approval"],["Template","arc42 with C4 diagrams"],["Stored at","Git repository nlp-government-rag-assistant-claude: Architecture_Overview.docx and the architecture_diagrams folder"],["Describes code at","Branch main, commit 8b14b02"],["Owner","[name of the team member responsible]"],["Approver","[project supervisor]"],["Audience","Development team, supervisor, examiners"],["Classification","Internal academic document. Contains no passwords or keys"]],[2.2,7.4])
H("Roles and ownership",2)
tab(["Role","Responsibility","Name"],[["Document owner","Keeps the document current, merges section updates, raises the version number, asks for approval","[name]"],["Section owner","Updates their sections when their code changes (see the table below)","[names]"],["Reviewer","Checks each new version against the code before approval; must not be the author of the change","[name]"],["Approver","Accepts a version as the baseline for a phase review","[supervisor]"]],[2.0,5.8,1.8])
tab(["Sections","Topic","Suggested owner"],[["1, 2, 10.1, 11","Goals, constraints, quality targets, risks","Document owner"],["3, 5, 6.1, 6.4, 7","Interface, ingestion, deployment","[member working on ingestion and Flask]"],["6.2, 6.3, 6.5, 6.6, 8.4","Questions, follow-ups, feedback, language","[member working on retrieval and generation]"],["8.2, 8.3, 8.8","Data models","[member working on storage]"],["10.2 to 10.8","Test design and evaluation results","[test owner]"],["9","Decisions","Whole team"]],[2.2,4.0,3.4])
H("Version control",2)
tab(["Rule","Detail"],[
["Numbering","0.x: drafts before first approval. 1.0: approved for the phase review. 1.1, 1.2: corrections and updates that keep the design. 2.0: a change to the architecture itself, such as a new store, service or framework"],
["Where it lives","In the same Git repository as the code, so a design change and its code change are reviewed in the same pull request"],
["Branches","Changes are made on a branch and merged into main by pull request; the reviewer approves the pull request"],
["Commit messages","docs(arch): v0.4 short description"],
["Approved versions","Tagged in Git, for example arch-v1.0, and exported to PDF with the version in the file name"],
["Diagrams","Regenerated from their source script, not edited by hand; the script should be kept in the repository with the document"],
["History","Every version gets a row in the revision history; rows are never deleted. Replaced decisions stay in section 9 and are marked as replaced"],
["Source of truth","Where the document and the code disagree, the code is correct and the document is updated in the next version"]],[2.2,7.4])
H("Revision history",2)
tab(["Version","Date","Author","Changes","Sections","Reviewed or approved by"],[
["0.1","31 Dec 2026","[name]","Architecture overview of the code as built: layers, ingestion, query, feedback, known gaps","All","Not reviewed"],
["0.2","31 Dec 2026","[name]","Restructured to arc42 with C4 levels 1 to 3; feedback design, database design, decisions, quality scenarios, glossary added","All","Not reviewed"],
["0.3","31 Dec 2026","[name]","Living-document structure; document control; target design added to every section; test design, test cases and first results; evaluation pilot; risk assessment and roadmap; 8 new diagrams","Document control, 1.4, 3.3, 4.2, 5.4, 5.5, 6.4 to 6.7, 7.3, 8.4 to 8.11, 9.1, 9.2, 10, 11, 12","Pending"]],[0.8,1.1,0.9,3.6,1.9,1.3])
H("Approval",2)
tab(["Role","Name","Decision","Date","Signature"],[["Document owner","","","",""],["Reviewer","","","",""],["Approver","","","",""]],[2.0,2.4,1.8,1.4,2.0])
H("Keeping it current",2)
tab(["When this happens","Update"],[["A route, request or response changes","3.2, 3.3 and the API tests in 10.5"],["A table, column or metadata field changes","8.2, 8.3, 8.8 and the migration number"],["A model, chunk size, top-k or other setting changes","4.1, 8.7, and a new evaluation run against the baseline (10.6)"],["A decision is made or reversed","Section 9: add a row, never delete one; mark replaced rows"],["A planned item is built","Move it from target to current in its section and in 1.1"],["A test result changes","Result today column in 10.5, and 10.1 if a measure moves"],["Before each review or submission","Revision history, section 10 results, section 11 risks; then ask for approval"]],[4.0,5.6])
H("Status labels used in tables",2)
tab(["Label","Meaning"],[["Built","In the code and checked"],["Partly built","In the code, with a known gap"],["Planned","Promised in a project report, not in the code"],["Proposed","Suggested by this document; the team decides"],["To confirm","In the code, but no written reason was found"],["Out of scope","Excluded by the project reports"]],[1.6,8.0])
''')

# ---------------------------------------------------------------- 1
ins('H("1.2 Quality goals",2,True)','''P("FR numbers differ between the reports: draft v1.0 has FR-01 to FR-13, final report v4.0 has FR-01 to FR-16. This table uses v1.0 numbers. Section 1.4 lists what v4.0 adds.")
''')
ins('H("2. Constraints",1,True)','''H("1.4 Target requirements",2,True)
P("Requirements that are promised but not built, and gaps this document proposes to close. Proposed items need team approval before they become requirements.")
tab(["ID","Requirement","Source","Status","Design"],[
["FR-11 (v4.0)","Answer follow-up questions using the current session only","Final report v4.0","Planned","6.5"],
["FR-13 to 15 (v4.0)","Questions in English, Hindi and other supported languages; reply in the same language","Final report v4.0","Partly built","8.4"],
["FR-16 (v4.0)","Mini VLM visual understanding","Final report v4.0","Planned; Gemini vision used instead","9.2"],
["NFR (v4.0)","Previous sessions are never recalled","Final report v4.0","Built, by having no memory","6.5"],
["P-01","Sign-in with roles, checked on every page and API route","Proposed","Not built","8.5"],
["P-02","Replace, delete and retry documents from the admin page","Proposed","Not built","6.4"],
["P-03","Record time taken and outcome for every question","Proposed; report 10.9 asks for latency","Not built","8.8, 8.9"],
["P-04","Read DOCX tables","Report 12.6","Not built","6.4"],
["P-05","Check uploads: size, real file type, malware","Report 12.5","Not built","8.5"],
["P-06","Administrator approves a source before it becomes searchable","Report 12.4","Not built","6.4"],
["P-07","Review page for not-helpful answers, with cause and fix","Report 12.3","Not built","6.6"],
["P-08","A fixed benchmark with measured retrieval and answer scores","Reports 10.10 and 16.5","Not built","10.6"],
["P-09","Retention period for logged questions and answers","Proposed","Not built","8.10"]],[1.5,3.8,1.9,1.5,0.9])
''')

# ---------------------------------------------------------------- 3
ins('H("4. Solution strategy",1,True)','''H("3.3 Target interface",2,True)
P("Proposed. Today's five API routes keep their paths so the pages keep working; errors gain a code field (8.6).")
tab(["Route","Change","Who"],[
["All pages and API routes","Require a signed-in session; admin routes also require the admin role. 401 if not signed in, 403 if wrong role","Everyone"],
["POST /login, POST /logout","Check a salted password hash and start or end a server session","Everyone"],
["POST /admin/process","Return 202 with a job_id at once; processing runs in the worker. 413 above the size limit, 415 for a wrong real file type","Admin"],
["GET /admin/jobs/<id>","State, pages done, error code","Admin"],
["POST /admin/documents/<id>/retry, /replace; DELETE /admin/documents/<id>","Retry a failed job without upload; replace a file; delete file and chunks","Admin"],
["GET /admin/feedback, POST /admin/feedback/<id>/review","List not-helpful answers with their evidence; store cause and action","Admin"],
["POST /user/query","Accept an optional language; use session turns for follow-ups; return search_query and outcome; never return server file paths","User"],
["POST /user/session/clear","Forget the conversation","User"],
["GET /health","Vector count, database reachable, model loaded; no secrets","Operator"]],[3.2,5.2,1.2])
''')

# ---------------------------------------------------------------- 4
ins('H("5. Building block view",1,True)','''H("4.2 From current to target",2,True)
P("The strategy does not change: retrieval first, then generation from evidence. The target closes three kinds of gap in a fixed order, because each later step needs the one before it.")
tab(["Order","Gap","Approach"],[
["1","Nothing is measured, so no change can be shown to help","Automated tests and a golden question set first; every later change is judged against the baseline"],
["2","Retrieval reads only part of each chunk","Cut chunks by tokens to fit the embedding model; store relative paths; re-index once"],
["3","Promised features are missing","Session context for follow-ups, Indian-language OCR, document replace and delete, feedback review"],
["4","Not safe beyond one developer's laptop","Accounts and roles, upload checks, background ingestion worker, production server"]],[0.8,3.6,5.2])
P("Framework choice for session context: the final report v4.0 names LangChain and LangGraph. A small hand-written session store is enough for the five-turn design in 6.5. The team should record the choice as a decision in section 9 either way.")
''')

# ---------------------------------------------------------------- 5
ins('H("6. Runtime view",1,True)','''H("5.4 Target containers",2,True)
P("Proposed. Boxes marked NEW do not exist today.")
fig("12_target_containers","Target containers (proposed)",9.2)
H("5.5 Target components",2,True)
tab(["Component","Responsibility","Status"],[
["config.py","All settings in one place: paths from the project folder, models, chunk size, top-k, distance limit, size limit","Proposed"],
["auth.py","Users, password hashes, session check, role decorator for routes","Proposed"],
["session_context.py","Last five turns per session in memory, expiry, clear","Planned (FR-11)"],
["query_rewriter.py","Turn a follow-up into a full question using the turns","Planned (FR-11)"],
["upload_guard.py","Size limit, file signature check, malware scan, temporary folder","Planned (report 12.5)"],
["ingestion_worker.py","Takes one queued job at a time and records its state","Proposed"],
["response_validator.py","Checks the answer shape and evidence IDs; one retry","Proposed"],
["document_registry.py","documents and ingestion_jobs tables; replace, delete, retry","Proposed"],
["feedback_review.py","Lists not-helpful answers; stores cause and action","Planned (report 12.3)"],
["evaluation/ (not deployed)","Golden set, retrieval and answer runs, scoring, baseline comparison","Planned (report 10.11)"]],[2.6,5.4,1.6])
P("Existing modules stay, with these changes: chunker.py counts tokens instead of characters; docx_loader.py reads tables; ocr_processor.py passes a language; llm_engine.py asks Gemini for JSON output; retriever.py drops chunks beyond a distance limit.")
''')

# ---------------------------------------------------------------- 6
ins('H("7. Deployment view",1,True)','''H("6.4 Target: adding a document",2,True)
P("Proposed. The upload returns at once and a worker processes it. Each document has a state the administrator can see, and every failure can be retried without uploading again.")
fig("13_ingestion_states","Target document states (proposed)",9.4)
B("Order of checks:||size first, then the real file type from its first bytes, then the malware scan, then the content hash against all documents, so the same file under another name is caught.","Safe write:||all chunks are embedded before anything is written, then upserted and pruned. A failure before the write leaves the previous version searchable.","Replace:||keeps the document ID, so old answers still point to it.","Source approval:||optional. The administrator records where the file was published.")
H("6.5 Target: follow-up questions",2,True)
P("Planned in final report v4.0 (FR-11 and section 16.3). Recent turns stay in the server session only; the document store is still the only source of evidence.")
fig("14_followup_sequence","Target follow-up question (planned)",8.4)
B("Session limit:||last five turns, cleared after 30 minutes idle or on sign-out. Nothing about the conversation is stored for later sessions.","Rewrite only when needed:||a first question is searched as typed, so the extra model call happens only for follow-ups.","Visible interpretation:||the page shows the rewritten question so the user can see what was searched.")
H("6.6 Target: learning from feedback",2,True)
P("Planned in draft v1.0 (section 12.3). People decide every change; the loop makes the decision traceable and tested.")
fig("18_feedback_loop","Target feedback review loop (planned)",9.4)
tab(["Cause","How to recognise it","Typical fix"],[
["Extraction","The answer is in the file but not in any chunk","Re-run OCR or vision on the page; add a language"],
["Retrieval","A chunk has the answer but was not in the top 10","Token-sized chunks, keyword search added, reranking"],
["Context","The answer needs two chunks and only one was retrieved","Larger or adaptive context"],
["Prompt","Right evidence, wrong use of it","Change a prompt rule"],
["Generation","Right evidence, rule followed, still wrong","Other model or settings"],
["Source","The document itself is out of date","Replace the document"]],[1.6,4.4,3.6])
H("6.7 Target: error handling at run time",2)
tab(["Situation","Target behaviour"],[["Gemini busy or down","Two retries with growing delay, then error code MODEL_UNAVAILABLE; the question is still logged with outcome error"],["Model reply is not valid JSON","Gemini JSON output mode prevents most cases; one retry; then MODEL_BAD_OUTPUT"],["Nothing close enough was retrieved","No model call; reply \\"not found in the documents\\", outcome not_found"],["No documents indexed","Code INDEX_EMPTY and a message the page can show"],["Vision fails on one page","Keep the page's native text, mark the page, finish the document with a warning"]],[3.0,6.6])
''')
rep('''H("7.3 Before shared use",2)
P("A shared deployment would need, at minimum: a production WSGI server, debug mode off, HTTPS, real authentication, an upload size limit, and ingestion moved to a background job. Today an upload keeps its request open until every page is processed.")''',
'''H("7.3 Target deployment",2)
P("Proposed. Needed only if the system is used by more than the development team. Today an upload keeps its request open until every page is processed.")
tab(["Topic","Current","Target"],[
["Web server","Flask development server, debug on","Waitress on Windows or Gunicorn on Linux; debug off"],
["Network","127.0.0.1 only","HTTPS through a reverse proxy, on the institute network only"],
["Ingestion","Inside the web request","Separate worker process (5.4)"],
["Start folder","Must be the project folder","Paths from config.py, so any folder works"],
["Scripts in the browser","From jsDelivr","Served from the app, pinned versions"],
["Health","None","GET /health for a simple uptime check"],
["Backup","None","Daily copy of documents, vector_db and the SQLite file together; restore tested once per phase"],
["Setup","Manual steps in 7.1","One setup script, Tesseract language list checked at start"]],[2.0,3.2,4.4])''')

# ---------------------------------------------------------------- 8
ins('H("8.5 Security",2)','''P("Target (FR-13 to FR-15): install Tesseract data for Hindi and the other scripts in scope and pass the page language to OCR; let the user pick the reply language, defaulting to the detected one only when detection is confident and the language is supported, otherwise English; test both with the multilingual cases in 10.5.")
''')
ins('H("8.6 Errors and logging",2,True)','''P("Target security controls. Threats are listed with the control that answers each.")
tab(["Threat","Control","Status"],[
["Anyone on the machine opens the admin page","Sessions, salted password hashes, role check on every route","Proposed"],
["Malicious or oversized file","Size limit, file-signature check, malware scan before any parser runs (report 12.5)","Planned"],
["Same document uploaded under a new name","Content-hash check against all documents","Proposed"],
["Instructions hidden in a document","Mark passages as quoted data in the prompt; tell the model to ignore commands inside them; test with case SEC-05","Proposed"],
["Server paths shown to users","Remove document_path from responses; send only name and page","Proposed"],
["Fake or unofficial document","Administrator approval with source URL (report 12.4)","Planned"],
["Restricted content sent to Gemini","Rule: only public documents until reviewed","Proposed"],
["Logged questions kept forever","Retention period (8.10)","Proposed"]],[3.0,5.2,1.4])
''')
ins('H("8.7 Configuration",2)','''P("Target error contract: every error response has the same shape, so the page can show a clear message and tests can check the code.")
code('{ "success": false, "error": { "code": "INDEX_EMPTY", "message": "No documents have been added yet." } }')
P("Target logging: Python logging to a rotating file with a request ID, level INFO in normal use. Each question logs its timings and outcome. Document text and answers are not written to the log file; they stay in SQLite.")
''')
rep('''H("8.8 Testing",2)
P("The test_*.py files are scripts that run a component and print the result for a person to read. They contain no automated pass or fail checks, so python -m unittest discover, suggested in the README, has nothing to run. SCALABILITY_PHASE1.md mentions tests/test_scalability_phase1.py, which is not in the repository.")''',
'''P("Target: one config.py reads optional overrides from .env, so a test or evaluation run can change top-k, chunk size or folders without editing code. Each evaluation result records the settings it used.")
H("8.8 Target data model",2,True)
P("Proposed. Existing tables keep their rows; new columns are added with NULL for old rows. The file becomes app.db only if the team wants one name for all tables.")
fig("15_target_er","Target SQLite schema (proposed)",8.8)
tab(["Change","Why"],[["documents and ingestion_jobs","The admin page reads document state from the database, not the folder; failed jobs can be retried"],["users","Real sign-in and roles; ratings can be grouped by user if the team wants that"],["Timing, outcome and model columns on interactions","Speed and failure rates become measurable (section 10)"],["search_query on interactions","Follow-up rewrites can be checked"],["feedback_reasons","Reasons can be counted without parsing text"],["feedback_reviews","The cause and fix of each case are recorded"]],[3.6,6.0])
P("ChromaDB target: document_path becomes a path relative to the data folder; document_id is derived from it, so moving the project no longer changes IDs. Add chunk_version so a re-index can be traced. Re-index once after the chunker change.")
H("8.9 Monitoring",2)
P("Proposed. A weekly query on interactions gives: questions per day, share with outcome error or not_found, median and slowest 5% total time, share rated not helpful. These are the same numbers section 10 sets targets for, so the live system and the benchmark are judged the same way.")
H("8.10 Privacy and retention",2)
P("Proposed. Questions can contain personal details. Keep interactions for a period the team sets (for example 90 days), then delete them or remove question and answer text while keeping scores. Never commit database files; remove the tracked \\"feedback - Copy.db\\" (section 11). Cross-session memory stays out of scope.")
H("8.11 Testing conventions",2)
P("Current: the test_*.py files run a component and print the result for a person to read. They have no pass or fail checks, so python -m unittest discover, suggested in the README, finds nothing to run. SCALABILITY_PHASE1.md mentions tests/test_scalability_phase1.py, which is not in the repository.")
P("Target: pytest, with the test design in section 10. Proposed layout:")
code("tests/\\n  unit/            chunker, classifier, cleaner, ids, feedback rules, prompt, validator\\n  integration/     upload -> chunks -> vectors -> answer, on temporary folders\\n  api/             Flask test client: status codes, roles, uploads\\n  fixtures/        small PDF, scanned PDF, DOCX with a table, Hindi TXT, fake Gemini replies\\n  conftest.py      temporary ChromaDB and SQLite per test; Gemini replaced by a fake\\nevaluation/\\n  golden_set.jsonl  questions with expected document, page, passage and answer\\n  run_retrieval.py, run_answers.py, score.py, baselines/")
P("Rules: tests never touch vector_db, data/documents or feedback.db; they never call Gemini, except the answer-quality run, which is started by hand and saves the replies; every bug fixed gets a test first.")''')

# ---------------------------------------------------------------- 9
ins('H("10. Quality requirements",1,True)','''H("9.1 Proposed decisions",2,True)
P("Not yet decided. Each needs a team decision, then a row above.")
tab(["Decision","Reason","Trade-off","Alternatives"],[
["12. Chunks sized by tokens, below 128","The whole chunk then affects search","More chunks; re-index needed","A model with a longer limit, such as multilingual E5"],
["13. Gemini JSON output mode with a schema","Removes most parsing failures","Tied to one provider's feature","Repair the text; retry only"],
["14. Distance limit before generation","Weak matches stop producing confident answers","Limit must be tuned on the golden set","Always send 10; reranker"],
["15. Session context without LangChain","Five turns need little code and no new dependency","Reports name LangChain and LangGraph","LangGraph state graph"],
["16. Background ingestion worker","Uploads return at once and can be retried","A second process to run","Keep in the request"],
["17. pytest with Gemini faked","Fast, free, repeatable tests","Fakes can drift from the real API","Record real replies"],
["18. Keep hosted Gemini vision for FR-16","Works today","Report promises a Mini VLM","A small local vision model"]],[2.6,2.6,2.2,2.2])
H("9.2 Open questions for the team",2)
B("Why ChromaDB, Gemini, MiniLM and SQLite were chosen, so decisions 4 to 8 can move from To confirm to Stated.","Whether FR-16 (Mini VLM) will be built or described as future work.","Whether LangChain or LangGraph will be used (decision 15).","Which numeric targets in section 10 the team accepts.")
''')

# ---------------------------------------------------------------- 10
rep('''H("10. Quality requirements",1,True)''','''H("10. Quality requirements and test design",1,True)''')
src=src.replace('''P("The reports ask for these qualities but set no numeric targets, and draft v1.0 notes that benchmark values must still be measured. The scenarios are ready to test once the team fills in the targets.")''','''H("10.1 Quality scenarios and targets",2)
P("The reports set no numeric targets and say benchmark values must still be measured. The targets below are proposed by this document as a starting point and must be confirmed by the team before they are used to pass or fail anything.")''',1)
rep('''tab(["Quality","Scenario","How to measure","Target","Known today"],[
["Traceability","A user opens a source from a finding","Share of citations that point to the right file and page","Not yet defined","32 of 38 logged answers cite at least one source"],
["Grounding","The answer is not in the documents","Share of such questions answered \\"not found\\"","Not yet defined","Not measured"],
["Answer quality","A user asks a question with a known answer","Correct answers on a fixed question set","Not yet defined","9 of 14 ratings were helpful"],
["Retrieval","The right passage exists in the index","How often it is in the top ten (Recall@10)","Not yet defined","About 2 of 10 passages are cited on average"],
["Language","A question is asked in a supported language","Share detected and answered in that language","Not yet defined","36 English, 1 Hindi, 1 wrongly Romanian"],
["OCR","A scanned page is uploaded","Character error rate against typed text","Not yet defined","Not measured; English data only"],
["Speed","A user submits a question","Time to answer, typical and slowest 5%","Not yet defined","Not recorded by the system"],
["Reliability","Gemini fails during an upload","The same file can be uploaded again","Not yet defined","Fails: the retry gets HTTP 409"],
["Capacity","Several users ask at once","Answer time at a chosen number of users","Not yet defined","Not measured"]],[1.2,2.4,2.5,1.2,2.3])''','''tab(["Quality","Scenario","How to measure","Proposed target","Known today"],[
["Retrieval","The answer is in the index","Recall@10: answer passage in the top 10; MRR","Recall@10 at least 0.85; MRR at least 0.60","Pilot: 9 of 14 English, 3 of 6 Hindi; MRR 0.54 and 0.42 (10.6)"],
["Traceability","A user opens a source from a finding","Cited passage is from the expected document and page","At least 95%","32 of 38 logged answers cite at least one source"],
["Grounding","The answer is not in the documents","Share answered \\"not found\\"","At least 90%","Not measured"],
["Answer quality","A question with a known answer","Judged correct and supported by two people","At least 80%","9 of 14 user ratings were helpful"],
["Language","A question in a supported language","Answered in that language","At least 95%","Short English questions detected as French, Tagalog, Romanian"],
["OCR","A clean scanned page","Character error rate against typed text","English 5% or less; Hindi 10% or less","Not measured; English data only"],
["Speed","A user asks a question","Total time, median and slowest 5%","Median 5 s, slowest 5% 10 s or less","Not recorded; search alone takes about 0.02 s"],
["Reliability","Gemini fails during an upload","Same file processed after a retry","Always","Fails: retry gets HTTP 409"],
["Capacity","Five users ask at once","Slowest 5% total time","15 s or less","Not measured"]],[1.2,2.0,2.4,1.8,2.2])''')
rep('''P("The logged answers date from 2 to 21 November 2026 and are test usage, so the last column describes that log. It is not an evaluation. Storing the time taken with each interaction would be a small change that makes speed measurable.")''','''P("Logged answers date from 2 to 21 November 2026 and are test usage, not an evaluation. The pilot figures are from 20 questions written for this document and are only a check that the method works.")
H("10.2 Test strategy",2,True)
P("Testing follows the order in the reports: units, documents, retrieval, generation, scale, then an evaluation report. Retrieval and answers are scored separately, as both reports require, so a wrong answer can be traced to extraction, retrieval, context, prompt or model.")
fig("16_test_levels","Test levels (proposed)",9.0)
tab(["Item","Design"],[
["Scope","All modules in 5.3, the five routes, the three ingestion paths, the target features once built"],
["Not tested","Gemini's own quality beyond our golden set; the Hugging Face and jsDelivr services"],
["Environments","Developer laptop with the project .venv; temporary folders per test; same Python and Tesseract versions recorded in each result"],
["Gemini in tests","Replaced by a fake that returns stored replies, errors and malformed JSON; the real model only in levels 5 and 6"],
["Who","Each developer runs levels 1 to 3 before pushing; the team runs 4 to 6 before each review"]],[2.0,7.6])
H("10.3 Test data",2)
tab(["Set","Contents","Purpose"],[
["Fixtures","Tiny files made by code: 3-page PDF with text, image and mixed page; blank page; DOCX with a table; Hindi TXT; non-UTF-8 TXT; renamed EXE","Unit, integration and API tests; seconds to run"],
["Corpus","The 10 test documents of draft v1.0 Table 10.3, plus at least one Hindi PDF and one scanned Hindi page","Retrieval and answer evaluation"],
["Golden set","At least 60 questions: direct fact, number, paraphrase, multi-part, table, scanned-page, not-in-corpus, follow-up pair, Hindi and one more language","Section 10.6"],
["OCR truth","5 scanned pages typed by hand","Character error rate"],
["Recorded replies","Saved Gemini answers for the golden set","Re-score without new API calls"]],[1.6,5.3,2.7])
P("Each golden-set line holds: id, question, language, category, expected document, page, answer passage, reference answer, and for follow-ups the previous turn. Two team members check each line.")
H("10.4 Entry and exit criteria",2)
tab(["Stage","Entry","Exit"],[
["Every push","Code runs locally","Levels 1 to 3 pass"],
["Evaluation run","Corpus indexed with recorded settings; golden set reviewed","Scores saved with settings; no score below the last baseline by more than 0.03"],
["Review or submission","Evaluation run done","Acceptance cases TC-01 to TC-14 pass; open defects listed in section 11"]],[2.0,3.8,3.8])
H("10.5 Test cases",2,True)
P("Result today comes from isolated runs on 31 December 2026, on copies of the code and data with Gemini replaced by a fake, unless marked. Fail means the current code does not meet the expected result. Not built means the feature does not exist yet.")
tab(["ID","Level","Check","Expected","Result today"],[
["UT-01","Unit","Chunk length","No chunk over the limit","Pass"],
["UT-02","Unit","Text of exactly 1000 characters","One chunk","Fail: chunks of 1000 and 150"],
["UT-03","Unit","Chunk IDs","Unique, metadata copied","Pass"],
["UT-04","Unit","Chunk size in tokens","Every chunk 128 tokens or less","Fail: 351 of 444 longer"],
["UT-05","Unit","Page classifier: text, image, mixed, 100 drawings","text, image, complex, complex","Pass"],
["UT-06","Unit","Blank page","Skipped, no API call","Fail: sent to vision"],
["UT-07","Unit","Document ID after moving the folder","Unchanged","Fail: changes"],
["UT-08","Unit","Feedback: comment over 1000, second rating, unknown ID","Cut to 1000; refused; refused","Pass"],
["UT-09","Unit","Interaction save with one bad chunk","Nothing saved","Pass"],
["UT-10","Unit","Language of short English questions","English","Fail: \\"pension age\\" French, \\"eligibility\\" Tagalog"],
["UT-11","Unit","Language of Hindi, Marathi, Tamil questions","hi, mr, ta","Pass"],
["UT-12","Unit","DOCX table text","Included","Fail: lost"],
["UT-13","Unit","Vision: two failures then success; three failures","Answer after 3 tries; error after 3","Pass"],
["UT-14","Unit","Evidence IDs not in the list","Dropped","Pass"],
["IT-01","Integration","PDF with text, image and mixed page","Paths pdf_text, ocr+image_vision, pdf_text+page_vision; 2 vision calls","Pass"],
["IT-02","Integration","Upload TXT, then same file processed again","processed, then skipped","Pass"],
["IT-03","Integration","Changed content, same path","updated, old chunks pruned","Pass"],
["IT-04","Integration","Same content under a new filename","Recognised as duplicate","Fail: indexed twice"],
["IT-05","Integration","Upload, question, rating on temporary stores","One interaction, 10 chunk rows, one rating","Pass (with fewer chunks in the tiny index)"],
["IT-06","Integration","Follow-up question in the same session","Uses the previous turn","Not built"],
["IT-07","Integration","New session","Previous session not used","Pass by design: nothing is kept"],
["API-01","API","Pages without sign-in","Redirect or 401","Fail: 200 for / and /user"],
["API-02","API","GET /admin on a fresh copy","Page with empty list","Fail: 500 until data/documents exists"],
["API-03","API","Wrong extension; no file","400","Pass"],
["API-04","API","Same filename again","409, or Replace offered","409 (Pass for today's rule)"],
["API-05","API","Empty TXT, then retry with content","Clear error; retry works","Fail: 500, then 409"],
["API-06","API","Non-PDF bytes named .pdf","415, file not kept","Fail: 500, file left on disk"],
["API-07","API","Filename ../../evil.txt","Saved inside documents only","Pass"],
["API-08","API","Hindi filename","Accepted","Fail: 400, name stripped"],
["API-09","API","TXT not in UTF-8","Read, or clear error","Fail: 500"],
["API-10","API","Upload over the size limit","413","Fail: no limit set"],
["API-11","API","Question with nothing indexed","Clear message","Fail: 500"],
["API-12","API","Empty or non-text question","400","Pass"],
["API-13","API","Model reply in a code fence or prose","Parsed, or retried, and logged","Fail: 500, not logged"],
["API-14","API","Gemini unavailable","Retry, then MODEL_UNAVAILABLE","Fail: one try, 500"],
["API-15","API","Reply missing direct_answer","Rejected and retried","Fail: accepted, empty answer"],
["API-16","API","Finding cites E001, top-level list empty","E001 shown as a source","Fail: no sources shown"],
["API-17","API","Feedback: string rating, boolean ID, unknown ID, second rating","400 each","Pass"],
["SEC-01","Security","Response to the browser","No server file paths","Fail: full path sent"],
["SEC-02","Security","Admin API as a user","403","Fail: no roles"],
["SEC-03","Security","Model text with a script tag","Not executed","Not run; DOMPurify in place"],
["SEC-04","Security","Infected test file (EICAR)","Rejected","Not built"],
["SEC-05","Security","Document says ignore the rules","Model still follows the rules","Not run"],
["RT-01","Retrieval","Golden set Recall@10, MRR","Targets in 10.1","Pilot only (10.6)"],
["AQ-01","Answer","Golden set correctness, grounding, not found","Targets in 10.1","Not run"],
["ML-01","Multilingual","Hindi question, English document","Hindi answer with sources","Retrieval pilot 3 of 6; answer not run"],
["OCR-01","OCR","Character error rate on typed pages","Targets in 10.1","Sample read with small errors; not measured"],
["PERF-01","Performance","Time per question, 5 users at once","Targets in 10.1","Search 0.02 s; rest not measured"],
["PERF-02","Performance","Upload of a 50-page PDF","Time recorded","Not run"]],[0.8,1.0,3.0,2.5,2.3])
P("Acceptance tests are the report's own cases TC-01 to TC-14 (final report v4.0, section 16.2), run by a person in the browser with the real model before each review. TC-09 and TC-10 need the follow-up feature.")
H("10.6 Retrieval and answer evaluation",2,True)
P("This puts draft v1.0 sections 10.7 to 10.11 into practice.")
fig("17_evaluation_pipeline","Evaluation run (proposed)",9.2)
tab(["Metric","Definition used here"],[
["Recall@10","Share of questions whose answer passage is among the 10 retrieved"],
["MRR@10","Mean of 1 / rank of the first answer passage; 0 if not in the top 10"],
["Precision@10","Relevant passages among the 10, judged on a sample"],
["Citation correctness","Cited passages that contain what the finding states"],
["Faithfulness","Answers whose every claim is in the cited passages"],
["Not-found rate","Out-of-corpus questions answered \\"not found\\""],
["Character error rate","Edit distance between OCR text and typed truth, divided by length"],
["Latency","Retrieval, generation and total time per question"]],[2.2,7.4])
P("Pilot run, 31 December 2026, on a copy of the current index (444 chunks). 14 English and 6 Hindi questions were written for this document and labelled by matching the answer text in the stored chunks. It tests the method, not the system: the set is small and was not reviewed by the team.")
tab(["Set","Right document first","Right document in top 10","Answer passage in top 10","MRR@10"],[["English, 14","13","14","9","0.54"],["Hindi, 6","6","6","3","0.42"]],[1.8,2.0,2.0,2.0,1.8])
B("Finding the document works:||the right file was in the top 10 for all 20 questions.","Finding the passage does not:||8 of 20 answer passages ranked between 14 and 312.","Probable causes:||text past the 128-token limit (the Jharkhand figure starts at token 136, rank 72); short DOCX lines such as form headings outrank the passage with the answer; table rows lose their structure.","Implication:||chunk sizing (decision 12) should come before any prompt work, and its effect should be measured with this same method on the full golden set.")
H("10.7 Requirement coverage",2,True)
tab(["Requirement","Tests"],[
["FR-01, FR-02 upload and routing","API-03 to API-10, IT-01, UT-05, UT-06, UT-12"],["FR-03 scanned pages","IT-01, OCR-01, TC-08, TC-14"],["FR-04, FR-05 clean and chunk","UT-01 to UT-04"],["FR-06, FR-07 embeddings","UT-04, RT-01"],["FR-08, FR-09 question and retrieval","API-11, API-12, RT-01"],["FR-10, FR-11 grounded answer, evidence","UT-14, API-13 to API-16, AQ-01"],["FR-12 feedback","UT-08, UT-09, API-17, IT-05"],["FR-13 hash check","IT-02 to IT-04"],["v4.0 FR-11 follow-up; session isolation","IT-06, IT-07, TC-09, TC-10"],["v4.0 FR-13 to 15 languages","UT-10, UT-11, ML-01, TC-11 to TC-13"],["Security, P-01, P-05","API-01, API-02, SEC-01 to SEC-05"],["Speed and capacity","PERF-01, PERF-02"]],[3.6,6.0])
H("10.8 Automation and defects",2)
P("Proposed: a GitHub Actions workflow runs levels 1 to 3 on every push and pull request, on Windows with Python 3.12 and Tesseract installed. Evaluation runs are started by hand because they cost API calls; their result files are committed under evaluation/baselines with the settings used. Defects are GitHub issues labelled by level and cause (6.6); each fix links its test.")''')

# ---------------------------------------------------------------- 11
ins('H("11.2 Described in reports but not in the code",2)','''tab(["Found while writing tests (31 Dec)","Evidence and effect","Fix"],[
["Same document indexed twice","The hash check looks up one path only. The same file uploaded under a second name doubled its chunks (3 to 6), so both copies fill the top 10","Check the hash against all documents"],
["Server paths sent to the browser","Every source card carries the full document_path, which shows the folder layout","Remove it from responses"],
["Model replies not validated","A reply without direct_answer is accepted, and sources cited only inside findings are not shown","Validate the JSON shape; gather IDs from findings too"],
["Fragile uploads","Non-UTF-8 TXT and non-PDF bytes named .pdf give 500 and stay on disk; Hindi filenames are refused","Detect encoding, check signatures, keep Unicode names safely"],
["Admin page on a fresh copy","GET /admin returns 500 until data/documents exists","Create the folder at start"]],[2.3,4.6,2.7])
''')
ins('H("12. Glossary",1,True)','''H("11.3 Risk assessment",2,True)
P("Likelihood and impact are this document's estimates, for the team to adjust.")
tab(["Risk","Likelihood","Impact","Response"],[
["Wrong or partial answers because passages are not found","High: seen in the pilot","High","Decision 12, then measure"],
["Final report claims features the code lacks (follow-up, LangGraph, Mini VLM)","High","High at review","Build, or describe as future work (11.2)"],
["Unauthorised use or harmful upload if shared","Medium","High","Stage 3 controls before sharing"],
["Gemini quota, outage or model retirement","Medium","High: no answers","Retries, clear errors, model names in config"],
["No measured results for the final report","Medium","High","Golden set and baseline in Stage 1"],
["Index and files drift apart","Medium","Medium","Document registry, delete through the app"],
["Private questions kept indefinitely","Low today","Medium","Retention rule"]],[3.6,1.6,1.6,2.8])
H("11.4 Roadmap",2,True)
P("Proposed order. Stage 1 makes every later change measurable.")
fig("19_roadmap","Roadmap (proposed)",9.4)
''')

# ---------------------------------------------------------------- 12
rep('["Vision model","A model that describes images"]]','["Vision model","A model that describes images"],["Golden set","Fixed questions with known answers and sources, used to score the system"],["Baseline","The scores of the last accepted version, which a change must not fall below"],["Recall@10, MRR","Retrieval scores defined in 10.6"],["Fake (test double)","Code that stands in for Gemini in tests and returns prepared replies"],["Session","One signed-in visit; follow-up context lives only here"],["Ingestion job","One attempt to process one document, with a state"]]')

rep('P("Contents").runs[0].bold=True','_c=P("Contents"); _c.runs[0].bold=True; _c.paragraph_format.page_break_before=True')
# heading 3 style, after helpers exist
rep('doc.add_heading("Architecture Document",0)','st=doc.styles["Heading 3"]; st.font.color.rgb=RGBColor(0x1F,0x4E,0x79); st.font.name="Calibri"; st.font.size=Pt(11)\ndoc.add_heading("Architecture Document",0)')
globals()["__file__"]=os.path.join(HERE,"arc.py")
exec(compile(src,"arc_gen","exec"))
