# Shared Word helpers (H, P, B, tab, fig, code, fld) plus the v1 content blocks that arc.py reuses. Not run on its own.
import sys
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from diagram_folders import PATHS
IMG,OUT=sys.argv[1:3]
doc=Document(); s=doc.sections[0]; s.orientation=WD_ORIENT.LANDSCAPE; s.page_width,s.page_height=Inches(11),Inches(8.5)
for m in("left","right","top","bottom"): setattr(s,m+"_margin",Inches(.7))
doc.core_properties.title="Architecture Overview"; doc.core_properties.author=""
n=doc.styles["Normal"]; n.font.name="Calibri"; n.font.size=Pt(10.5); n.paragraph_format.space_after=Pt(6)
for k in(1,2): 
    st=doc.styles[f"Heading {k}"]; st.font.color.rgb=RGBColor(0x1F,0x4E,0x79); st.font.name="Calibri"; st.paragraph_format.space_before=Pt(14 if k==1 else 10); st.paragraph_format.space_after=Pt(4)
from docx.enum.style import WD_STYLE_TYPE
for k in(1,2):
    st=doc.styles.add_style(f'toc {k}',WD_STYLE_TYPE.PARAGRAPH); st.base_style=n; st.font.size=Pt(10); st.paragraph_format.space_after=Pt(0); st.paragraph_format.left_indent=Inches(.2*(k-1)); st.paragraph_format.tab_stops.add_tab_stop(Inches(9.6),2,1)
def fld(p,code):
    r=p.add_run()
    for t,v in(("begin",None),("instr",code),("separate",None),("end",None)):
        if t=="instr": e=OxmlElement("w:instrText"); e.set(qn("xml:space"),"preserve"); e.text=v
        else: e=OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"),t)
        r._r.append(e)
p=s.footer.paragraphs[0]; p.alignment=AL.CENTER; p.add_run("Architecture Overview  |  Page "); fld(p,"PAGE"); p.add_run(" of "); fld(p,"NUMPAGES")
def H(t,l=1,brk=False): h=doc.add_heading(t,l); h.paragraph_format.page_break_before=brk
def P(t): return doc.add_paragraph(t)
def B(*a):
    for t in a:
        p=doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after=Pt(3)
        if "||" in t: b,t=t.split("||"); p.add_run(b+" ").bold=True
        p.add_run(t)
def shade(c,x): e=OxmlElement("w:shd"); e.set(qn("w:val"),"clear"); e.set(qn("w:fill"),x); c._tc.get_or_add_tcPr().append(e)
def tab(h,rows,w):
    t=doc.add_table(rows=0,cols=len(h)); t.style="Table Grid"; t.autofit=False
    for i,row in enumerate([h]+rows):
        assert len(row)==len(h),row
        r=t.add_row(); pr=r._tr.get_or_add_trPr(); pr.append(OxmlElement("w:cantSplit"))
        if i==0: pr.append(OxmlElement("w:tblHeader"))
        for j,v in enumerate(row):
            c=r.cells[j]; c.width=Inches(w[j]); q=c.paragraphs[0]; q.paragraph_format.space_after=Pt(1); x=q.add_run(v); x.font.size=Pt(9.5)
            if i==0 or (len(rows)<=8 and i<len(rows)): q.paragraph_format.keep_with_next=True
            if i==0: x.bold=True; x.font.color.rgb=RGBColor(255,255,255); shade(c,"1F4E79")
            elif j==0: x.bold=True
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
N=[0]
def fig(f,c,w=9.6):
    N[0]+=1; p=doc.add_paragraph(); p.alignment=AL.CENTER; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(2); p.add_run().add_picture(f"{IMG}/{PATHS[f]}.png",width=Inches(w))
    d=p._p.find(".//"+qn("wp:docPr")); d.set("descr",c)
    p=doc.add_paragraph(); p.alignment=AL.CENTER; r=p.add_run(f"Figure {N[0]}. {c}"); r.italic=True; r.font.size=Pt(9.5)
def code(t):
    p=doc.add_paragraph(); p.paragraph_format.left_indent=Inches(.2); p.paragraph_format.keep_together=True; r=p.add_run(t); r.font.name="Consolas"; r.font.size=Pt(9)
    e=OxmlElement("w:shd"); e.set(qn("w:val"),"clear"); e.set(qn("w:fill"),"F3F4F6"); p._p.get_or_add_pPr().append(e)

