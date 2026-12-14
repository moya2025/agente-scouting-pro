import sqlite3
import time
import subprocess
from contextlib import closing
from scouting_runtime import safe_file,sha256

class Corrections:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS corrections (id INTEGER PRIMARY KEY, club TEXT NOT NULL, original TEXT NOT NULL, correction TEXT NOT NULL, ts REAL NOT NULL, state TEXT NOT NULL CHECK(state IN ('proposed','accepted','rejected')))")
            db.commit()
    def propose(self,club,original,correction):
        if not all(isinstance(s,str) and 0<len(s)<=20000 for s in (club,original,correction)):
            raise ValueError("Invalid correction")
        with closing(sqlite3.connect(self.path)) as db:
            cur=db.execute("INSERT INTO corrections(club,original,correction,ts,state) VALUES(?,?,?,?,?)",(club,original,correction,time.time(),"proposed"))
            db.commit();return cur.lastrowid
    def decide(self,club,ident,accept):
        if type(accept) is not bool:raise ValueError("Explicit decision required")
        with closing(sqlite3.connect(self.path)) as db:
            cur=db.execute("UPDATE corrections SET state=? WHERE club=? AND id=? AND state='proposed'",("accepted" if accept else "rejected",club,ident))
            if cur.rowcount!=1:raise ValueError("Proposal not found or already decided")
            db.commit()
    def accepted(self,club):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT original,correction FROM corrections WHERE club=? AND state='accepted' ORDER BY id",(club,)).fetchall()

def transcribe(audio,model,binary,timeout=600):
    audio,model,binary=map(safe_file,(audio,model,binary))
    r=subprocess.run([str(binary),"-m",str(model),"-f",str(audio),"-l","es","-nt"],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=timeout,check=True)
    return {"text":r.stdout.strip(),"audio_sha256":sha256(audio),"model_sha256":sha256(model),"state":"pending_review"}
