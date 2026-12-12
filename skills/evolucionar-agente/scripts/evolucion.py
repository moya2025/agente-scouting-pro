#!/usr/bin/env python3
"""Cambios del agente con propuesta, esquema y confirmación explícita. Nada se aplica solo.

Flujo:
  1. preparar   crea .evolucion/<id>/ con cambio.json y la carpeta propuesta/ (espejo de las rutas a cambiar)
  2. (el agente escribe en propuesta/<ruta> la versión nueva de cada archivo y rellena cambio.json)
  3. propuesta  genera PROPUESTA.md: qué se pidió, qué se entiende, esquema antes/después, impacto,
                diferencias línea a línea y una HUELLA (resumen criptográfico de lo que se va a aplicar)
  4. aplicar    SOLO con --confirmacion SI y la --huella mostrada al usuario. Si la propuesta cambió
                después de enseñarla, la huella no coincide y no se aplica. Hace copia de seguridad,
                aplica, registra en evolucion/REGISTRO.md y valida los archivos de configuración.
  5. deshacer   restaura la copia de seguridad de un cambio aplicado.

Uso:
  python evolucion.py preparar --raiz CARPETA --id min-minutos-600 --titulo "Subir mínimo a 600'" --peticion "texto del usuario"
  python evolucion.py propuesta --raiz CARPETA --id min-minutos-600
  python evolucion.py aplicar   --raiz CARPETA --id min-minutos-600 --confirmacion SI --huella ab12cd34 [--pruebas]
  python evolucion.py deshacer  --raiz CARPETA --id min-minutos-600 --confirmacion SI
  python evolucion.py lista     --raiz CARPETA

--raiz es la carpeta que se modifica: la carpeta del club (cambios sin código) o tu clon del repositorio del agente
(solo configuración del club). Los cambios de código requieren una revisión externa.
"""
import argparse, datetime as dt, difflib, hashlib, json, shutil, subprocess, sys, re
from pathlib import Path

PROTEGIDAS = {"skills/reglas-scouting/SKILL.md", "skills/evolucionar-agente/scripts/evolucion.py"}
# Initial autonomous boundary: only data/configuration changes, not executable code.
PERMITIDAS = {"club/parametros.json", "club/ficha_club.md", "club/botonera_club.json"}

def segura(raiz, rel):
    base = Path(raiz).absolute()
    rel = Path(rel)
    if rel.is_absolute() or any(p in ("..", ".") or ":" in p for p in rel.parts):
        raise SystemExit("Ruta no permitida")
    cur = base
    for p in rel.parts:
        cur = cur / p
        if cur.is_symlink() or getattr(cur, "is_junction", lambda: False)() or (cur.exists() and getattr(cur.lstat(), "st_file_attributes", 0) & 1024):
            raise SystemExit("Enlace no permitido")
    if not cur.resolve().is_relative_to(base.resolve()):
        raise SystemExit("Ruta fuera de la raíz")
    return cur

def ws(raiz, ident):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", ident):
        raise SystemExit("Identificador no permitido")
    return segura(raiz, Path(".evolucion") / ident)

def archivos_propuestos(w):
    base = segura(w, "propuesta")
    if not base.exists():
        return []
    archivos = []
    for p in base.rglob("*"):
        rel = p.relative_to(base)
        segura(base, rel)
        if p.is_file():
            if p.stat().st_nlink != 1: raise SystemExit("Enlace duro no permitido")
            if rel.as_posix() not in PERMITIDAS:
                raise SystemExit("Archivo fuera de la lista permitida: " + rel.as_posix())
            archivos.append(rel)
        elif not p.is_dir():
            raise SystemExit("Tipo de archivo no permitido")
    return sorted(archivos)


