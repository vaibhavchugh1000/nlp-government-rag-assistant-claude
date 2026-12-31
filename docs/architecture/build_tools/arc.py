# Version 0.2 builder (arc42 structure). Reuses blocks from doc.py. Run arc2.py instead; it builds on this file.
import re,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"doc.py"),encoding="utf-8").read()
pre,body=src.split('doc.add_heading("Architecture Overview",0)',1)
M={"01_layered_architecture":"03_components","02_ingestion_flow":"04_ingestion_flow","03_pdf_page_routing":"05_pdf_page_routing","04_data_transformation":"09_data_transformation","05_query_sequence":"06_query_sequence","06_feedback_sequence":"07_feedback_sequence","07_database_er":"10_database_er","08_cross_store_links":"11_cross_store_links"}
body=re.sub("|".join(M),lambda m:M[m[0]],body).replace("doc.save(OUT)","")
parts=re.split(r'(?m)^H\("(.+?)".*\)\n',body); old=dict(zip(parts[1::2],parts[2::2])); used=set()
exec(pre)
def X(t): used.add(t); exec(old[t],globals())

doc.add_heading("Architecture Document",0); P("Multimodal AI Framework for OCR-Based Digitization and Intelligent Retrieval of Government Documents").runs[0].bold=True
P("This system answers plain-language questions about government documents. It reads PDF, DOCX and TXT files, including scanned pages, finds the passages closest to a question, and has a language model answer from those passages with sources. Every answer is logged with its evidence so that user ratings can be investigated.")
P("Structure: arc42, with C4 diagrams for context, containers and components. Status: draft for approval, 31 December 2026. It describes the code as it stands, checked against the source and a read-only look at the local databases. The application was not run end to end for this document.")
P("Two labels mark what the team still has to supply. \"To confirm\" means the choice is in the code but no written reason was found. \"Not yet defined\" means no target exists in the project reports.")
P("Contents").runs[0].bold=True; p=P(""); fld(p,'TOC \\o "1-1" \\h \\z \\u')

H("1. Introduction and goals",1,True)
P("Government documents are long, varied in format and often scanned, so finding one precise answer is slow. The system makes such a collection searchable by meaning and ties each answer to its source.")
H("1.1 Functional requirements",2)
P("Requirement IDs come from Table 6.1 of the project report draft v1.0. Status reflects the current code.")
tab(["ID","Requirement","Status","Where, or what is missing"],[
["FR-01","Upload PDF, DOCX and TXT","Met","app.py"],
["FR-02","Process through the right extraction path","Met","admin_pipeline.py and the loaders; DOCX tables are not read"],
["FR-03","Process scanned pages","Partly met","OCR has English data only; other scripts rely on Gemini vision"],
["FR-04, FR-05","Clean and chunk text","Met","cleaner.py, chunker.py"],
["FR-06, FR-07","Multilingual embeddings in ChromaDB","Partly met","Built, but long chunks are only partly embedded (section 11)"],
["FR-08, FR-09","Natural-language questions, semantic retrieval","Met","user_pipeline.py, retriever.py"],
["FR-10, FR-11","Grounded answers with evidence","Met","prompt_builder.py; citations are mapped but not checked for support"],
["FR-12","Store feedback and retrieval data","Met","feedback_store.py"],
["FR-13","Recognise unchanged files by hash","Partly met","Built, but on the web page the filename check normally stops the request first"]],[1.1,3.2,1.0,4.3])
P("\"Met\" means the code is there. On 31 December 2026 the question requirements (FR-08 to FR-11) could not be shown working, because Gemini refused access for the configured key (11.1).")
H("1.2 Quality goals",2,True)
P("The report lists seven quality requirements without ranking them. The order below is a proposal for the team to confirm. Section 10 turns them into testable scenarios.")
tab(["Priority","Quality","What it means here"],[["1","Traceability","A reader can open the exact passage behind each finding"],["2","Grounding","Answers use the supplied evidence, or say it was not found"],["3","Language support","Questions and documents work in more than one language"],["4","Reliability","A failure is visible, explained and recoverable"],["5","Maintainability","Loading, retrieval and generation can change independently"]],[.8,1.8,7.0])
P("Security, usability and scalability are also required by the report. Security is the least developed of them: see section 11.")
H("1.3 Stakeholders",2)
tab(["Stakeholder","Needs from the system","Needs from this document"],[["Administrator","Upload documents and know whether they were indexed","Ingestion outcomes and errors"],["User","Correct answers with sources they can check","Not a direct reader"],["Development team","Modules that can be tested and replaced separately","Structure, data design, known gaps"],["Supervisor and examiners","Evidence that the objectives were met","Decisions, requirement status, limits"]],[2.2,3.9,3.5])

