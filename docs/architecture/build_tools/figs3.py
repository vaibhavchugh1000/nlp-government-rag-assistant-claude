# Draws the current-state diagrams (01 to 11) with Pillow. Run figs4.py instead; it includes this file.
import os, sys, math
from diagram_folders import PATHS
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; K=2
INK="#1F2937"; GREY="#4B5563"
C=dict(blue="#1F4E79",green="#2E7D4F",orange="#B45309",purple="#6B3FA0",grey="#5B6472",red="#A32A2A")
T=dict(blue="#EDF3FA",green="#EAF5EE",orange="#FFF5E8",purple="#F4EFFB",grey="#F3F4F6",red="#FCEEEE")
_f={}
def F(s,b=False):
    return _f.setdefault((s,b),ImageFont.truetype("C:/Windows/Fonts/"+("arialbd" if b else "arial")+".ttf",s*K))
class D:
    def __init__(s,w,h): s.w,s.h=w,h; s.i=Image.new("RGB",(w*K,h*K),"white"); s.d=ImageDraw.Draw(s.i)
    def tw(s,t,f): return s.d.textlength(t,font=f)/K
    def text(s,x,y,t,size=20,b=False,fill=INK,a="mm",bg=None):
        f=F(size,b); w=s.tw(t,f); x0=x-w/2 if a[0]=="m" else (x-w if a[0]=="r" else x)
        assert x0>=0 and x0+w<=s.w,("off canvas",t)
        if bg: s.d.rectangle([(x0-5)*K,(y-size*.62)*K,(x0+w+5)*K,(y+size*.62)*K],fill=bg)
        s.d.text((x*K,y*K),t,font=f,fill=fill,anchor=a)
    def rect(s,x,y,w,h,fill,out=None,r=9,lw=2):
        s.d.rounded_rectangle([x*K,y*K,(x+w)*K,(y+h)*K],radius=r*K,fill=fill,outline=out,width=lw*K)
    def box(s,x,y,w,h,title,lines=(),c="blue",left=False,size=19):
        s.rect(x,y,w,h,T[c],C[c]); s.rect(x,y,w,36,C[c],C[c]); s.d.rectangle([x*K,(y+22)*K,(x+w)*K,(y+36)*K],fill=C[c])
        assert s.tw(title,F(20,True))<=w-12,("title too wide",title); s.text(x+w/2,y+18,title,20,True,"white")
        n=len(lines); lh=25; assert 36+n*lh+8<=h,("too tall",title)
        y0=y+36+(h-36-n*lh)/2+lh/2
        for k,l in enumerate(lines):
            assert s.tw(l,F(size))<=w-14,("line too wide",title,l,s.tw(l,F(size)),w)
            s.text(x+10 if left else x+w/2,y0+k*lh,l,size,a="lm" if left else "mm")
    def note(s,x,y,w,lines,c="orange",h=None):
        h=h or len(lines)*25+16; s.rect(x,y,w,h,T[c],C[c],4,1)
        y0=y+(h-len(lines)*25)/2+12
        for k,l in enumerate(lines):
            assert s.tw(l,F(19))<=w-12,("note too wide",l); s.text(x+w/2,y0+k*25,l,19)
    def line(s,p,label=None,at=None,head=True,dash=False,c=GREY,a="mm"):
        q=[(x*K,y*K) for x,y in p]
        for (x1,y1),(x2,y2) in zip(q,q[1:]):
            L=math.hypot(x2-x1,y2-y1); 
            if not dash: s.d.line([x1,y1,x2,y2],fill=c,width=2*K); continue
            t=0
            while t<L:
                e=min(t+8*K,L); s.d.line([x1+(x2-x1)*t/L,y1+(y2-y1)*t/L,x1+(x2-x1)*e/L,y1+(y2-y1)*e/L],fill=c,width=2*K); t+=14*K
        if head:
            (x1,y1),(x2,y2)=q[-2:]; L=math.hypot(x2-x1,y2-y1); u,v=(x2-x1)/L,(y2-y1)/L; z=12*K; g=6*K
            s.d.polygon([(x2,y2),(x2-u*z-v*g,y2-v*z+u*g),(x2-u*z+v*g,y2-v*z-u*g)],fill=c)
        if label: s.text(*at,label,18,fill=GREY,bg="white",a=a)
    def save(s,n): p=f"{OUT}/{PATHS[n]}.png"; os.makedirs(os.path.dirname(p),exist_ok=True); s.i.save(p,dpi=(300,300)); print(n)

