# Retrieval pilot (section 10.6): 20 hand-written questions, Recall@10 and MRR. Read-only, but run it on a COPY of vector_db and the retrieval modules.
import sys,os,re,time; sys.path.insert(0,os.getcwd()); os.environ["HF_HUB_OFFLINE"]="1"
from src.retrieval.retriever import retrieve_documents as rt; from src.indexing.vector_store import collection as c
K,P,D,C,I,G,F="PM-KISAN","Press_Release2","doc2021","citizen-charter","ICMR","GUIDELINES_FOR","Field_Guide"
Q=[("How much money does a farmer family get each year under PM-KISAN?",K,r"6,?000"),("In how many instalments is the PM-KISAN benefit paid?",K,r"three (equal )?install?ments"),("Who is not eligible for PM-KISAN?",K,r"shall not be eligible"),("How is a landholder farmer family defined?",K,r"husband, wife and minor"),
("How many users does DigiLocker have?",P,r"13\.7\+? ?crore"),("How many BPO units were set up in Jharkhand?",P,r"Jharkhand\W+18"),("What is MeriPehchaan?",P,r"MeriPehchaan"),
("What is the processing fee for downlinking a TV channel?",C,r"(?s)downlink.*10,?000|10,?000.*downlink"),("What additional ministries were given to Ms. Mamta Varma?",D,r"Mamta Varma"),
("Who can apply to be adjunct faculty at ICMR?",I,r"regular employment"),("How many institutes does ICMR have?",I,r"27 institutes"),
("Why should a government website show ownership information?",G,r"ownership information"),("How can the attack surface of a container image be reduced?",G,r"attack surface"),("What should builders do to understand users?",F,r"personas")]
H=[("पीएम-किसान योजना में किसान परिवार को हर साल कितने पैसे मिलते हैं?",*Q[0][1:]),("पीएम-किसान का लाभ कितनी किस्तों में दिया जाता है?",*Q[1][1:]),("डिजिलॉकर के कितने उपयोगकर्ता हैं?",*Q[4][1:]),("टीवी चैनल डाउनलिंक करने का प्रोसेसिंग शुल्क कितना है?",*Q[7][1:]),("आईसीएमआर में एडजंक्ट फैकल्टी के लिए कौन आवेदन कर सकता है?",*Q[9][1:]),("आईसीएमआर के कितने संस्थान हैं?",*Q[10][1:])]
g=c.get(); allc=list(zip(g["documents"],g["metadatas"]))

from src.indexing.embedding_model import model as em
tk=em.tokenizer; norm=lambda x:" ".join(x.split())
def run(S,n):
    out=[]
    for q,d,rx in S:
        r=rt(q,len(allc)); f=lambda x:d in x["metadata"]["document_name"] and re.search(rx,norm(x["text"]),re.I)
        rk=[i+1 for i,x in enumerate(r) if f(x)]; x=r[rk[0]-1]; t=norm(x["text"]); m=re.search(rx,t,re.I); past=len(tk(t[:m.start()],add_special_tokens=False)["input_ids"])
        out.append((d in r[0]["metadata"]["document_name"],any(d in y["metadata"]["document_name"] for y in r[:10]),rk[0]))
        print(n,S.index((q,d,rx))+1,"doc@1",out[-1][0],"doc@10",out[-1][1],"answer passage ranks",rk[:4],"answer starts at token",past,"of",len(tk(t)["input_ids"]),"chars",len(t),file=sys.stderr)
    N=len(S);k=[o[2] for o in out]; print("==",n,N,"doc@1",sum(o[0] for o in out),"doc@10",sum(o[1] for o in out),"pass@10",sum(x<=10 for x in k),"MRR@10",round(sum(1/x for x in k if x<=10)/N,3),file=sys.stderr)
run(Q,"en");run(H,"hi")