H("2. Constraints",1,True)
H("2.1 Technical",2)
tab(["Constraint","Consequence"],[
["Python 3.12 with pinned packages in requirements.txt","The environment can be recreated, but it is large because it includes PyTorch"],
["Tesseract is installed separately and must be on PATH","pip install alone is not enough. This machine has English data only"],
["A Gemini API key in .env whose Google project has Gemini access, and internet access","No question can be answered offline. Billing, service limits and outages affect the system directly"],
["Relative paths for vector_db/chroma and data/documents","The app must be started from the project folder, or it opens a new empty vector store"],
["The embedding model reads at most 128 tokens","Text beyond that is stored but not searchable. Current chunks have a median of 216 tokens"],
["Vectors must come from one embedding model","Changing the model means re-indexing every document"]],[4.0,5.6])
H("2.2 Organisational and scope",2)
tab(["Constraint","Source"],[
["Academic prototype built by a two-person team in two phases","Project reports"],
["Mostly open-source components, with paid API use kept low","Feasibility study"],
["No memory across sessions, no permanent user profiles, no replacement of official sources","Stated scope"],
["No authenticity checks, malware scanning or automatic learning from feedback","Listed as future work"]],[6.6,3.0])

H("3. Context and scope",1,True)
P("Figure 1 is the C4 context view: who uses the system and what it depends on outside its own code.")
fig("01_c4_context","C4 level 1, system context",9.0)
H("3.1 What crosses the boundary",2,True)
tab(["Partner","Sent to it","Received from it","If unavailable"],[
["Administrator","Status, chunk count, errors","PDF, DOCX or TXT file","-"],["User","Answer, findings, sources","Question, rating, comment","-"],
["Google Gemini","The question and ten passages; images of image and complex pages","JSON answer; image and page descriptions","Questions fail. Text-only documents can still be indexed"],
["Hugging Face Hub","Model download request","MiniLM model files","Matters only before the model is cached"],
["jsDelivr CDN","Script request from the browser","marked and DOMPurify","Answers appear without formatting"]],[1.7,2.9,2.7,2.3])
P("Document content leaves the machine. This suits public documents. It should be reviewed before any restricted document is uploaded.")
H("3.2 HTTP interface",2); X("1.1 HTTP interface")

H("4. Solution strategy",1,True)
P("The system uses retrieval-augmented generation. Documents are indexed once. For each question, only the closest passages are given to the language model.")
tab(["Goal","Approach","Section"],[
["Traceability","Attach file and page details at loading, copy them to every chunk, and give each passage an evidence ID","6.2, 8.1"],
["Grounding","Restrict the model to supplied passages and require a fixed JSON answer","6.2"],
["Scanned and visual pages","Classify each PDF page, then use native text, OCR with vision, or whole-page vision","6.1"],
["Language support","Use one multilingual embedding model and reply in the detected language","6.2, 8.4"],
["Low cost","Run OCR, embeddings and storage locally; call Gemini only for vision and answers","5.1"],
["Efficient re-indexing","Hash content, write in batches and remove outdated chunks","6.1"],
["Later improvement","Log all retrieved passages, not only the answer","6.3, 8.2"]],[2.1,6.4,1.1])
H("4.1 Technology",2); X("1.2 Models and libraries")
P("Reasons for these choices are in section 9.")

H("5. Building block view",1,True)
H("5.1 Containers",2)
fig("02_c4_containers","C4 level 2, containers",9.2)
H("5.2 Components",2,True)
P("Figure 3 opens the Flask application and shows its modules by layer. This is C4 level 3.")
fig("03_components","C4 level 3, components and what they call",9.0)
H("5.3 Module responsibilities",2,True); X("7. Module reference")