doc.add_heading("Architecture Overview",0); P("Multimodal AI Government Document Retrieval").runs[0].bold=True
P("This system answers plain-language questions about government documents. An administrator uploads PDF, DOCX or TXT files. The system extracts their text, using OCR and a vision model where a page needs it, and stores it as searchable vectors. When a user asks a question, the ten closest passages are sent to Google Gemini, which must answer from those passages and cite them. Every question, answer and retrieved passage is logged, so a user's rating can be traced to the evidence behind the answer.")
P("The design is based on the source code and a read-only inspection of the two local databases on 31 December 2026. The application was not run end to end for this document.")
P("Contents").runs[0].bold=True; p=P(""); fld(p,'TOC \\o "1-1" \\h \\z \\u')

H("1. System architecture",1,True)
P("The application is a single Flask process with five layers. It runs on the local machine, apart from the two Gemini models and two display scripts that the user page loads from a public CDN.")
fig("01_layered_architecture","Layers, modules and data stores",9.2)
H("1.1 HTTP interface",2,True)
tab(["Route","Input","Success","Errors"],[
["GET /, /admin, /user","None","HTML page","No login check on any page"],
["POST /login","JSON: id, password","200 with role; the browser then redirects","401 wrong credentials"],
["POST /admin/process","Multipart file field: document","200 with status, chunks_created, hash","400 bad file, 409 filename exists, 500 processing failed or no text found"],
["POST /user/query","JSON: query","200 with interaction_id and result","400 empty query, 500 anything else"],
["POST /feedback","JSON: interaction_id, is_helpful, comment","200 saved","400 bad input, unknown ID or already rated; 500 unexpected"]],[1.9,2.5,2.6,2.6])
H("1.2 Models and libraries",2)
tab(["Purpose","Choice","Runs","Used by"],[
["Answer generation","gemini-3.1-flash-lite","Google API","llm_engine.py"],
["Image and page understanding","gemini-3.7-flash, up to 3 attempts","Google API","vision_processor.py"],
["Embeddings","paraphrase-multilingual-MiniLM-L12-v2, 384 dimensions","Local","embedding_model.py"],
["OCR","Tesseract through pytesseract, default language settings","Local","ocr_processor.py"],
["Language detection","langdetect","Local","language_detector.py"],
["PDF and DOCX reading","PyMuPDF, python-docx","Local","pdf_loader.py, docx_loader.py"],
["Vector search","ChromaDB, HNSW index, L2 distance","Local","vector_store.py, retriever.py"],
["Interaction log","SQLite","Local","feedback_store.py"]],[2.2,3.8,1.2,2.4])

H("2. Document ingestion",1,True)
P("Ingestion has two separate duplicate checks. app.py rejects a filename that already exists. admin_pipeline.py then compares the content hash. While the original file is on disk, the first check always wins on the web page. The skipped and updated outcomes are reached only by calling process_document() directly, or by uploading again after the file has been removed from the folder.")
fig("02_ingestion_flow","Ingestion flow with every exit",9.2)
H("2.1 PDF page routing",2,True)
P("Each PDF page is routed on its own, so one document can mix all three paths. This keeps API calls to the pages that need them.")
fig("03_pdf_page_routing","How each PDF page is classified and read",9.2)
H("2.2 From page to vector",2,True)
P("Metadata is attached early and copied at every step. That is how an answer can name its source file and page.")
fig("04_data_transformation","How one record changes shape on its way into ChromaDB")
B("PDF:||one record per page, so a chunk never crosses a page boundary.","DOCX:||one record per non-empty paragraph. Tables are not read, because the loader only visits paragraphs.","TXT:||one record for the whole file, read as UTF-8.")

H("3. Question answering",1,True)
fig("05_query_sequence","Query sequence, from question to rendered answer",9.2)
H("3.1 What the model is told",2,True)
P("prompt_builder.py assembles one prompt from fixed rules, the question, the detected language and ten evidence blocks. Each block carries an evidence ID, the source file with its page or paragraph, the chunk ID and the text.")
B("Grounding:||use only the supplied context, and say so when the answer is not there.","Relevance:||judge each chunk separately and ignore those that only share a topic.","Language:||reply in the detected language. Thirteen language codes are mapped to names.","Arithmetic:||show the full calculation, with units.","Format:||return only a JSON object in the shape below.")
H("3.2 Response contract",2)
code('{\n  "response_language": "English",\n  "direct_answer":  { "text": "..." },\n  "key_findings":   [ { "text": "...", "evidence_ids": ["E001", "E003"] } ],\n  "evidence_ids":   ["E001", "E003"]\n}')
P("user_pipeline.py adds three fields: citation_list, query and language. citation_list maps each cited evidence ID to its full chunk. IDs that were never supplied are dropped, so the source list can only show passages that were really retrieved. This proves that a source exists, not that it supports the sentence citing it.")
P("Evidence IDs are positions in one result list. E001 refers to a different chunk in every query. The permanent reference is chunk_id.")
H("3.3 In the browser",2)
P("user.html shows the direct answer, then each finding with links to its source cards. Model text is converted from Markdown and sanitised with DOMPurify before display.")