def diferencias(raiz, w):
    trozos = []
    for rel in archivos_propuestos(w):
        actual = segura(raiz, rel)
        if actual.exists() and (not actual.is_file() or actual.stat().st_nlink != 1): raise SystemExit("Destino no permitido")
        if rel.suffix == ".json":
            try:
                valor = json.loads(segura(w, Path("propuesta") / rel).read_text(encoding="utf-8"))
                if not isinstance(valor, (dict, list)): raise ValueError("JSON debe ser objeto o lista")
            except ValueError as exc:
                raise SystemExit("Configuración JSON inválida: " + str(exc))
        viejo = actual.read_text(encoding="utf-8").splitlines(keepends=True) if actual.exists() else []
        nuevo = (w / "propuesta" / rel).read_text(encoding="utf-8").splitlines(keepends=True)
        d = "".join(difflib.unified_diff(viejo, nuevo, f"actual/{rel}", f"propuesta/{rel}", n=2))
        trozos.append((rel.as_posix(), "nuevo" if not actual.exists() else ("sin cambios" if not d else "modificado"), d))
    return trozos


def huella(trozos):
    h = hashlib.sha256()
    for rel, est, d in trozos:
        h.update(json.dumps([rel, est, d], ensure_ascii=False).encode("utf-8"))
    return h.hexdigest()


def registrar(raiz, linea):
    reg = segura(raiz, "evolucion/REGISTRO.md")
    reg.parent.mkdir(parents=True, exist_ok=True)
    if not reg.exists():
        reg.write_text("# Registro de cambios del agente\n\nFecha · id · acción · archivos · huella · quién confirmó\n\n", encoding="utf-8")
    with reg.open("a", encoding="utf-8") as f:
        f.write(linea + "\n")


def cmd_preparar(a):
    w = ws(a.raiz, a.id)
    if w.exists(): sys.exit(f"Ya existe {w}. Usa otro --id o bórralo.")
    (w / "propuesta").mkdir(parents=True)
    plantilla = {"id": a.id, "titulo": a.titulo, "peticion_usuario": a.peticion, "interpretacion": "",
                 "nivel": "1 configuración del club (sin código)",
                 "antes": "", "despues": "", "diagrama_mermaid": "flowchart LR\n  A[Antes] --> B[Después]",
                 "impacto": [{"skill": "", "efecto": ""}], "riesgos": [], "como_probar": "", "estado": "borrador",
                 "creado": dt.datetime.now().isoformat(timespec="seconds")}
    segura(w, "cambio.json").write_text(json.dumps(plantilla, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"status": "ok", "summary": f"Preparado {w}", "next_actions": [
        f"Escribe la versión nueva de cada archivo en {w / 'propuesta'}/<ruta relativa a --raiz>",
        f"Rellena {w / 'cambio.json'} (interpretación, antes/después, diagrama, impacto, riesgos, cómo probar)",
        "Ejecuta: evolucion.py propuesta"]}, ensure_ascii=False, indent=1))


