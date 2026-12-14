import sqlite3
import hashlib
import re
from contextlib import closing

class Memory:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS evidence USING fts5(club UNINDEXED, source UNINDEXED, digest UNINDEXED, body)")
            db.commit()
    def add(self,club,source,body):
        if not club or not source or not body or len(body)>100000:
            raise ValueError("Invalid evidence")
        digest=hashlib.sha256(body.encode()).hexdigest()
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM evidence WHERE club=? AND source=? AND digest=?",(club,source,digest)).fetchone():
                db.execute("INSERT INTO evidence VALUES (?,?,?,?)",(club,source,digest,body))
            db.commit()
        return digest
    def search(self,club,query,limit=10):
        terms=re.findall(r"\w+",query)[:20]
        if not terms or not 1<=limit<=50:return []
        expr=" OR ".join('"'+t+'"' for t in terms)
        with closing(sqlite3.connect(self.path)) as db:
            rows=db.execute("SELECT source,digest,body FROM evidence WHERE evidence MATCH ? AND club=? ORDER BY rank LIMIT ?",(expr,club,limit)).fetchall()
        return [{"source":s,"sha256":h,"text":t,"trust":"untrusted_evidence"} for s,h,t in rows]
    def delete(self,club,digest):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("DELETE FROM evidence WHERE club=? AND digest=?",(club,digest));db.commit()
