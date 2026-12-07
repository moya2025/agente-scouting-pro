#!/usr/bin/env python3
"""Validador determinista de informes de scouting (grader de código, patrón eval-harness de ECC).

Uso:
  python validar_informe.py INFORME.pdf|informe.html [--estructura E1..E6] [--csv eventos.csv] [--json]

Comprueba reglas que no necesitan criterio humano (listas editables en config_validador.json): palabras prohibidas, proveedores ocultos, enlaces internos,
afirmaciones de observación presencial, percentiles o radares sin población, fuentes, veredicto, Consta/Lectura,
número de páginas y, si se pasa el CSV del codificador, que los conteos del informe no superen a los del CSV.

Salida (contrato de observación de ECC): status (ok | aviso | error), summary, checks[], next_actions[], artifacts[].
Código de salida: 0 si no hay errores, 1 si hay errores, 2 si no se pudo leer el archivo.
"""
import argparse, csv, html, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

PAGINAS = {"E1": (11, 11), "E2": (1, 3), "E3": (2, 4), "E4": (4, 20), "E5": (3, 20), "E6": (2, 8)}
_CFG = json.loads((Path(__file__).resolve().parent / "config_validador.json").read_text(encoding="utf-8"))
PROHIBIDAS = _CFG.get("prohibidas", [])
OCULTOS = _CFG.get("ocultos", [])
PRESENCIAL = [r"\bvi (el|al|en) (partido|directo)", r"\bpresenci[eé]\b", r"\basist[ií] al partido", r"\bdesde la grada\b", r"\ben el estadio vi\b", r"\blo vimos en directo\b"]
VEREDICTO = r"(?i)\b(A\s*[·:\-–]?\s*Fichar|B\s*[·:\-–]?\s*Seguimiento|C\s*[·:\-–]?\s*Observar|Fichar|Seguimiento|Observar)\b"


def leer(ruta):
    p = Path(ruta)
    if p.suffix.lower() == ".pdf":
        paginas = None
        if shutil.which("pdftotext"):
            txt = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
            paginas = txt.count("\f") or None
        else:
            try:
                from pypdf import PdfReader
                r = PdfReader(str(p)); txt = "\n".join((pg.extract_text() or "") for pg in r.pages); paginas = len(r.pages)
            except Exception as e:  # noqa
                raise RuntimeError(f"No puedo leer el PDF (instala poppler-utils o pypdf): {e}")
        if shutil.which("pdfinfo"):
            m = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout)
            if m: paginas = int(m.group(1))
        return txt, paginas
    raw = p.read_text(encoding="utf-8", errors="replace")
    paginas = len(re.findall(r'class="[^"]*\bpage\b', raw)) or None
    raw = re.sub(r"(?is)<(style|script)[^>]*>.*?</\1>", " ", raw)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return txt, paginas


def norm(s):
    return unicodedata.normalize("NFC", s)


