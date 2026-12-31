# API and integration checks behind the 'Result today' column (section 10.5). Gemini is faked; uses empty stores in the current folder. Run ONLY from a copy of the project code, never the real project folder.
import os,io,sys,json,time,re
os.environ["GEMINI_API_KEY"]="dummy"; os.environ["HF_HUB_OFFLINE"]="1"
sys.path.insert(0,os.getcwd())
import contextlib
buf=io.StringIO(); res=[]
def ck(i,ok,note=""): res.append((i,ok,note))
from types import SimpleNamespace as N
import app as A, admin_pipeline as AP, llm_engine as L, vision_processor as V, user_pipeline as U, feedback_store as FS, vector_store as VS, sqlite3
print("DB",os.path.abspath(str(FS.DB_PATH)),"start count",VS.collection.count())
assert "iso" in os.path.abspath(str(FS.DB_PATH)) and VS.collection.count()==0
class M:
    def __init__(s,seq): s.seq=list(seq); s.n=0; s.last=None
    def generate_content(s,**k):
        s.n+=1; s.last=k; x=s.seq.pop(0) if len(s.seq)>1 else s.seq[0]
        if isinstance(x,Exception): raise x
        return N(text=x)
def text(x): L.client=N(models=M(x)); return L.client.models
def vis(x): V.client=N(models=M(x)); return V.client.models
V.time=N(sleep=lambda s:None)
good=json.dumps({"response_language":"English","direct_answer":{"text":"a"},"key_findings":[{"text":"f","evidence_ids":["E001","E099"]}],"evidence_ids":["E001","E099"]})
c=A.app.test_client(); post=lambda u,j:c.post(u,json=j)
def up(name,data): return c.post("/admin/process",data={"document":(io.BytesIO(data),name)},content_type="multipart/form-data")
def rows(t):
    k=sqlite3.connect(FS.DB_PATH); n=k.execute(f"select count(*) from {t}").fetchone()[0]; k.close(); return n