# 1 ------------------------------------------------ layers
d=D(1600,890)
for y,h,a,b,c in[(8,112,"Presentation","browser","orange"),(140,130,"Web","Flask","purple"),(300,200,"Application","Python modules","blue"),(540,130,"Models","local + API","grey"),(730,140,"Storage","local disk","green")]:
    d.rect(8,y,1584,h,T[c],None,8); d.text(20,y+h/2-12,a,20,True,C[c],"lm"); d.text(20,y+h/2+14,b,17,fill=C[c],a="lm")
for x,w,t,l in[(200,400,"login.html","sign-in, redirect by role"),(620,440,"admin.html","upload form, document list"),(1080,500,"user.html","question, answer, sources, feedback")]: d.box(x,20,w,86,t,[l],"orange")
d.box(200,152,1380,106,"app.py  (127.0.0.1:5000)",["Pages:  GET /   ·   GET /admin   ·   GET /user","API:  POST /login   ·   POST /admin/process   ·   POST /user/query   ·   POST /feedback"],"purple")
for x in(400,840,1330): d.line([(x,106),(x,152)])
d.box(200,320,600,165,"Ingestion: src/ingestion",["pdf_loader  ·  docx_loader  ·  txt_loader","page_classifier  ·  ocr_processor  ·  vision_processor","cleaner  ·  chunker  ·  ingestion_utils","embedding_model  ·  vector_store"])
d.box(840,320,430,165,"Query: src/generation, src/retrieval",["language_detector","retriever  (embedding_model)","prompt_builder","llm_engine"])
d.box(1350,320,230,165,"feedback_store.py",["save_interaction","save_feedback"])
for x in(500,1055,1465): d.line([(x,258),(x,320)])
d.line([(1270,410),(1350,410)]); d.text(1310,392,"log",17,fill=GREY)
d.box(200,552,225,106,"Tesseract",["OCR, local"],"grey"); d.box(455,552,220,106,"Gemini vision",["gemini-3.7-flash"],"grey")
d.box(705,552,225,106,"MiniLM-L12-v2",["384-d, local"],"grey"); d.box(960,552,310,106,"Gemini text",["gemini-3.1-flash-lite"],"grey")
for x in(312,565,752,885,1115): d.line([(x,485),(x,552)])
d.box(200,745,400,112,"data/documents/",["original PDF, DOCX, TXT","saved by app.py, read by loaders"],"green")
d.box(630,745,400,112,"ChromaDB",["vector_db/chroma","collection government_documents"],"green")
d.box(1180,745,400,112,"SQLite: feedback.db",["interactions, interaction_chunks,","feedback"],"green")
d.line([(440,745),(440,485)]); d.line([(690,485),(690,745)]); d.line([(945,745),(945,485)]); d.line([(1465,485),(1465,745)])
d.text(440,705,"read",18,fill=GREY,bg="white"); d.text(690,705,"upsert, prune",18,fill=GREY,bg="white"); d.text(945,705,"top 10",18,fill=GREY,bg="white"); d.text(1465,705,"insert",18,fill=GREY,bg="white")
d.save("03_components")