H("6. Runtime view",1,True)
H("6.1 Adding a document",2); X("2. Document ingestion")
H("PDF page routing",2,True); X("2.1 PDF page routing")
H("6.2 Answering a question",2,True); X("3. Question answering")
H("Prompt rules",2,True); X("3.1 What the model is told")
H("Response contract",2); X("3.2 Response contract")
H("Display",2); X("3.3 In the browser")
H("6.3 Giving feedback",2,True); X("4. Feedback design")
H("Behaviour of the two buttons",2,True); X("4.1 Behaviour of the two buttons")
H("Where each rule is enforced",2); X("4.2 Where each rule is enforced")
H("Learning from feedback",2); X("4.3 Learning from feedback")

H("7. Deployment view",1,True)
P("Everything runs on one computer. The server listens only on 127.0.0.1, so other machines cannot reach it.")
fig("08_deployment","Deployment on a single machine",9.0)
H("7.1 Setting it up",2,True)
for t in ["Install Python 3.12 and Tesseract, and add Tesseract language data for each script to be read.","Create a virtual environment and run pip install -r requirements.txt.","Copy .env.example to .env and fill in GEMINI_API_KEY.","From the project folder, run python app.py and open http://127.0.0.1:5000. The first start downloads the embedding model.","For testing, run pip install -r requirements-dev.txt as well. The smoke test also needs Microsoft Edge or Playwright's Chromium."]: doc.add_paragraph(t,style="List Number")
H("7.2 What Git does not contain",2)
P("The vector database, uploaded documents, database files, .env, runtime logs and smoke test working files are ignored by Git. A fresh clone therefore starts empty. Back up vector_db, data/documents and feedback.db together, because they refer to each other.")
H("7.3 Before shared use",2)
P("A shared deployment would need, at minimum: a production WSGI server, debug mode off, HTTPS, real authentication, an upload size limit, and ingestion moved to a background job. Today an upload keeps its request open until every page is processed.")

H("8. Crosscutting concepts",1,True)
H("8.1 Data model: from page to vector",2); X("2.2 From page to vector")
H("8.2 Data model: SQLite, feedback.db",2,True); P("Data lives in three places. SQLite holds the history of what was asked and answered. ChromaDB holds the searchable content. The original files stay on disk."); X("5.1 SQLite: feedback.db")
H("Reasons for the database design",2,True); X("Reasons for the design")
H("8.3 Data model: ChromaDB, government_documents",2); X("5.2 ChromaDB: government_documents")
H("How the stores connect",2,True); X("5.3 How the stores connect")
H("8.4 Language handling",2,True)
P("Language is handled in three independent places, and they do not support the same languages.")
tab(["Stage","Tool","Support"],[["Reading scanned text","Tesseract","English only on this machine"],["Searching","Multilingual MiniLM","Many languages in one vector space, so a Hindi question can match English text"],["Replying","langdetect and the prompt","13 languages named; any other detected code is passed to the model as it is"]],[2.3,2.5,4.8])
P("Detection is unreliable for short text. One logged English question, \"What exact interest rate does PM-KISAN prescribe for agricultural loans?\", was detected as Romanian and answered in Romanian.")
H("8.5 Security",2)
tab(["Topic","Current state"],[["Authentication and roles","Fixed credentials checked at login only. Pages and API are open"],["Secrets","API key in .env, which Git ignores"],["Uploads","Filename sanitised and extension checked. No size limit, content check or malware scan"],["Page output","Model text is sanitised before display"],["Database access","SQL uses bound parameters"],["Instructions hidden in documents","Passages enter the prompt as plain text, with no rule telling the model to ignore commands inside them"]],[2.6,7.0])
H("8.6 Errors and logging",2,True)
tab(["Failure","What happens"],[["Gemini vision fails","Three attempts, then the whole document fails"],["Gemini text fails or returns invalid JSON","No retry; HTTP 500 and no log entry in SQLite"],["No documents indexed","The prompt builder refuses to run; HTTP 500, not a clear message"],["No text found","Status empty, HTTP 500, existing vectors kept"],["Vector write fails part-way","Earlier batches remain; pruning has not started"]],[3.4,6.2])
P("Details go to the console through print statements and, for queries and feedback, the Flask logger. Nothing is written to a log file.")
H("8.7 Configuration",2)
P("Only the API key is configurable without editing code. The main fixed values are:")
tab(["Setting","Value","File"],[["Chunk size and overlap","1000 and 150 characters","chunker.py"],["Passages retrieved","10","user_pipeline.py"],["Drawing limit for a complex page","100","page_classifier.py"],["Page image resolution","200 DPI","pdf_loader.py"],["Embedding and write batches","64 and 256","admin_pipeline.py, vector_store.py"],["Model names","See section 4.1","llm_engine.py, vision_processor.py, embedding_model.py"]],[3.4,2.6,3.6])
H("8.8 Testing",2)
P("The test_*.py files are scripts that run a component and print the result for a person to read. They contain no automated pass or fail checks, so python -m unittest discover, suggested in the README, has nothing to run. SCALABILITY_PHASE1.md mentions tests/test_scalability_phase1.py, which is not in the repository.")

