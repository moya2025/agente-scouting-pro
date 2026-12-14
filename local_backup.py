import sqlite3
import tempfile
import zipfile
import json
from pathlib import Path
from contextlib import closing
from scouting_runtime import safe_file,sha256

def backup_sqlite(source,destination):
    source=safe_file(source)
    destination=Path(destination).absolute()
    if destination.exists() or destination.is_symlink():raise ValueError("Destination exists")
    with tempfile.TemporaryDirectory() as d:
        snapshot=Path(d)/"database.sqlite"
        with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as src, closing(sqlite3.connect(snapshot)) as dst:
            src.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("Invalid snapshot")
        manifest={"format":1,"sha256":sha256(snapshot),"bytes":snapshot.stat().st_size}
        with zipfile.ZipFile(destination,"x",compression=zipfile.ZIP_DEFLATED) as z:
            z.write(snapshot,"database.sqlite")
            z.writestr("manifest.json",json.dumps(manifest))
    return manifest

def verify_backup(path):
    with zipfile.ZipFile(safe_file(path)) as z:
        if sorted(z.namelist())!=["database.sqlite","manifest.json"]:raise ValueError("Invalid archive entries")
        if z.getinfo("manifest.json").file_size>4096 or z.getinfo("database.sqlite").file_size>2_000_000_000:raise ValueError("Archive exceeds limits")
        manifest=json.loads(z.read("manifest.json"))
        import hashlib
        h=hashlib.sha256();n=0
        with z.open("database.sqlite") as f:
            while chunk:=f.read(1024*1024):h.update(chunk);n+=len(chunk)
        if manifest!={"format":1,"sha256":h.hexdigest(),"bytes":n}:raise ValueError("Integrity mismatch")
        return manifest