# 2 ------------------------------------------------ ingestion
d=D(1600,900); X=[20,420,820,1220]; W=360
d.box(X[0],10,W,112,"1  Choose file",["admin.html checks extension","POST /admin/process (multipart)"],"orange")
d.box(X[1],10,W,112,"2  Validate upload",["file present, secure_filename","extension is PDF, DOCX or TXT"],"purple")
d.box(X[2],10,W,112,"3  Filename taken?",["looks in data/documents/","compares name, not content"],"purple")
d.box(X[3],10,W,112,"4  Save file",["data/documents/<name>","then process_document()"],"purple")
d.box(X[1],190,W,72,"HTTP 400",["bad or missing file"],"red"); d.box(X[2],190,W,72,"HTTP 409",["duplicate filename"],"red")
for i in range(3): d.line([(X[i]+W,66),(X[i+1],66)])
d.text(1200,46,"no",18,fill=GREY); d.line([(600,122),(600,190)],"invalid",(600,152)); d.line([(1000,122),(1000,190)],"yes",(1000,152))
d.line([(1400,122),(1400,330)])
d.box(X[3],330,W,112,"5  Fingerprint",["SHA-256 of file content","look up document_path in Chroma"])
d.box(X[2],330,W,112,"6  Same hash stored?",["compares document_hash of","one existing chunk"])
d.box(X[1],330,W,112,"7  Load by type",["PDF: per page (Figure 5)","DOCX: per paragraph · TXT: whole"])
d.box(X[0],330,W,112,"8  Enrich and clean",["add id, hash, modified time","collapse spaces, drop empty"])
for i in(3,2,1): d.line([(X[i],386),(X[i-1]+W,386)])
d.text(800,366,"no",18,fill=GREY)
d.box(X[2],510,W,97,"Status: skipped",["existing vectors reused","chunks_created = 0"],"grey"); d.line([(1000,442),(1000,510)],"yes",(1000,474))
d.box(X[1],510,W,97,"Status: empty",["no usable text, HTTP 500","old vectors left alone"],"red"); d.line([(300,442),(300,558),(420,558)],"no text",(345,540))
d.box(X[3],510,W,122,"Any exception",["HTTP 500, but the saved file","stays on disk, so a retry with","the same name gets HTTP 409"],"red")
d.line([(120,442),(120,700)])
d.box(X[0],700,W,112,"9  Chunk",["1000 characters, 150 overlap","within one page or paragraph"])
d.box(X[1],700,W,112,"10  Embed",["MiniLM, batches of 64","384 numbers per chunk"],"grey")
d.box(X[2],700,W,112,"11  Upsert",["ChromaDB, batches of 256","same chunk_id is overwritten"],"green")
d.box(X[3],700,W,112,"12  Prune and report",["delete leftover old chunks","status: processed or updated"],"green")
for i in range(3): d.line([(X[i]+W,756),(X[i+1],756)])
d.text(800,858,"Orange: browser  ·  Purple: app.py  ·  Blue: admin_pipeline  ·  Grey: local model or no-op  ·  Green: ChromaDB  ·  Red: error exit",18,fill=GREY)
d.save("04_ingestion_flow")

# 3 ------------------------------------------------ pdf
d=D(1600,755)
d.box(500,10,600,112,"inspect_page()   for every page",["any text?   ·   any embedded images?","number of vector drawings"])
d.line([(800,122),(800,190)]); d.line([(270,155),(1330,155)],head=False); d.line([(270,155),(270,190)]); d.line([(1330,155),(1330,190)])
d.box(20,190,500,112,"text",["text, no images,","fewer than 100 drawings"],"green")
d.box(550,190,500,112,"image",["images, no text,","fewer than 100 drawings"],"orange")
d.box(1080,190,500,112,"complex",["everything else: text with images,","100+ drawings, or a blank page"],"purple")
d.box(20,350,500,132,"Native extraction",["page.get_text()","no API call"],"green")
d.box(550,350,500,132,"Per embedded image",["Tesseract OCR gives the literal text","Gemini vision describes the image","1 API call per image"],"orange")
d.box(1080,350,500,132,"Whole page",["native text, plus page rendered at","200 DPI and read by Gemini vision","1 API call per page"],"purple")
for x in(270,800,1330): d.line([(x,302),(x,350)]); d.line([(x,482),(x,525)],head=False)
d.line([(270,525),(1330,525)],head=False); d.line([(800,525),(800,570)])
d.box(350,570,900,112,"One record per page",["text = native text + OCR text + vision descriptions, joined into one field","text_source:  pdf_text   |   ocr+image_vision   |   pdf_text+page_vision"])
d.text(800,730,"Each vision call is tried up to 3 times, 2 seconds apart. If the third try fails, the whole document fails.",19,fill=GREY)
d.save("05_pdf_page_routing")