with contextlib.redirect_stdout(buf):
    text([good])
    r=post("/user/query",{"query":"hello there friend"}); ck("query on empty index",r.status_code,r.json)
    for p in("/","/admin","/user"): ck("GET "+p+" no login",c.get(p).status_code)
    ck("login admin",post("/login",{"id":"admin","password":"admin"}).status_code); ck("login bad",post("/login",{"id":"admin","password":"x"}).status_code)
    ck("query empty",post("/user/query",{"query":"  "}).status_code); ck("query non-string",post("/user/query",{"query":5}).status_code)
    ck("upload none",c.post("/admin/process").status_code); ck("upload exe",up("a.exe",b"x").status_code)
    r=up("scheme.txt",("The pension scheme pays 3000 rupees each month to farmers above 60 years. "*30).encode()); ck("upload txt",r.status_code,(r.json or {}).get("result")); n=VS.collection.count(); ck("vectors",n)
    ck("same again",up("scheme.txt",b"x").status_code,VS.collection.count())
    r=up("copy.txt",("The pension scheme pays 3000 rupees each month to farmers above 60 years. "*30).encode()); ck("same content other name",r.status_code,(r.json["result"]["status"],VS.collection.count()))
    p=A.DOCUMENTS_DIR/"scheme.txt"; r=AP.process_document(p); ck("reprocess unchanged",r["status"],r["chunks_created"])
    p.write_text("The pension age is now 65.",encoding="utf-8"); r=AP.process_document(p); ck("reprocess changed",r["status"],(r["chunks_created"],r["stale_chunks_removed"],VS.collection.count()))
    r=up("blank.txt",b"   "); ck("empty txt",r.status_code,(p.parent/"blank.txt").exists()); ck("empty retry",up("blank.txt",b"now has text").status_code)
    ck("fake pdf (exe bytes named pdf)",up("fake.pdf",b"MZ\x90 not a pdf").status_code,(p.parent/"fake.pdf").exists())
    ck("traversal",up("../../evil.txt",b"text here ok").status_code,((p.parent/"evil.txt").exists(),sorted(x.name for x in p.parent.iterdir())))
    ck("non-utf8 txt",up("latin.txt","caf\xe9 r\xe9sum\xe9".encode("latin-1")).status_code)
    ck("Hindi filename",up("योजना.txt",b"abc text").status_code)
    ck("20 MB upload accepted (no limit)",A.app.config.get("MAX_CONTENT_LENGTH"))
    m=text([good]); r=post("/user/query",{"query":"What is the pension age for farmers in the scheme?"}); j=r.json; ck("query ok",r.status_code,(j.get("interaction_id"),list(j["result"]["citation_list"])))
    e=j["result"]["citation_list"]["E001"]; ck("server path sent to browser",os.path.isabs(e["metadata"]["document_path"]))
    n0=rows("interactions")
    text(["```json\n"+good+"\n```"]); r=post("/user/query",{"query":"What is the pension age?"}); ck("fenced json",r.status_code,rows("interactions")-n0)
    text(["sorry"]); ck("prose",post("/user/query",{"query":"What is the pension age?"}).status_code)
    m=text([RuntimeError("503")]); ck("gemini down",post("/user/query",{"query":"What is the pension age?"}).status_code,m.n)
    text([json.dumps({"response_language":"English"})]); ck("missing fields",post("/user/query",{"query":"What is the pension age?"}).status_code)
    text([json.dumps({"response_language":"English","direct_answer":{"text":"a"},"key_findings":[{"text":"f","evidence_ids":["E001"]}],"evidence_ids":[]})]); r=post("/user/query",{"query":"What is the pension age?"}); ck("finding cites but top-level list empty",r.status_code,r.json["result"]["citation_list"])
    i=j["interaction_id"]
    ck("fb ok",post("/feedback",{"interaction_id":i,"is_helpful":True}).status_code); ck("fb dup",post("/feedback",{"interaction_id":i,"is_helpful":False}).status_code)
    ck("fb unknown",post("/feedback",{"interaction_id":9999,"is_helpful":True}).status_code); ck("fb str",post("/feedback",{"interaction_id":i,"is_helpful":"yes"}).status_code); ck("fb bool id",post("/feedback",{"interaction_id":True,"is_helpful":True}).status_code)
    m=vis([RuntimeError("503"),RuntimeError("503"),"desc"]); ck("vision 2 fails then ok",V.analyse_image(b"x","p","image/png"),m.n)
    m=vis([RuntimeError("503")])
    try: V.analyse_image(b"x","p","image/png"); ck("vision always fails","no raise")
    except RuntimeError: ck("vision always fails","raised",m.n)
    # docx with table
    import docx; d=docx.Document(); d.add_paragraph("Fees are listed below."); t=d.add_table(1,2); t.cell(0,0).text="Passport"; t.cell(0,1).text="Rs 1500"; d.save("t.docx")
    from src.ingestion.readers.docx_loader import load_docx; ck("docx table text",any("1500" in r["text"] for r in load_docx("t.docx")))
    from src.ingestion.digitization.ocr_processor import ocr_image; ck("ocr sample",repr(ocr_image(open("ocr_test_image.png","rb").read())[:200]))
    # mixed pdf with vision mocked
    import pymupdf; from src.ingestion.readers.pdf_loader import load_pdf
    d=pymupdf.open(); d.new_page().insert_text((72,72),"Native text page"); g=d.new_page(); g.insert_image(pymupdf.Rect(50,50,500,300),filename="ocr_test_image.png"); g=d.new_page(); g.insert_text((72,72),"mixed"); g.insert_image(pymupdf.Rect(50,100,500,300),filename="ocr_test_image.png"); d.save("m.pdf"); d.close()
    m=vis(["VISION"]); rs=load_pdf("m.pdf"); ck("pdf routing",[(x["page_number"],x["page_type"],x["text_source"]) for x in rs],m.n)
    # prompt injection marker present unfenced
    from src.retrieval.language_detector import detect_language as dl
    for q in["pension age","What documents do they need?","eligibility","PM-KISAN क्या है?","नमस्कार, योजनेसाठी पात्रता काय आहे?","இந்த திட்டத்திற்கு தகுதி என்ன?"]: ck("lang "+ascii(q)[:40],[dl(q) for _ in range(6)])
    from src.retrieval.retriever import retrieve_documents
    t0=time.time(); [retrieve_documents("pension age",10) for _ in range(20)]; ck("retrieve avg s (tiny index)",round((time.time()-t0)/20,3))
for r in res: print(*[ascii(x) if not isinstance(x,(int,)) else x for x in r],sep=" | ")