H("9. Architecture decisions",1,True)
P("\"Stated\" means the reason appears in a project report. \"To confirm\" gives a likely reason that the team should verify or replace.")
tab(["Decision","Reason","Basis","Trade-off","Alternatives"],[
["1. Retrieve passages, then generate","A model alone can make unsupported claims; retrieval supplies evidence","Stated","Answer quality depends on retrieval","Keyword search; model alone"],
["2. Separate ingestion from querying","Documents are not processed again for each question","Stated","The index can fall out of step with the files","Process on demand"],
["3. Route each PDF page by content","No single extraction method captures text, scans and layout","Stated","The 100-drawing limit is a rule of thumb","OCR or vision on every page"],
["4. Local multilingual MiniLM","Multilingual search and low cost are stated. Why this model: small enough for a laptop","Partly; to confirm","Reads only 128 tokens, so most current chunks are cut (section 11)","Larger multilingual models; a hosted embedding API"],
["5. ChromaDB as a library","No server to run, and it stores text and metadata beside vectors","To confirm","One machine, one application","FAISS; pgvector; Qdrant"],
["6. Gemini for answers and vision","One provider covers text and images, including Indian languages","To confirm","Needs internet, has usage limits, and content leaves the machine","Other hosted models; a local model"],
["7. A lighter Gemini model for answers than for vision","Lower cost and delay for frequent calls","To confirm","Two models to track","One model for both"],
["8. SQLite for history and feedback","Local storage for later evaluation is stated. Why SQLite: no server needed","Partly; to confirm","Limited simultaneous writing","PostgreSQL; MongoDB"],
["9. JSON answers with evidence IDs","The page should show only the evidence actually used","Stated","Fails if the model breaks the format","Free text with inline citations"],
["10. Direct Python calls, no LangChain","The final report v4.0 describes LangChain and LangGraph, but the code uses neither. Likely reason: a fixed sequence needs no framework","To confirm","Session memory would need its own design","LangChain; LangGraph"],
["11. No memory across sessions","Limits privacy and storage complexity","Stated","Users repeat context","Stored conversation history"],
["19. Folders by pipeline stage under src/, with placeholders for later areas","A common layout, so new work has an obvious place","Team instruction, 31 December 2026","Many folders are still empty","Folders named by business area (tried, then replaced)"],
["20. Smoke test before merging, with the result committed","A merge should not break the main paths; the result is evidence for review","Stated in the process document","Costs a Gemini call; the GitHub check reads the result but does not run the app","Run tests in GitHub Actions"]],[2.0,2.9,1.0,1.9,1.8])