# 4 ------------------------------------------------ data shapes
d=D(1600,485); X=[10,413,816,1219]; W=371
A=[("Loader record","blue",["text","page_number (PDF)","paragraph_number (DOCX)","document_id = file stem","document_name, path, type","text_source (PDF)","page_type, has_images (PDF)","image_count, drawing_count (PDF)"]),
("Enriched record","blue",["everything on the left, plus:","document_id = stem + 12 hex","   (SHA-256 of the file path)","document_hash = SHA-256","   (of the file content)","source_modified_time","text_source for DOCX and TXT"]),
("Chunk","purple",["text, at most 1000 characters","chunk_id =","   <document_id>_chunk_0001","all metadata copied from the","record it was cut from"]),
("ChromaDB entry","green",["id = chunk_id","document = chunk text","embedding = 384 floats","metadata = up to 13 fields","   (empty fields are left out)","5 fields are required, or the","   write is refused"])]
for x,(t,c,l) in zip(X,A): d.box(x,60,W,300,t,l,c,left=True)
for i,t in enumerate(["admin_pipeline","chunker","embed + store"]):
    d.line([(X[i]+W,210),(X[i+1],210)]); d.text((X[i]+W+X[i+1])/2,28,t,19,True,GREY); d.line([((X[i]+W+X[i+1])/2,42),((X[i]+W+X[i+1])/2,200)],dash=True,head=False)
d.note(10,410,1580,["Real example of a chunk ID:   Field_Guide_-_1st_Edition_4_1-29_2_89acf722ab18_chunk_0001","The 12 hex characters come from the full file path, so moving the project folder changes every ID."])
d.save("09_data_transformation")

# sequence helper
def seq(w,parts,msgs,step=49,top=70):
    n=len(parts); gap=w/n; X=[gap*(i+.5) for i in range(n)]
    h=top+sum(m[-1] if m[0]=="gap" else step for m in msgs)+30; d=D(w,int(h)); fr=[]; y=top
    for m in msgs:
        if m[0]=="frame": fr.append((y+16,m[1]))
        if m[0]=="end": s,t=fr.pop(); d.rect(8,s,w-16,y+30-s,"#FAFAFA","#9CA3AF",4,1); d.text(20,s+16,t,18,True,GREY,"lm")
        y+=m[-1] if m[0]=="gap" else step
    for x,(t,c) in zip(X,parts):
        d.line([(x,40),(x,h-8)],dash=True,head=False,c="#9CA3AF"); d.rect(x-gap/2+8,4,gap-16,40,C[c],C[c]); assert d.tw(t,F(19,True))<gap-20,t; d.text(x,24,t,19,True,"white")
    y=top
    for m in msgs:
        y+=m[-1] if m[0]=="gap" else step
        if m[0]=="self": x=X[m[1]]; d.line([(x,y-14),(x+30,y-14),(x+30,y+6),(x,y+6)]); d.text(x+40,y-4,m[2],19,a="lm",bg="white" if not (len(m)>3) else "#FAFAFA")
        elif m[0] in("->","-->"): d.line([(X[m[1]],y),(X[m[2]],y)],dash=m[0]=="-->"); d.text((X[m[1]]+X[m[2]])/2,y-14,m[3],19,bg="white" if len(m)<5 else "#FAFAFA")
    return d
