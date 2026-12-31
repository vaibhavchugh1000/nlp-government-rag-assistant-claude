# Draws all 19 diagrams. Usage: python figs4.py <output folder>. Asserts stop the run if any text would overflow its box.
import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"figs3.py"),encoding="utf-8").read().replace("PDF: per page (Figure 5)","PDF: per page (next figure)")
exec(src)
PL="Dashed border or green label: does not exist yet"
def tag(d,x,y,t="NEW",c="green"):
    w=d.tw(t,F(15,True))+14; d.rect(x,y,w,22,C[c],None,5); d.text(x+w/2,y+11,t,15,True,"white")

# 12 target containers
d=D(1600,905); dashrect(d,260,10,1010,850,"Document Retrieval System, target")
d.box(10,60,215,97,"Administrator",["uploads, reviews"],"orange"); d.box(10,190,215,97,"User",["asks, rates"],"orange")
d.box(300,50,430,137,"Web pages",["login, admin, user, feedback review","scripts served locally, not from a CDN","language selector, job progress"],"purple")
d.line([(225,108),(300,108)]); d.line([(225,238),(262,238),(262,150),(300,150)])
d.box(300,265,560,187,"Web application",["Flask behind Waitress, HTTPS in front","session login and role check on every route","query: rewrite, detect, retrieve, prompt, validate","errors as JSON codes, timings logged","GET /health"],"blue")
d.line([(515,187),(515,265)],"HTTPS, JSON",(515,226))
d.box(940,265,300,162,"Ingestion worker",["separate process","takes one job at a time","check, extract, embed, index","retry without re-upload"],"blue"); tag(d,1180,240)
d.line([(860,340),(940,340)]); d.text(900,320,"job row",18,fill=GREY)
d.box(940,50,300,137,"Conversation state",["last 5 turns, per login session","in memory, expires after 30 min","never written to disk"],"blue"); tag(d,1180,25)
d.line([(860,285),(895,285),(895,118),(940,118)])
d.box(940,490,300,112,"Local tools",["Tesseract, Indian languages","malware scanner"],"blue"); d.line([(1090,427),(1090,490)]); 
d.box(290,690,290,112,"data/documents/",["files, moved into place","only after checks pass"],"green"); d.box(615,690,290,112,"vector_db/chroma/",["token-sized chunks,","relative paths"],"green"); d.box(940,690,300,112,"app.db  (SQLite)",["feedback.db plus users,","documents, jobs, reviews"],"green")
d.line([(435,452),(435,690)],"read",(435,560)); d.line([(760,452),(760,690)],"search",(760,560))
d.line([(840,452),(840,470),(918,470),(918,645),(1000,645),(1000,690)]); d.text(918,600,"log, rate",18,fill=GREY,bg="white")
d.line([(1240,346),(1256,346),(1256,665),(1180,665),(1180,690)]); d.line([(1180,665),(850,665),(850,690)]); d.line([(850,665),(530,665),(530,690)])
d.box(300,510,110,72,"config",["1 file"],"grey"); tag(d,365,488)
d.line([(355,452),(355,510)],head=False)
d.box(1310,265,280,137,"Google Gemini API",["text: JSON output mode","vision","retry, then clear error"],"grey"); d.line([(1240,300),(1310,300)])
d.line([(860,400),(885,400),(885,455),(1450,455),(1450,402)])
d.box(1310,560,280,137,"Evaluation suite",["golden question set","runs from the command line","not part of the live system"],"orange"); tag(d,1530,535); 
d.line([(1310,630),(1275,630),(1275,745),(1240,745)],dash=True)
d.text(800,885,"NEW: does not exist today  ·  Other boxes exist and change as described  ·  Dashed line: used only for testing",18,fill=GREY)
d.save("12_target_containers")

# 13 ingestion states
d=D(1600,620)
def st(x,y,w,t,l,c="blue"): d.box(x,y,w,36+25*len(l)+16,t,l,c)
X=[10,335,660,985,1310]; W=280
st(X[0],60,W,"queued",["file in a temporary folder","job row created, HTTP 202"],"grey"); st(X[1],60,W,"checking",["size, file type, malware","compare content hash"]); st(X[2],60,W,"awaiting approval",["administrator confirms the","source is official"],"orange"); st(X[3],60,W,"extracting",["page counter updated","text, OCR or vision"]); st(X[4],60,W,"indexing",["embed all chunks first,","then upsert and prune"])
for i in range(4): d.line([(X[i]+W,108),(X[i+1],108)])
for i,t in((0,""),(1,"pass"),(2,"")): 
    if t: d.text(X[i]+W+22,90,t,17,fill=GREY)
