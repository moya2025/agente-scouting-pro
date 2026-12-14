"""Bounded deterministic DAG executor. Model plans are untrusted data."""
import json
import sqlite3
import time
import uuid
from scouting_runtime import filter_minutes

def execute(plan, dataset, audit_db):
    if not isinstance(plan,list) or not 1<=len(plan)<=12:
        raise ValueError("Invalid plan size")
    ids=set()
    for step in plan:
        if not isinstance(step,dict) or set(step)!={"id","tool","minimum","depends"}:
            raise ValueError("Invalid step schema")
        if not isinstance(step["id"],str) or not step["id"] or step["id"] in ids:
            raise ValueError("Invalid step ID")
        if step["tool"]!="filter_minutes" or type(step["minimum"]) is not int or not 0<=step["minimum"]<=100000:
            raise ValueError("Tool or arguments denied")
        if not isinstance(step["depends"],list) or any(not isinstance(d,str) or d not in ids for d in step["depends"]):
            raise ValueError("Dependencies must precede step")
        ids.add(step["id"])
    run=str(uuid.uuid4())
    db=sqlite3.connect(audit_db)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS runs (run TEXT, step TEXT, status TEXT, detail TEXT, ts REAL)")
        results={}
        for step in plan:
            try:
                result=filter_minutes(dataset,step["minimum"])
                results[step["id"]]=result
                status="ok"
                detail=json.dumps({"count":result["count"],"source_sha256":result["source_sha256"]})
            except (OSError,ValueError) as e:
                status="error";detail=type(e).__name__
            db.execute("INSERT INTO runs VALUES (?,?,?,?,?)",(run,step["id"],status,detail,time.time()))
            db.commit()
            if status=="error":
                return {"run_id":run,"status":"partial","results":results}
        return {"run_id":run,"status":"ok","results":results}
    finally:
        db.close()