# 5
d=seq(1600,[("user.html","orange"),("app.py","purple"),("user_pipeline","blue"),("retriever","blue"),("ChromaDB","green"),("Gemini text","grey"),("feedback_store","green")],[
("->",0,1,"POST /user/query"),("->",1,2,"query text"),("self",2,"detect_language()  (langdetect)"),("->",2,3,"query, top_k=10"),("self",3,"embed query with MiniLM"),("->",3,4,"nearest 10"),("-->",4,3,"chunks, distance"),("-->",3,2,"E001 to E010"),
("self",2,"build_prompt():  rules + evidence + JSON shape"),("->",2,5,"llm_engine sends prompt"),("-->",5,2,"JSON text"),("self",2,"json.loads(), then match cited evidence IDs to chunks"),
("->",2,6,"save_interaction():  question, answer, all 10 chunks"),("-->",6,2,"interaction_id"),("-->",2,1,"id + result"),("-->",1,0,"200 JSON"),("self",0,"render answer, findings and source cards; enable feedback buttons")],step=48)
d.save("06_query_sequence")
# 6
d=seq(1600,[("User","grey"),("user.html","orange"),("app.py","purple"),("feedback_store","blue"),("feedback.db","green")],[
("self",1,"buttons stay disabled until an interaction_id arrives"),
("frame","Helpful"),("->",0,1,"click Helpful",1),("end",),
("frame","Not helpful"),("->",0,1,"click Not helpful",1),("-->",1,0,"open reasons dialog",1),("->",0,1,"reasons + comment",1),("self",1,'join as "Reasons: ..."  and  "Comment: ..."',1),("end",),
("->",1,2,"POST /feedback"),("self",2,"check id is a positive integer, rating is true/false"),("->",2,3,"save_feedback()"),("self",3,"trim, cut to 1000 characters"),("->",3,4,"INSERT"),("-->",4,3,"ok, or IntegrityError"),("-->",3,2,"ok, or ValueError"),("-->",2,1,"200, 400 or 500"),("-->",1,0,"thank you, or error")],step=46)
d.save("07_feedback_sequence")

# 7 ------------------------------------------------ ER
d=D(1600,640)
def tbl(x,y,w,t,c,rows):
    h=36+len(rows)*31+10; d.rect(x,y,w,h,"white",C[c]); d.rect(x,y,w,36,C[c],C[c]); d.d.rectangle([x*K,(y+22)*K,(x+w)*K,(y+36)*K],fill=C[c]); d.text(x+w/2,y+18,t,20,True,"white")
    for i,(k,n,ty,no) in enumerate(rows):
        yy=y+56+i*31
        if i%2: d.d.rectangle([(x+3)*K,(yy-15)*K,(x+w-3)*K,(yy+15)*K],fill=T[c])
        d.text(x+10,yy,k,16,True,C[c],"lm"); d.text(x+56,yy,n,19,True,a="lm"); d.text(x+215,yy,ty,17,fill=GREY,a="lm"); assert d.tw(no,F(17))<w-312,no; d.text(x+304,yy,no,17,fill=GREY,a="lm")
    return h
tbl(10,20,560,"interactions","blue",[("PK","id","INTEGER","auto-increment"),("","question","TEXT","not null"),("","answer","TEXT","not null, full JSON"),("","retrieval_top_k","INTEGER","not null, always 10"),("","created_at","TEXT","not null, UTC ISO 8601")])
tbl(960,20,630,"interaction_chunks","green",[("PK","id","INTEGER","auto-increment"),("FK","interaction_id","INTEGER","not null, cascade delete"),("","chunk_id","TEXT","not null, ChromaDB id"),("","chunk_rank","INTEGER","not null, 1 = closest"),("","chunk_text","TEXT","not null, copy of text"),("","distance","REAL","squared L2, nullable"),("","metadata","TEXT","JSON, nullable"),("","is_cited","INTEGER","0 or 1, default 0")])
tbl(960,380,630,"feedback","purple",[("PK","id","INTEGER","auto-increment"),("FK","interaction_id","INTEGER","not null, UNIQUE, cascade"),("","is_helpful","INTEGER","0 or 1, not null"),("","comment","TEXT","nullable, up to 1000 chars"),("","created_at","TEXT","not null, UTC ISO 8601")])
d.line([(570,110),(960,110)],head=False); d.text(765,90,"has retrieved",19,fill=GREY); d.text(585,92,"1",20,True,a="lm"); d.text(945,92,"0..*",20,True,a="rm")
d.line([(290,221),(290,480),(960,480)],head=False); d.text(625,460,"is rated by",19,fill=GREY); d.text(302,240,"1",20,True,a="lm"); d.text(945,460,"0..1",20,True,a="rm")
d.text(20,540,"Also unique: (interaction_id, chunk_rank)",19,fill=GREY,a="lm"); d.text(20,570,"in interaction_chunks. Foreign keys are enforced",19,fill=GREY,a="lm"); d.text(20,600,"on every connection made by feedback_store.",19,fill=GREY,a="lm")
d.save("10_database_er")