st(X[1],290,W,"rejected",["reason shown, file deleted","unsafe, too large, duplicate"],"red"); d.line([(475,152),(475,290)],"fail",(475,222))
d.line([(800,152),(800,250),(575,250),(575,290)]); d.text(700,250,"declined",18,fill=GREY,bg="white")
st(X[3],290,W,"failed",["error and page stored","file kept for retry"],"red"); d.line([(1125,152),(1125,290)],"error",(1125,222)); d.line([(1360,152),(1360,250),(1215,250),(1215,290)]); d.text(1290,250,"error",18,fill=GREY,bg="white")
st(X[4],290,W,"ready",["visible to users","chunk count stored"],"green"); d.line([(1470,152),(1470,290)],"done",(1470,222))
st(X[2],290,W,"empty",["no text found","shown as a warning"],"red"); d.line([(1020,152),(1020,220),(870,220),(870,290)]); d.text(945,220,"no text",18,fill=GREY,bg="white")
d.line([(1125,382),(1125,430),(150,430),(150,152)]); d.text(640,430,"administrator presses Retry: same file, new job, no re-upload",18,fill=GREY,bg="white")
st(X[4],490,W,"deleted",["chunks and file removed","old answers keep their copy"],"grey"); d.line([(1500,382),(1500,490)],"Delete",(1500,455))
d.line([(1310,340),(1290,340),(1290,560),(60,560),(60,152)]); d.text(640,560,"Replace: a new file for the same document; the old version stays searchable until indexing",18,fill=GREY,bg="white")
d.save("13_ingestion_states")

# 14 follow-up
d=seq(1600,[("user.html","orange"),("app.py","purple"),("Session state","green"),("user_pipeline","blue"),("Gemini text","grey"),("ChromaDB","green"),("feedback.db","green")],[
("->",0,1,"What documents do they need?"),("self",1,"check login and role"),("->",1,2,"get last 5 turns"),("-->",2,1,"turns of this session"),("->",1,3,"question + turns"),
("frame","Only when earlier turns exist"),("->",3,4,"rewrite as a full question",1),("-->",4,3,"standalone question",1),("self",3,"What documents do farmers need to register for PM-KISAN?",1),("end",),
("->",3,5,"search with the standalone question"),("-->",5,3,"passages; none close enough: say not found"),("->",3,4,"prompt with evidence, JSON output mode"),("-->",4,3,"JSON answer"),("self",3,"validate shape and evidence IDs; retry once if invalid"),
("->",3,6,"save question, rewritten question, answer, chunks, timings"),("-->",3,1,"answer"),("->",1,2,"append turn, drop the oldest"),("-->",1,0,"answer, with the interpreted question shown")],step=46)
d.save("14_followup_sequence")

# 15 target ER
d=D(1600,1010)
def tb(x,y,w,t,c,rows,new=False):
    h=36+len(rows)*28+10; d.rect(x,y,w,h,"white",C[c]); d.rect(x,y,w,36,C[c],C[c]); d.d.rectangle([x*K,(y+22)*K,(x+w)*K,(y+36)*K],fill=C[c]); d.text(x+w/2,y+18,t+("  (new)" if new else ""),20,True,"white")
    for i,(k,n,no) in enumerate(rows):
        yy=y+54+i*28; nw=n.startswith("+"); n=n.lstrip("+")
        if nw: d.d.rectangle([(x+3)*K,(yy-14)*K,(x+w-3)*K,(yy+14)*K],fill=T["green"])
        d.text(x+8,yy,k,15,True,C[c],"lm"); d.text(x+44,yy,n,18,True,a="lm",fill=C["green"] if nw else INK); assert d.tw(n,F(18,True))<175,n; assert d.tw(no,F(16))<w-232,(no,d.tw(no,F(16)),w); d.text(x+224,yy,no,16,fill=GREY,a="lm")
    return y+h