def cmd_propuesta(a):
    w = ws(a.raiz, a.id); c = json.loads(segura(w, "cambio.json").read_text(encoding="utf-8"))
    trozos = diferencias(a.raiz, w)
    if not trozos: sys.exit("No hay archivos en propuesta/: no hay nada que proponer.")
    hu = huella(trozos)
    prot = [r for r, _, _ in trozos if r in PROTEGIDAS]
    imp = "\n".join(f"| {i.get('skill', '')} | {i.get('efecto', '')} |" for i in c.get("impacto", []))
    md = [f"# Propuesta de cambio · {c['titulo']}", "",
          f"**Pedido por el usuario:** {c['peticion_usuario']}", "", f"**Lo que entiendo:** {c['interpretacion']}", "",
          f"**Nivel:** {c['nivel']}", "", "## Antes y después", "", f"- **Antes:** {c['antes']}", f"- **Después:** {c['despues']}", "",
          "```mermaid", c["diagrama_mermaid"], "```", "", "## A quién afecta", "", "| Skill o archivo | Efecto |", "|---|---|", imp, "",
          "## Riesgos", ""] + [f"- {r}" for r in c.get("riesgos", [])] + ["", f"## Cómo se prueba\n\n{c.get('como_probar', '')}", "",
          "## Archivos", "", "| Archivo | Estado |", "|---|---|"] + [f"| `{r}` | {e} |" for r, e, _ in trozos]
    if prot:
        md += ["", f"> ⚠️ Toca archivos protegidos ({', '.join(prot)}). Las reglas de verdad, privacidad y menores no se relajan; "
               "solo se aceptan cambios que las refuercen o aclaren."]
    md += ["", "## Diferencias línea a línea", ""] + [f"```diff\n{d}```" for _, e, d in trozos if d] + [
           "", f"**Huella:** `{hu}`", "", "Para aplicar, el usuario debe responder **SÍ** a esta propuesta concreta. "
           "Cualquier otra respuesta (dudas, «vale, pero…», silencio) no aplica nada."]
    segura(w, "PROPUESTA.md").write_text("\n".join(md), encoding="utf-8")
    c["estado"] = "propuesto"; c["huella"] = hu; segura(w, "cambio.json").write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"status": "ok", "summary": f"{len(trozos)} archivos · huella {hu}", "protegidos": prot,
                      "artifacts": [str(segura(w, "PROPUESTA.md"))],
                      "next_actions": ["Enseña PROPUESTA.md y el esquema al usuario y pregunta si lo aplicas",
                                       f"Solo si responde SÍ: evolucion.py aplicar --id {a.id} --confirmacion SI --huella {hu}"]},
                     ensure_ascii=False, indent=1))