# 8 ------------------------------------------------ cross store
d=D(1600,375)
d.box(10,60,400,190,"File on disk",["data/documents/<name>","full path","content"],"orange")
d.box(600,60,400,190,"ChromaDB chunk",["document_path","document_id  (from path)","document_hash  (from content)","chunk_id"],"green")
d.box(1190,60,400,190,"SQLite interaction_chunks",["chunk_id  (copied)","chunk_text  (copied)","metadata  (copied)","is_cited"],"blue")
d.line([(410,155),(600,155)]); d.text(505,135,"ingestion",19,True,GREY); d.line([(1000,155),(1190,155)]); d.text(1095,135,"each query",19,True,GREY)
d.note(10,300,785,["Link by path only. Deleting a file does not delete its chunks,","and moving the folder breaks the match."]); d.note(805,300,785,["Link by copied text, with no foreign key. Old answers stay","readable even after a document leaves ChromaDB."],"blue")
d.text(800,25,"Three separate stores, with no shared transaction",20,True,GREY)
d.save("11_cross_store_links")

# C4 level 1 --------------------------------------
def dashrect(d,x,y,w,h,t):
    d.line([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],dash=True,head=False); d.text(x+12,y+h-18,t,19,True,GREY,"lm")
d=D(1600,560)
d.box(10,60,340,137,"Administrator",["[Person]","adds documents to the","knowledge base"],"orange"); d.box(10,340,340,137,"User",["[Person]","asks questions, checks sources,","rates answers"],"orange")
d.box(590,170,420,187,"Document Retrieval System",["[Software system]","digitises government documents and","answers questions from them,","with sources"],"blue")
d.box(1240,10,350,137,"Google Gemini API",["[External system]","writes answers, describes","images and pages"],"grey")
d.box(1240,200,350,122,"Hugging Face Hub",["[External system]","supplies the embedding model"],"grey")
d.box(1240,375,350,122,"jsDelivr CDN",["[External system]","supplies two display scripts"],"grey")
d.line([(350,128),(470,128),(470,220),(590,220)]); d.text(470,105,"uploads files",18,fill=GREY)
d.line([(350,408),(470,408),(470,307),(590,307)]); d.text(470,430,"questions, ratings",18,fill=GREY)
d.line([(1010,210),(1125,210),(1125,78),(1240,78)]); d.text(1110,55,"prompts, page images",18,fill=GREY)
d.line([(1010,261),(1240,261)]); d.text(1125,241,"first run only",18,fill=GREY)
d.line([(1010,320),(1125,320),(1125,436),(1240,436)]); d.text(1115,460,"loaded by user's browser",18,fill=GREY)
d.text(800,535,"Orange: people  ·  Blue: the system described here  ·  Grey: outside its control",18,fill=GREY)
d.save("01_c4_context")