H("4. Feedback design",1,True)
P("Feedback answers two questions: was the answer useful, and if not, which passages led to it? The interaction is saved before the answer is shown, so the rating only needs to carry an ID.")
fig("06_feedback_sequence","Feedback sequence, from click to stored row",8.7)
H("4.1 Behaviour of the two buttons",2,True)
tab(["Step","Helpful","Not helpful"],[
["Click","Sends immediately","Opens a dialog; nothing is sent yet"],
["Extra detail","None, comment is null","Seven reason checkboxes and a comment of up to 500 characters, all optional"],
["Stored rating","is_helpful = 1","is_helpful = 0"],
["Stored comment","NULL","\"Reasons: ...\" and \"Comment: ...\" on separate lines, or NULL"],
["On success","Thank-you message; both buttons stay disabled","Same, and the dialog closes"],
["On failure","Error shown; buttons enabled again for a retry","Same"]],[1.6,3.6,4.4])
P("The reasons are: incorrect information, incomplete answer, irrelevant answer, missing source or evidence, difficult to understand, outdated information, and other.")
H("4.2 Where each rule is enforced",2)
tab(["Rule","Browser","app.py","feedback_store.py","SQLite"],[
["Interaction ID is valid","Buttons disabled without one","Positive integer","","Foreign key"],
["Rating is true or false","Fixed by button","Boolean only","Boolean only","CHECK 0 or 1"],
["One rating per answer","Buttons disabled after success","","Turns the database error into a message","UNIQUE"],
["Comment length","500 characters typed","Must be text","Trimmed, cut to 1000, blank becomes NULL",""]],[1.9,2.2,1.6,2.5,1.4])
H("4.3 Learning from feedback",2)
P("No code reads the feedback yet, so ratings do not change retrieval or answers. The schema already supports useful analysis. This query lists the documents cited most often in answers rated not helpful:")
code("SELECT json_extract(c.metadata, '$.document_name') AS document,\n       COUNT(DISTINCT f.interaction_id)            AS bad_answers\nFROM feedback f\nJOIN interaction_chunks c ON c.interaction_id = f.interaction_id\nWHERE f.is_helpful = 0 AND c.is_cited = 1\nGROUP BY document\nORDER BY bad_answers DESC;")
P("At the time of inspection there were 14 ratings on 38 answers: 9 helpful and 5 not helpful. That is too few to draw conclusions from.")

H("5. Database design",1,True)
P("Data lives in three places. SQLite holds the history of what was asked and answered. ChromaDB holds the searchable content. The original files stay on disk.")
H("5.1 SQLite: feedback.db",2)
fig("07_database_er","Entity-relationship diagram of feedback.db",9.0)
P("The tables are created at startup if missing. An interaction and all its chunks are written in one transaction, so a failed save leaves no partial record.")
H("Reasons for the design",2,True)
tab(["Decision","Reason","Cost"],[
["All ten retrieved chunks are stored, not only the cited ones","Shows whether a bad answer came from poor retrieval or poor use of good evidence","Ten rows per question"],
["Chunk text and metadata are copied","Old answers can be reviewed after a document changes or is removed","Repeated text; the file grows with every query"],
["The answer is one JSON value","Keeps exactly what the user saw","Findings cannot be queried as rows without JSON functions"],
["Feedback is a separate table","Most answers have no rating, and an answer never needs updating","One join"],
["Reasons are stored inside the comment","No extra table needed","Counting reasons means parsing text"],
["No user column","The application has no user accounts","Ratings cannot be grouped by person"]],[3.1,3.7,2.8])
P("Indexes: SQLite creates one for each UNIQUE rule. The one on (interaction_id, chunk_rank) also serves lookups of all chunks for an interaction. There is no index on created_at or chunk_id.")
H("5.2 ChromaDB: government_documents",2)
P("Each entry has an ID, the chunk text, a 384-number embedding and the metadata below. Distance is squared L2, where lower means closer. It is not a percentage or a 0-to-1 score: logged values run from about 8.6 to 27.1.")
tab(["Metadata field","Present for","Meaning"],[
["document_id *","All","File stem plus 12 characters from a hash of the file path"],
["document_name *, document_path *, document_type *","All","Filename, full path, and pdf, docx or txt"],
["text_source *","All","pdf_text, ocr+image_vision, pdf_text+page_vision, docx_text or txt_text"],
["document_hash","All","SHA-256 of the file content, used to detect changes"],
["source_modified_time","All","File modified time, in Unix seconds"],
["page_number, page_type","PDF","Page, and text, image or complex"],
["has_images, image_count, drawing_count","PDF","What the page classifier counted"],
["paragraph_number","DOCX","Position in the document"]],[3.6,1.2,4.8])
P("* Required. The write is refused if one is missing.")
P("Current contents: 444 chunks from 9 documents. The seven PDFs give 239 (145 from complex pages, 76 from text pages, 18 from image pages), the TXT file 155 and the DOCX file 50.")
H("5.3 How the stores connect",2,True)
fig("08_cross_store_links","Links between files, vectors and history")
tab(["Event","File","ChromaDB","SQLite"],[
["Upload a new document","Added","Chunks added","No change"],
["Ask a question","No change","Read only","1 interaction and up to 10 chunks added"],
["Rate an answer","No change","No change","1 feedback row added"],
["Run delete_document.py","Stays on disk","Chunks removed by path","History kept"],
["Delete the file by hand","Removed","Chunks remain and still appear in answers","History kept"],
["Delete an interaction","No change","No change","Its chunks and rating are deleted too, if foreign keys are switched on"]],[2.3,1.5,2.9,2.9])

