import json
from pathlib import Path
from local_data import ingest

def catalog():
    return json.loads((Path(__file__).parent/"knowledge"/"football_sources.json").read_text(encoding="utf-8"))["sources"]

def select_source(source_id):
    for source in catalog():
        if source["id"]==source_id:return source
    raise ValueError("Unknown source")

def import_authorized(source_id,path,workspace,permission_reference):
    source=select_source(source_id)
    if not isinstance(permission_reference,str) or not permission_reference.strip():
        raise PermissionError("Record permission for local analytical use")
    if source["access"] in {"restricted","reference_only"}:
        raise PermissionError("Source requires separate rights review before agent ingestion")
    result=ingest(path,workspace)
    return {"source":source_id,"permission_declared":permission_reference,"profile":result,
            "network_used":False,"rights_verified":False}