tb(10,20,480,"users","orange",[("PK","id","integer"),("","username","unique"),("","password_hash","salted hash"),("","role","user or admin"),("","created_at","UTC")],True)
tb(10,300,480,"documents","green",[("PK","document_id","from relative path"),("","relative_path","unique"),("","content_hash","unique, SHA-256"),("","state","see ingestion states"),("","source_url","where it was published"),("FK","approved_by","users.id, nullable"),("","chunk_count","integer"),("","updated_at","UTC")],True)
tb(10,680,480,"ingestion_jobs","green",[("PK","id","integer"),("FK","document_id","cascade delete"),("","state","see ingestion states"),("","pages_done","of pages_total"),("","error","code and page, nullable"),("","started_at","UTC"),("","finished_at","UTC, nullable")],True)
tb(570,20,480,"interactions","blue",[("PK","id","integer"),("","question","as typed"),("","answer","full JSON"),("","retrieval_top_k","integer"),("","created_at","UTC"),("FK","+user_id","nullable, cleared on expiry"),("","+search_query","rewritten question"),("","+language","reply language"),("","+outcome","ok, not_found or error"),("","+model_versions","JSON"),("","+retrieval_ms","integer"),("","+generation_ms","integer"),("","+total_ms","integer")])
tb(570,560,480,"interaction_chunks","blue",[("PK","id","integer"),("FK","interaction_id","cascade delete"),("","chunk_id","copied, no foreign key"),("","chunk_rank","1 = closest"),("","chunk_text","copied"),("","distance","squared L2"),("","metadata","JSON"),("","is_cited","0 or 1")])
tb(1130,20,460,"feedback","purple",[("PK","id","integer"),("FK","interaction_id","unique"),("","is_helpful","0 or 1"),("","comment","free text only"),("","created_at","UTC")])
tb(1130,300,460,"feedback_reasons","purple",[("PK","feedback_id","also a foreign key"),("PK","reason_code","one of seven codes")],True)
tb(1130,500,460,"feedback_reviews","purple",[("PK","feedback_id","also a foreign key"),("","failure_type","see section 6.6"),("","action","what was changed"),("FK","reviewed_by","users.id"),("","reviewed_at","UTC")],True)
L=lambda p,a,b,pa,pb:(d.line(p,head=False),d.text(*pa,a,18,True,a="lm"),d.text(*pb,b,18,True,a="lm"))
L([(250,206),(250,300)],"1","0..*",(258,220),(258,286)); L([(250,570),(250,680)],"1","1..*",(258,584),(258,666))
L([(490,110),(570,110)],"1","0..*",(495,95),(528,95)); L([(810,430),(810,560)],"1","0..*",(818,446),(818,546)); L([(1050,110),(1130,110)],"1","0..1",(1055,95),(1090,95))
L([(1360,206),(1360,300)],"1","0..*",(1368,220),(1368,286))
L([(1130,180),(1090,180),(1090,590),(1130,590)],"1","0..1",(1096,196),(1094,574))
d.note(570,850,1020,["Green rows are new columns on an existing table. Existing rows keep NULL in them.","The version number is kept in PRAGMA user_version, so each change is one numbered migration script.","users also links to feedback_reviews.reviewed_by and documents.approved_by (lines left out for clarity)."],"grey")
d.save("15_target_er")

# 16 test levels
d=D(1600,640)
lv=[("6  Acceptance","report cases TC-01 to TC-14, by a person, in the browser","before each demo or release","real","orange"),
("5  Answer quality","golden questions: grounding, citations, language, not found","model, prompt or chunking change","real, recorded","purple"),
("4  Retrieval","golden questions: Recall@10, Precision@10, MRR","model, chunking or index change","none","purple"),
("3  API and security","Flask test client: status codes, roles, hostile uploads","every push","fake","blue"),
("2  Integration","upload to vector to answer, on temporary stores","every push","fake","blue"),
("1  Unit","chunker, classifier, cleaner, IDs, feedback rules","every push","not used","green")]
d.text(500,24,"Level and what it checks",19,True,GREY); d.text(1210,24,"When it runs",19,True,GREY); d.text(1500,24,"Gemini",19,True,GREY)
for i,(t,w,wh,g,c) in enumerate(lv):
    y=50+i*88; ww=640+i*64; x=500-ww/2
    d.rect(x,y,ww,76,T[c],C[c]); d.text(500,y+24,t,20,True,C[c]); assert d.tw(w,F(18))<ww-20,w; d.text(500,y+52,w,18)
    d.text(1210,y+38,wh,18); d.text(1500,y+38,g,18)
d.line([(1015,48),(1015,575)],head=False,c="#D1D5DB") if False else None
d.text(800,606,"Lower levels are fast, free and run most often. Retrieval is tested without the language model, so a wrong answer can be traced to its cause.",18,fill=GREY)
d.save("16_test_levels")