H("10. Quality requirements",1,True)
P("The reports ask for these qualities but set no numeric targets, and draft v1.0 notes that benchmark values must still be measured. The scenarios are ready to test once the team fills in the targets.")
tab(["Quality","Scenario","How to measure","Target","Known today"],[
["Traceability","A user opens a source from a finding","Share of citations that point to the right file and page","Not yet defined","32 of 38 logged answers cite at least one source"],
["Grounding","The answer is not in the documents","Share of such questions answered \"not found\"","Not yet defined","Not measured"],
["Answer quality","A user asks a question with a known answer","Correct answers on a fixed question set","Not yet defined","9 of 14 ratings were helpful"],
["Retrieval","The right passage exists in the index","How often it is in the top ten (Recall@10)","Not yet defined","About 2 of 10 passages are cited on average"],
["Language","A question is asked in a supported language","Share detected and answered in that language","Not yet defined","36 English, 1 Hindi, 1 wrongly Romanian"],
["OCR","A scanned page is uploaded","Character error rate against typed text","Not yet defined","Not measured; English data only"],
["Speed","A user submits a question","Time to answer, typical and slowest 5%","Not yet defined","Not recorded by the system"],
["Reliability","Gemini fails during an upload","The same file can be uploaded again","Not yet defined","Fails: the retry gets HTTP 409"],
["Capacity","Several users ask at once","Answer time at a chosen number of users","Not yet defined","Not measured"]],[1.2,2.4,2.5,1.2,2.3])
P("The logged answers date from 2 to 21 November 2026 and are test usage, so the last column describes that log. It is not an evaluation. Storing the time taken with each interaction would be a small change that makes speed measurable.")

H("11. Risks and technical debt",1,True); H("11.1 Known gaps and fixes",2); old["6. Known gaps and recommended fixes"]=old["6. Known gaps and recommended fixes"].replace('["A failed upload cannot be retried"','["Search ignores part of the text","The embedding model reads at most 128 tokens. 351 of 444 chunks are longer, so about 44% of indexed text has no effect on search. It is still stored, and Gemini sees it if the chunk is retrieved.","Cut chunks by tokens, below 128, or use a model with a longer limit; then re-index"],\n["A failed upload cannot be retried"',1); X("6. Known gaps and recommended fixes"); assert "128 tokens" in old["6. Known gaps and recommended fixes"]
tab(["Language gaps","Evidence and effect","Fix"],[
["Scanned Indian-language text","Tesseract has only English data and the code requests no other language, so OCR text from other scripts is unreliable. Gemini vision partly compensates.","Install the language data and pass the language to pytesseract"],
["Wrong reply language","An English question was answered in Romanian after a detection error.","Accept only supported languages, fall back to English, or let the user choose"],
["Few automated tests","Unit tests cover parts of ingestion and feedback. There are no integration or API tests, and uploads are untested.","Add API and integration tests with a fake Gemini"]],[2.0,4.7,2.9])
H("11.2 Described in reports but not in the code",2)
tab(["Feature","Report","Current code"],[["Follow-up questions within a session","Final report v4.0, FR-11","Each question is handled alone"],["LangChain and LangGraph","Final report v4.0, section 6.9","Not imported, and not in requirements.txt"],["Mini VLM","Final report v4.0, FR-16","Page and image understanding is done by a hosted Gemini model"]],[3.2,2.8,3.6])
P("The reports and the code should be brought into line before final submission, either by building these features or by describing them as future work.")

H("12. Glossary",1,True)
tab(["Term","Meaning in this document"],[
["Chunk","A piece of document text, at most 1000 characters, stored and searched as one unit"],["Citation list","The retrieved chunks that the model said it used"],["Complex page","A PDF page that is neither plain text nor plain image, read as a whole by a vision model"],["Distance","How far a chunk is from the question in vector space; lower is closer"],["Token","A word or piece of a word, the unit in which models count text"],["Embedding","A list of 384 numbers that represents the meaning of a text"],["Evidence ID","A label such as E001, valid within one answer only"],["Grounding","Limiting an answer to the evidence supplied"],["Hash","A fixed-length fingerprint; the same content always gives the same value"],["Ingestion","Reading a document and storing it as searchable chunks"],["Interaction","One question with its answer and retrieved chunks"],["OCR","Optical character recognition: turning an image of text into text"],["Prune","Delete chunks left over from an older version of a document"],["RAG","Retrieval-augmented generation: find relevant text first, then generate an answer from it"],["Top-k","The number of nearest chunks retrieved, here 10"],["Upsert","Insert a record, or overwrite it if the ID already exists"],["Vision model","A model that describes images"]],[2.0,7.6])
skip={"1. System architecture","5. Database design"}
assert set(old)-used==skip,(set(old)-used)
doc.core_properties.title="Architecture Document"
for r in s.footer.paragraphs[0].runs:
    if "Overview" in r.text: r.text=r.text.replace("Overview","Document")
doc.save(OUT)
