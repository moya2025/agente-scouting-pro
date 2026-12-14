import json
import math
import subprocess
from pathlib import Path
from scouting_runtime import safe_file,sha256

def probe(source):
    source=safe_file(source)
    result=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(source)],capture_output=True,text=True,timeout=60,check=True)
    metadata=json.loads(result.stdout)
    if not any(s.get("codec_type")=="video" for s in metadata.get("streams",[])):
        raise ValueError("No video stream")
    return {"sha256":sha256(source),"metadata":metadata}

def export_clip(source,destination,start,end):
    source=safe_file(source)
    destination=Path(destination).absolute()
    if destination.exists() or destination.is_symlink() or destination.suffix.lower()!=".mp4":
        raise ValueError("Destination must be new MP4")
    if not all(isinstance(t,(int,float)) and math.isfinite(t) for t in (start,end)) or not 0<=start<end or end-start>600:
        raise ValueError("Invalid interval")
    meta=probe(source)
    duration=float(meta["metadata"]["format"]["duration"])
    if end>duration:raise ValueError("Interval exceeds media")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-ss",str(start),"-i",str(source),"-t",str(end-start),"-map","0:v:0","-map","0:a?","-c:v","libx264","-c:a","aac",str(destination)],capture_output=True,timeout=600,check=True)
    if sha256(source)!=meta["sha256"]:raise RuntimeError("Source changed")
    return {"original":meta["sha256"],"clip":probe(destination),"start":start,"end":end}
