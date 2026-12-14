"""Local-first runtime bootstrap. No paid provider or network download."""
import argparse
import csv
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

def safe_file(path):
    p = Path(path).absolute()
    for part in (p, *p.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError("Symbolic link or junction rejected")
    if not p.is_file() or p.stat().st_nlink != 1:
        raise ValueError("Expected regular, non-hardlinked file")
    return p

def sha256(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def import_model(source, workspace, license_name):
    source = safe_file(source)
    if not license_name.strip():
        raise ValueError("Declare model license before import")
    with source.open("rb") as f:
        if f.read(4) != b"GGUF":
            raise ValueError("Expected GGUF file")
    digest = sha256(source)
    models = Path(workspace) / "models"
    models.mkdir(parents=True, exist_ok=True)
    target = models / (digest + ".gguf")
    if target.exists():
        if sha256(safe_file(target)) != digest:
            raise ValueError("Existing model hash mismatch")
    else:
        fd, tmp = tempfile.mkstemp(dir=models)
        os.close(fd)
        try:
            shutil.copyfile(source, tmp)
            if sha256(tmp) != digest:
                raise ValueError("Model changed during import")
            os.replace(tmp, target)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    record = {"name": source.name, "sha256": digest, "file": target.name,
              "bytes": target.stat().st_size, "license_declared": license_name,
              "compatibility": "unverified", "inference": "NOT RUN"}
    atomic_json(models / (digest + ".json"), record)
    return record

def filter_minutes(path, minimum):
    if type(minimum) is not int or not 0 <= minimum <= 100000:
        raise ValueError("Invalid minimum")
    p = safe_file(path)
    rows, skipped = [], 0
    with p.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not {"player", "minutes"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV requires player and minutes columns")
        for i, row in enumerate(reader):
            if i >= 1000000:
                raise ValueError("Row limit exceeded")
            try:
                minutes = int(row["minutes"])
                if minutes < 0:
                    raise ValueError()
            except (TypeError, ValueError):
                skipped += 1
                continue
            if minutes >= minimum:
                rows.append({"player": row["player"], "minutes": minutes})
    return {"status": "ok", "source_sha256": sha256(p), "minimum": minimum,
            "count": len(rows), "unknown_or_invalid_minutes": skipped, "players": rows}

GRAMMAR = r'''root ::= "{" ws "\"tool\"" ws ":" ws "\"filter_minutes\"" ws "," ws "\"minimum\"" ws ":" ws integer ws "}"
integer ::= "0" | [1-9] [0-9]? [0-9]? [0-9]? [0-9]? [0-9]?
ws ::= [ \t\n\r]*'''

def parse_call(text):
    call = json.loads(text)
    if not isinstance(call, dict) or set(call) != {"tool", "minimum"} or call["tool"] != "filter_minutes":
        raise ValueError("Unregistered tool or invalid arguments")
    if type(call["minimum"]) is not int or not 0 <= call["minimum"] <= 100000:
        raise ValueError("Invalid minimum")
    return call

def local_chat(question, data, model, binary, timeout=120):
    # Explicit trusted binary and model supplied by operator, never chosen by LLM.
    model = safe_file(model)
    binary = safe_file(binary)
    if not 1 <= timeout <= 600:
        raise ValueError("Invalid timeout")
    prompt = ("Select the minimum minutes requested in the user question. "
              "Return only the JSON tool call. Use only explicit numeric thresholds. "
              "User question: " + json.dumps(question, ensure_ascii=False))
    result = subprocess.run([str(binary), "-m", str(model), "-ngl", "0",
                             "-n", "80", "--temp", "0", "--no-display-prompt",
                             "--grammar", GRAMMAR, "-p", prompt],
                            capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=timeout, shell=False)
    if result.returncode:
        raise RuntimeError("Local inference failed; no external fallback")
    call = parse_call(result.stdout.strip())
    return filter_minutes(data, call["minimum"])

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    m = sub.add_parser("import-model")
    m.add_argument("file"); m.add_argument("--workspace", required=True); m.add_argument("--license", required=True)
    f = sub.add_parser("filter-minutes")
    f.add_argument("csv"); f.add_argument("--minimum", required=True, type=int)
    c = sub.add_parser("chat")
    c.add_argument("question"); c.add_argument("--csv", required=True)
    c.add_argument("--model", required=True); c.add_argument("--binary", required=True)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "doctor":
            result = {"python": sys.version.split()[0], "cpu_threads": os.cpu_count(),
                      "llama_cli": shutil.which("llama-cli"), "ffmpeg": shutil.which("ffmpeg"),
                      "free_bytes": shutil.disk_usage(".").free,
                      "cloud_fallback": False, "os_network_isolation": "not enforced"}
        elif args.cmd == "import-model":
            result = import_model(args.file, args.workspace, args.license)
        elif args.cmd == "filter-minutes":
            result = filter_minutes(args.csv, args.minimum)
        else:
            result = local_chat(args.question, args.csv, args.model, args.binary)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
