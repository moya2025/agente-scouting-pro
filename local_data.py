import csv
import json
import math
import shutil
import sqlite3
import tempfile
import os
from pathlib import Path
from scouting_runtime import safe_file,sha256,atomic_json

def rows(path):
    p=safe_file(path)
    if p.stat().st_size>100_000_000:raise ValueError("File exceeds initial limit")
    if p.suffix.lower() in (".csv",".tsv"):
        with p.open(encoding="utf-8-sig",newline="") as f:
            yield from csv.DictReader(f,delimiter="\t" if p.suffix.lower()==".tsv" else ",")
    elif p.suffix.lower()==".json":
        data=json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data,list) or not all(isinstance(r,dict) for r in data):raise ValueError("Expected array of objects")
        yield from data
    elif p.suffix.lower()==".jsonl":
        with p.open(encoding="utf-8") as f:
            for line in f:
                r=json.loads(line)
                if not isinstance(r,dict):raise ValueError("Expected object")
                yield r
    else:raise ValueError("Unsupported adapter; explicit mapping required")

def ingest(path,workspace):
    p=safe_file(path);root=Path(workspace)/"bronze";root.mkdir(parents=True,exist_ok=True)
    digest=sha256(p);target=root/(digest+p.suffix.lower())
    if not target.exists():
        fd,tmp=tempfile.mkstemp(dir=root);os.close(fd)
        try:
            shutil.copyfile(p,tmp)
            if sha256(tmp)!=digest:raise ValueError("Source changed")
            os.replace(tmp,target)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    if sha256(safe_file(target))!=digest:raise ValueError("Snapshot corrupted")
    columns={};n=0
    for r in rows(target):
        n+=1
        if n>1_000_000:raise ValueError("Row limit")
        for k,v in r.items():
            if not isinstance(k,str):raise ValueError("Malformed row")
            c=columns.setdefault(k,{"present":0,"types":set(),"examples":[]})
            if v is not None and v!="":
                c["present"]+=1;c["types"].add(type(v).__name__)
                if len(c["examples"])<3:c["examples"].append(str(v)[:100])
    profile={"sha256":digest,"file":target.name,"rows":n,"variables":{}}
    for k,c in columns.items():
        profile["variables"][k]={"original":k,"non_null":c["present"],"null":n-c["present"],
          "observed_types":sorted(c["types"]),"examples":c["examples"],
          "definition":None,"unit":None,"granularity":None,"mapping_status":"needs_review"}
    atomic_json(root/(digest+".profile.json"),profile)
    return profile

def number(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (ValueError,TypeError):return None

def rank(path,metric,minimum=900,group=None,per90=False):
    if minimum<0:raise ValueError("Invalid sample limit")
    if group is None or not all(k in group for k in ("league","season","role")):
        raise ValueError("Declare comparable league, season and role")
    eligible=[]
    for r in rows(path):
        if any(str(r.get(k))!=str(v) for k,v in group.items()):continue
        m=number(r.get("minutes"));v=number(r.get(metric))
        if m is None or m<minimum or m<=0 or v is None:continue
        value=v*90/m if per90 else v
        eligible.append({"player":r.get("player"),"minutes":m,"value":value})
    eligible.sort(key=lambda r:r["value"],reverse=True)
    n=len(eligible)
    from bisect import bisect_left,bisect_right
    vals=sorted(r["value"] for r in eligible)
    for r in eligible:
        v=r["value"];r["percentile"]=100*(bisect_left(vals,v)+bisect_right(vals,v))/(2*n)
    return {"group":group,"n":n,"metric":metric,"per90":per90,"source_sha256":sha256(safe_file(path)),"ranking":eligible}