# 17 evaluation pipeline
d=D(1600,560); X=[10,340,670,1000,1330]; W=260
d.box(X[0],40,W,187,"Golden set",["question, language","expected document, page","answer passage","reference answer","category"],"orange")
d.box(X[1],40,W,187,"Fixed corpus",["report's 10 test files","plus Hindi and scanned","files, indexed once with","recorded settings"],"green")
d.box(X[2],40,W,187,"Retrieval run",["top 10 per question","no language model","Recall@10, MRR","Precision@10"],"blue")
d.box(X[3],40,W,187,"Answer run",["same retrieved passages","Gemini, 3 repeats","answers saved to file"],"blue")
d.box(X[4],40,W,187,"Scoring",["automatic: citations,","language, not found","two people: correct,","supported"],"purple")
for i in range(4): d.line([(X[i]+W,133),(X[i+1],133)])
d.box(340,330,590,137,"Where did it go wrong?",["answer text missing from the index: extraction","in the index, not in the top 10: retrieval or chunking","in the top 10, answer wrong: prompt or model"],"red")
d.box(1000,330,590,137,"Result record",["scores next to: commit, models, top-k, chunk size,","corpus size, hardware, date, repeats","compared with the last accepted baseline"],"green")
d.line([(1460,227),(1460,330)]); d.line([(1000,398),(930,398)]); d.line([(340,398),(140,398),(140,227)]); d.text(200,420,"add failed cases",18,fill=GREY,bg="white")
d.text(800,525,"Retrieval and answers are scored separately, as both project reports ask.",18,fill=GREY)
d.save("17_evaluation_pipeline")

# 18 feedback loop
d=D(1600,430); X=[10,415,820,1225]; W=360
d.box(X[0],20,W,137,"1  Collect",["not-helpful rating","reason codes and comment","evidence already logged"],"orange")
d.box(X[1],20,W,137,"2  Review",["admin page lists open cases","question, answer, 10 passages","shown side by side"],"purple")
d.box(X[2],20,W,137,"3  Classify",["extraction, retrieval, context,","prompt, generation, or","source out of date"],"blue")
d.box(X[3],20,W,137,"4  Correct",["one targeted change, for the","cause found, for example","re-run OCR or resize chunks"],"blue")
for i in range(3): d.line([(X[i]+W,88),(X[i+1],88)])
d.box(X[3],260,W,112,"5  Prove",["run the golden set, compare","with the baseline"],"green"); d.line([(1405,157),(1405,260)])
d.box(X[2],260,W,112,"6  Accept or undo",["keep it only if no measure","drops beyond the margin"],"green"); d.line([(1225,316),(1180,316)])
d.box(X[1],260,W,112,"7  Remember",["the case joins the golden set","so it cannot return unseen"],"orange"); d.line([(820,316),(775,316)])
d.line([(415,316),(190,316),(190,157)]); d.text(190,240,"close the case",18,fill=GREY,bg="white")
d.text(800,408,"A person approves every change. Nothing retrains or edits itself.",18,fill=GREY)
d.save("18_feedback_loop")

# 19 roadmap
d=D(1600,520); X=[10,412,814,1216]; W=374
R_=[("Stage 1: correct and measure","green",["restore Gemini access","API and integration tests","token-sized chunks, re-index","relative paths, retry after failure","valid JSON answers, error codes","timings logged","golden set and first baseline"]),
("Stage 2: promised features","blue",["follow-up questions in a session","Hindi OCR, language choice","replace and delete documents","DOCX tables","feedback review page"]),
("Stage 3: safe to share","purple",["accounts, roles, sessions","upload checks, malware scan","source approval step","background worker, progress","production server, HTTPS","backup, retention"]),
("Later: research","grey",["adaptive context size","keyword plus vector search","reranking","layout-aware tables","digital signature checks"])]
for x,(t,c,l) in zip(X,R_): d.box(x,20,W,245,t,l,c)
for i in range(3): d.line([(X[i]+W,142),(X[i+1],142)])
ex=[["Exit: all level 1 to 3 tests pass","and the baseline is recorded"],["Exit: TC-08 to TC-14 pass","and no score fell"],["Exit: no open high risk","in section 11"],["Each idea must beat","the baseline to be kept"]]
for x,l,c in zip(X,ex,("green","blue","purple","grey")): d.note(x,300,W,l,c); d.line([(x+W/2,265),(x+W/2,300)],head=False)
d.note(10,410,1578,["If the system will be shown to people outside the team, do the accounts and upload checks of Stage 3 first.","No dates are given: the team should add them from the project calendar."],"orange")
d.save("19_roadmap")