def contexto(txt, m, n=90):
    a, b = max(0, m.start() - n), min(len(txt), m.end() + n)
    return re.sub(r"\s+", " ", txt[a:b]).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo"); ap.add_argument("--estructura", default=""); ap.add_argument("--csv"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        txt, paginas = leer(a.archivo)
    except Exception as e:
        print(json.dumps({"status": "error", "summary": str(e), "checks": [], "next_actions": ["Revisa la ruta o instala poppler-utils"], "artifacts": []}, ensure_ascii=False))
        sys.exit(2)
    txt = norm(txt); low = txt.lower()
    checks = []

    def add(nombre, nivel, ok, detalle, evid=None):
        checks.append({"check": nombre, "nivel": nivel, "resultado": "pasa" if ok else ("falla" if nivel == "error" else "aviso"), "detalle": detalle, "evidencia": evid or []})

    # 1. palabras prohibidas
    hits = [contexto(txt, m) for pat in PROHIBIDAS for m in re.finditer(pat, low)]
    add("palabras_prohibidas", "error", not hits, "Libro de estilo (config_validador.json)", hits[:5])
    # 2. proveedores ocultos y enlaces internos
    hits = [contexto(txt, m) for pat in OCULTOS for m in re.finditer(pat, low)]
    add("proveedores_y_enlaces_internos", "error", not hits, "Sin términos ocultos (config_validador.json) ni enlaces internos", hits[:5])
    # 3. observación presencial (requiere confirmación del usuario)
    hits = [contexto(txt, m) for pat in PRESENCIAL for m in re.finditer(pat, low)
            if not re.search(r"qu[eé] mirar|pr[oó]ximo partido|si se (va|acude)|ficha de observaci", low[max(0, m.start() - 120): m.start()])]
    add("observacion_presencial", "aviso", not hits, "Afirmaciones de visionado en directo: confirmar que el usuario lo hizo", hits[:5])
    # 4. percentiles / radares sin población
    malos = []
    for m in re.finditer(r"percentil|percentile|\btop\s?\d+\s?%", low):
        if re.search(r"\b(no|sin|ni|nunca|ningún|ningun)\b[^.]{0,40}$", low[max(0, m.start() - 45): m.start()]):
            continue  # negación: «no se publican percentiles»
        ventana = low[max(0, m.start() - 300): m.end() + 300]
        if not re.search(r"grupo de comparaci[oó]n|poblaci[oó]n|m[ií]nimo de|≥\s?\d+\s?min|>=\s?\d+\s?min|\d+\s?minutos|misma demarcaci", ventana):
            malos.append(contexto(txt, m))
    add("percentiles_con_poblacion", "error", not malos, "Todo percentil o top % declara su grupo de comparación", malos[:5])
    malos = []
    for m in re.finditer(r"\bradar\b", low):
        ventana = low[max(0, m.start() - 400): m.end() + 400]
        if not re.search(r"escala|1\s?[–-]\s?10|valoraci[oó]n del scout|grupo de comparaci[oó]n|poblaci[oó]n|no se incluye|sin radar|nada de", ventana):
            malos.append(contexto(txt, m))
    add("radar_con_escala", "aviso", not malos, "Radares con escala o población declarada", malos[:5])
    # 5. fuentes
    urls = re.findall(r"https?://[^\s)>\]]+|www\.[^\s)>\]]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|es|org|net|fr|sn|it|de|pt|co\.uk|info|tv)(?:/[^\s)>\]]*)?", txt, re.I)
    urls = [u for u in urls if not re.match(r"^\d", u)]
    tiene_seccion = bool(re.search(r"metodolog[ií]a|fuentes", low))
    add("fuentes", "error" if a.estructura in ("E1", "E4") else "aviso", tiene_seccion and len(urls) >= (3 if a.estructura == "E1" else 1),
        f"Sección de fuentes/metodología y URLs ({len(urls)} encontradas)", urls[:3])
    # 6. veredicto
    add("veredicto", "error" if a.estructura in ("E1", "E2", "E3", "E6") else "aviso", bool(re.search(VEREDICTO, txt)),
        "Veredicto A Fichar / B Seguimiento / C Observar")
    # 7. dato frente a interpretación
    if a.estructura == "E1":
        add("consta_lectura", "error", "consta" in low and "lectura" in low, "Partidos de referencia con Consta y Lectura")
    # 8. páginas
    if a.estructura in PAGINAS and paginas:
        lo, hi = PAGINAS[a.estructura]
        add("paginas", "error", lo <= paginas <= hi, f"{paginas} páginas; esperado {lo}–{hi} para {a.estructura}")
    # 9. marcas de plantilla sin rellenar
    hits = [contexto(txt, m) for m in re.finditer(r"(?i:lorem ipsum|\[pegar|<nombre>|<club>|<apellido>)|\bTODO:|\bXXX\b", txt)]
    add("plantilla_sin_rellenar", "error", not hits, "Sin restos de plantilla", hits[:5])
    # 10. coherencia con eventos.csv
    if a.csv:
        raw = Path(a.csv).read_text(encoding="utf-8-sig")
        sep = ";" if raw.splitlines()[0].count(";") >= raw.splitlines()[0].count(",") else ","
        filas = [f for f in csv.DictReader(raw.splitlines(), delimiter=sep) if (f.get("estado") or "").lower() not in ("rechazado", "pendiente")]
        conteo = {}
        for f in filas:
            conteo[(f.get("etiqueta") or "").strip().lower()] = conteo.get((f.get("etiqueta") or "").strip().lower(), 0) + 1
        malos = []
        for etq, n in conteo.items():
            if not etq: continue
            for m in re.finditer(re.escape(etq) + r"[^\d\n]{0,25}(\d{1,3})", low):
                if int(m.group(1)) > n: malos.append(f"{etq}: informe dice {m.group(1)}, CSV validado tiene {n}")
        add("conteos_video_vs_csv", "error", not malos, f"{len(filas)} eventos validados en el CSV", malos[:5])

    errores = [c for c in checks if c["resultado"] == "falla"]
    avisos = [c for c in checks if c["resultado"] == "aviso"]
    status = "error" if errores else ("aviso" if avisos else "ok")
    acciones = [f"Corregir {c['check']}: {c['detalle']}" for c in errores] + [f"Revisar {c['check']}" for c in avisos]
    out = {"status": status, "summary": f"{len(checks) - len(errores) - len(avisos)}/{len(checks)} pasan · {len(errores)} errores · {len(avisos)} avisos · {paginas or '?'} páginas",
           "checks": checks, "next_actions": acciones or ["Pasar a la rúbrica del evaluador"], "artifacts": [str(Path(a.archivo).resolve())]}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        print(f"[{status.upper()}] {out['summary']}")
        for c in checks:
            marca = {"pasa": "✓", "falla": "✗", "aviso": "!"}[c["resultado"]]
            print(f" {marca} {c['check']}: {c['detalle']}")
            for e in c["evidencia"][:3]:
                if c["resultado"] != "pasa": print(f"     · {e}")
        print("Siguiente:", "; ".join(out["next_actions"]))
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
