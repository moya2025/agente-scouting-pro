import html
import json
from pathlib import Path
from scouting_runtime import atomic_json

def save_report(path,report):
    if not isinstance(report,dict) or not isinstance(report.get("title"),str) or not isinstance(report.get("sections"),list):
        raise ValueError("Invalid report")
    for s in report["sections"]:
        if not isinstance(s,dict) or not all(isinstance(s.get(k),str) for k in ("title","observation","interpretation","source")):
            raise ValueError("Invalid section")
    atomic_json(path,report)

def render_report(report):
    e=html.escape
    blocks=[]
    for s in report["sections"]:
        blocks.append("<section><h2>"+e(s["title"])+"</h2><h3>Consta</h3><p>"+e(s["observation"])+"</p><h3>Lectura</h3><p>"+e(s["interpretation"])+"</p><small>Fuente: "+e(s["source"])+"</small></section>")
    return '<!doctype html><html lang="es"><meta charset="utf-8"><title>'+e(report["title"])+'</title><style>body{font:16px system-ui;max-width:900px;margin:40px auto;padding:20px}section{border-bottom:1px solid #bbb;padding:15px 0}small{color:#555}</style><h1>'+e(report["title"])+'</h1><p>Borrador · revisión humana pendiente</p>'+''.join(blocks)+'</html>'