# C4 level 2 --------------------------------------
d=D(1600,800); dashrect(d,290,10,940,745,"Document Retrieval System")
d.box(10,30,230,97,"Administrator",["[Person]","uploads"],"orange"); d.box(10,150,230,97,"User",["[Person]","asks and rates"],"orange")
d.box(340,60,420,162,"Web pages",["[HTML, CSS, JavaScript]","login, admin and user pages,","run in the browser"],"purple")
d.line([(240,90),(340,90)]); d.line([(240,195),(340,195)])
d.box(340,310,500,190,"Flask application",["[Python 3.12, one process]","routes, ingestion, query and feedback","modules. MiniLM, ChromaDB and SQLite","all run inside this process"],"blue")
d.line([(550,222),(550,310)],"HTTP, JSON",(550,262))
d.box(930,310,280,112,"Tesseract 5.5",["[Local program]","OCR, English only"],"blue"); d.line([(840,366),(930,366)])
d.box(310,610,280,112,"data/documents/",["[Folder]","original files"],"green"); d.box(620,610,280,112,"vector_db/chroma/",["[ChromaDB files]","chunks and vectors"],"green"); d.box(930,610,280,112,"feedback.db",["[SQLite file]","answers and ratings"],"green")
d.line([(450,500),(450,610)],"save, read",(450,555)); d.line([(700,500),(700,610)],"write, search",(700,555)); d.line([(810,500),(810,530),(1070,530),(1070,610)],"log, rate",(1070,572))
d.box(1310,60,280,112,"jsDelivr CDN",["[External]","marked, DOMPurify"],"grey"); d.line([(760,116),(1310,116)])
d.box(1310,400,280,112,"Google Gemini API",["[External]","text and vision"],"grey"); d.line([(840,455),(1310,455)]); d.text(1130,455,"HTTPS",18,fill=GREY,bg="white")
d.box(1310,570,280,112,"Hugging Face Hub",["[External]","model download"],"grey"); d.line([(840,485),(1265,485),(1265,626),(1310,626)])
d.text(800,780,"Orange: people  ·  Purple: runs in browser  ·  Blue: runs on the server machine  ·  Green: stored data  ·  Grey: external",18,fill=GREY)
d.save("02_c4_containers")

# deployment --------------------------------------
d=D(1600,640); d.rect(10,10,1110,610,"#FAFAFA","#6B7280",8,2); d.text(28,36,"One computer  (developed on Windows 10)",20,True,GREY,"lm")
d.box(40,70,320,137,"Web browser",["login, admin and user pages","opened at 127.0.0.1:5000","same computer only"],"orange")
d.box(480,70,610,212,"Python 3.12 virtual environment",["python app.py: Flask development server, debug on","embedding model held in memory (about 460 MB on disk)","ChromaDB and SQLite as libraries, not separate servers","reads GEMINI_API_KEY from .env","must be started from the project folder"],"blue")
d.line([(360,138),(480,138)]); d.text(420,118,"HTTP",18,fill=GREY)
d.box(40,300,320,112,"Tesseract 5.5",["installed separately, on PATH","language data: English only"],"blue"); d.line([(480,240),(420,240),(420,356),(360,356)])
d.box(40,470,330,122,"data/documents/",["10 files, 6.8 MB"],"green"); d.box(400,470,330,122,"vector_db/chroma/",["444 chunks, 6.3 MB"],"green"); d.box(760,470,330,122,"feedback.db",["38 answers, 0.9 MB"],"green")
d.line([(785,282),(785,420)],head=False); d.line([(205,435),(925,435)],head=False); d.line([(785,420),(785,435)],head=False)
for x in(205,565,925): d.line([(x,435),(x,470)])
d.box(1270,70,320,112,"Google Gemini API",["every question; image and","complex pages at ingestion"],"grey"); d.line([(1090,126),(1270,126)]); d.text(1195,106,"HTTPS",18,fill=GREY)
d.box(1270,230,320,112,"Hugging Face Hub",["embedding model,","downloaded once and cached"],"grey"); d.line([(1090,250),(1270,250)])
d.box(1270,420,320,112,"jsDelivr CDN",["display scripts, fetched by","the browser on the user page"],"grey"); d.line([(200,207),(200,250),(395,250)],head=False) if False else None
d.save("08_deployment")