def cmd_aplicar(a):
    w = ws(a.raiz, a.id); c = json.loads(segura(w, "cambio.json").read_text(encoding="utf-8"))
    if a.confirmacion.strip().upper() not in ("SI", "SÍ"):
        sys.exit("No aplicado: hace falta --confirmacion SI tras la respuesta explícita del usuario.")
    if c.get("estado") != "propuesto":
        sys.exit(f"No aplicado: el cambio está en estado «{c.get('estado')}». Genera y enseña la propuesta primero.")
    trozos = diferencias(a.raiz, w); hu = huella(trozos)
    if a.huella != hu or c.get("huella") != hu:
        sys.exit(f"No aplicado: la huella no coincide con la propuesta enseñada (actual {hu}, recibida {a.huella}). Si cambió algo, vuelve a generar y enseñar la propuesta.")
    resp = segura(w, "respaldo"); resp.mkdir(exist_ok=False); nuevos = []
    for rel, est, _ in trozos:
        destino = segura(a.raiz, rel)
        if destino.exists():
            segura(resp, rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(destino, segura(resp, rel))
        else:
            nuevos.append(rel)
    registrar(a.raiz, f"- {dt.datetime.now().isoformat(timespec='seconds')} · {a.id} · inicio · {hu}")
    escritos = []
    try:
        for rel, _, _ in trozos:
            destino = segura(a.raiz, rel)
            escritos.append(rel)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(segura(w, Path("propuesta") / rel), destino)
    except (OSError, SystemExit):
        for rel in reversed(escritos):
            destino = segura(a.raiz, rel)
            copia = segura(resp, rel)
            if copia.exists(): shutil.copy2(copia, destino)
            elif destino.exists(): destino.unlink()
        raise
    c.update(estado="aplicado", aplicado=dt.datetime.now().isoformat(timespec="seconds"), nuevos=nuevos, archivos=[str(r) for r, _, _ in trozos])
    segura(w, "cambio.json").write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    registrar(a.raiz, f"- {c['aplicado']} · {a.id} · aplicado · {', '.join(r for r, _, _ in trozos)} · {hu} · usuario (SÍ)")
    res = {"status": "ok", "summary": f"Aplicado {a.id}: {len(trozos)} archivos (copia en {resp})"}
    if a.pruebas:
        reg = Path(__file__).resolve().parents[2] / "evals-agente/scripts/regresion.py"
        reg = reg if reg.is_file() else None
        if not reg:
            cmd_deshacer(a)
            raise SystemExit("No se encuentra la regresión: cambio restaurado")
        if reg:
            try:
                r = subprocess.run([sys.executable, str(reg), "--sin-video", "--sin-navegador"], capture_output=True, text=True, cwd=a.raiz, timeout=600)
            except (OSError, subprocess.TimeoutExpired):
                cmd_deshacer(a)
                raise SystemExit("Regresión no ejecutada: cambio restaurado")
            res["pruebas"] = "pasan" if r.returncode == 0 else "FALLAN"; res["detalle_pruebas"] = r.stdout[-800:]
            if r.returncode != 0:
                cmd_deshacer(a)
                raise SystemExit("Regresión fallida: cambio restaurado")
    print(json.dumps(res, ensure_ascii=False, indent=1))


def cmd_deshacer(a):
    w = ws(a.raiz, a.id); c = json.loads(segura(w, "cambio.json").read_text(encoding="utf-8"))
    if a.confirmacion.strip().upper() not in ("SI", "SÍ"): sys.exit("No deshecho: hace falta --confirmacion SI del usuario.")
    if c.get("estado") != "aplicado": sys.exit("Solo se deshacen cambios aplicados.")
    if not c.get("archivos"): raise SystemExit("Registro de restauración incompatible o incompleto")
    for rel in c["archivos"]:
        if Path(rel).as_posix() not in PERMITIDAS: raise SystemExit("Archivo no permitido")
        destino = segura(a.raiz, rel)
        copia = segura(w, Path("respaldo") / rel)
        if destino.exists() and (not destino.is_file() or destino.stat().st_nlink != 1): raise SystemExit("Destino no permitido")
        if rel not in c.get("nuevos", []) and not copia.is_file(): raise SystemExit("Copia de respaldo ausente")
    for rel in c["archivos"]:
        if Path(rel).as_posix() not in PERMITIDAS: raise SystemExit("Archivo no permitido")
        destino = segura(a.raiz, rel)
        if segura(w, Path("respaldo") / rel).exists(): shutil.copy2(segura(w, Path("respaldo") / rel), destino)
        elif str(rel) in c.get("nuevos", []) and destino.exists(): destino.unlink()
    c["estado"] = "deshecho"; segura(w, "cambio.json").write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    registrar(a.raiz, f"- {dt.datetime.now().isoformat(timespec='seconds')} · {a.id} · deshecho · — · {c.get('huella')} · usuario (SÍ)")
    print(json.dumps({"status": "ok", "summary": f"Deshecho {a.id}"}, ensure_ascii=False))


def cmd_lista(a):
    base = segura(a.raiz, ".evolucion")
    filas = []
    for p in sorted(base.glob("*/cambio.json")) if base.exists() else []:
        c = json.loads(segura(base, p.relative_to(base)).read_text(encoding="utf-8")); filas.append({k: c.get(k) for k in ("id", "titulo", "estado", "huella")})
    print(json.dumps(filas, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("preparar", "propuesta", "aplicar", "deshacer", "lista"):
        s = sub.add_parser(n); s.add_argument("--raiz", required=True)
        if n != "lista": s.add_argument("--id", required=True)
        if n == "preparar": s.add_argument("--titulo", required=True); s.add_argument("--peticion", required=True)
        if n in ("aplicar", "deshacer"): s.add_argument("--confirmacion", required=True)
        if n == "aplicar": s.add_argument("--huella", required=True); s.add_argument("--pruebas", action="store_true")
    a = ap.parse_args()
    {"preparar": cmd_preparar, "propuesta": cmd_propuesta, "aplicar": cmd_aplicar, "deshacer": cmd_deshacer, "lista": cmd_lista}[a.cmd](a)


if __name__ == "__main__":
    main()