H("6. Known gaps and recommended fixes",1,True)
P("Ordered by impact. Each one was found in the code or the stored data.")
tab(["Gap","Evidence and effect","Fix"],[
["No access control","Login compares fixed admin/admin and user/user values and only redirects. Every page and API works without signing in.","Flask sessions, hashed passwords, and a role check on each route"],
["A failed upload cannot be retried","The file is saved before processing and is not removed on failure, so the next attempt gets 409. echap01-1-2_1.pdf is on disk with no vectors. The cause was not recorded, but the web page would now refuse it.","Save to a temporary name, then move into place after success"],
["Documents cannot be updated on the web","The filename check runs before the content hash check, so the old file must first be removed by hand.","Let the hash check decide, or add a Replace option"],
["Vectors are tied to the folder path","All 444 stored paths point to an earlier Sem-7 project folder. Processing the same files here would create duplicates, not replacements.","Use a path relative to the project, then re-index once"],
["Fragile answer parsing","Plain json.loads() on the model reply. A code fence or stray sentence gives a 500, and nothing is logged to SQLite.","Request JSON output from the Gemini API with a schema, and retry once"],
["Weak matches are still used","The ten nearest chunks are always sent, however distant.","Set a distance limit from the logged data, and consider reranking"],
["Very small chunks","DOCX chunks average 85 characters because each paragraph stands alone. The chunker can also add a tail that only repeats the previous chunk: a 1000-character page gives chunks of 1000 and 150.","Merge short paragraphs, and stop once a chunk reaches the end of the text"],
["DOCX tables are ignored","The loader reads paragraphs only, so tabular content is lost without warning.","Read tables as well"],
["Private data in logs and Git","Questions and answers are stored unencrypted with no expiry. Database files are now ignored by Git, but an earlier copy with 11 logged interactions remains in the Git history.","Set a retention period; decide whether to clean the history"],
["Development settings","debug=True, and page content is printed to the console.","Turn debug off outside development; use logging levels"]],[2.0,4.7,2.9])

H("7. Module reference",1,True)
P("app.py is in the project root. Other application modules are under src/, in the folder shown.")
tab(["Module","Responsibility"],[
["app.py","Routes, upload checks, JSON responses, startup of the feedback database"],
["ingestion: admin_pipeline.py","Runs ingestion and decides processed, updated, skipped or empty"],
["ingestion: readers/pdf_loader.py, digitization/page_classifier.py","Route each page and combine its text sources"],
["ingestion/digitization: ocr_processor.py, vision_processor.py","Tesseract OCR; Gemini image and page descriptions with retries"],
["ingestion/readers: docx_loader.py, txt_loader.py","Paragraph records; whole-file record"],
["ingestion/preparation: cleaner.py, chunker.py","Tidy whitespace; cut text into overlapping chunks"],
["ingestion/preparation: ingestion_utils.py","Content hash and path-based document ID"],
["indexing: embedding_model.py","Loads MiniLM once and encodes text in batches"],
["indexing: vector_store.py","ChromaDB connection, metadata checks, upsert and prune"],
["generation: user_pipeline.py","Runs a query, maps citations and saves the interaction"],
["retrieval: language_detector.py, retriever.py","Detect query language; fetch the top ten chunks"],
["generation: prompt_builder.py, llm_engine.py","Build the prompt; call Gemini and parse its JSON"],
["feedback: feedback_store.py","SQLite schema, save_interaction and save_feedback"],
["ingestion/catalogue: get_directory_documents.py","Lists files for the admin page. It reads the folder, not ChromaDB, so unindexed files also appear"],
["scripts/index_maintenance","Command-line maintenance tools"],
["archive/superseded_code","Backups and an older console client. caller.py expects a previous response format"]],[3.9,5.7])
doc.save(OUT)
