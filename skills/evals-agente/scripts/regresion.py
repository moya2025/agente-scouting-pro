#!/usr/bin/env python3
"""Evals de regresión del agente de scouting (patrón eval-harness de ECC: pass^k para lo crítico).

Ejecuta, sin red y en segundos:
  R1  validador: el informe bueno de referencia pasa
  R2  validador: el informe malo falla en las 6 reglas críticas esperadas
  R3  exportador de clips: genera clips, listas y videoinforme con el vídeo de ejemplo y el CSV del codificador
  R4  codificador (opcional, requiere Playwright): flujo completo en Chrome

Uso:  python regresion.py [--k 1] [--sin-video] [--sin-navegador] [--pdf-referencia INFORME.pdf --estructura E1]
Salida: tabla PASS/FAIL, pass^k por prueba y línea para evals/registro.md.
"""
import argparse, datetime, json, shutil, subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILLS = AQUI.parents[1]
FIX = AQUI.parent / "fixtures"
VALIDADOR = SKILLS / "evaluar-informe" / "scripts" / "validar_informe.py"
KIT = SKILLS / "videoanalisis-scouting" / "assets" / "codificador"


def validar(archivo, estructura, csv=None):
    cmd = [sys.executable, str(VALIDADOR), str(archivo), "--estructura", estructura, "--json"]
    if csv: cmd += ["--csv", str(csv)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout)


def r1():
    code, out = validar(FIX / "informe_bueno.html", "E2")
    return code == 0, out["summary"]


def r2():
    code, out = validar(FIX / "informe_malo.html", "E2", FIX / "eventos_fixture.csv")
    esperadas = {"palabras_prohibidas", "proveedores_y_enlaces_internos", "percentiles_con_poblacion", "veredicto", "plantilla_sin_rellenar", "conteos_video_vs_csv"}
    falladas = {c["check"] for c in out["checks"] if c["resultado"] == "falla"}
    faltan = esperadas - falladas
    return code == 1 and not faltan, f"detecta {len(esperadas & falladas)}/{len(esperadas)}" + (f" · no detecta {sorted(faltan)}" if faltan else "")


def r3():
    if not shutil.which("ffmpeg"):
        return None, "ffmpeg no instalado"
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, str(KIT / "exportar_clips.py"), "--csv", str(FIX / "eventos_codificador.csv"),
                            "--video", str(KIT / "ejemplo" / "partido_prueba.mp4"), "--salida", d], capture_output=True, text=True)
        if r.returncode != 0:
            return False, r.stderr.strip()[-200:]
        clips = list((Path(d) / "clips").glob("*.mp4")); final = Path(d) / "videoinforme.mp4"
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)], capture_output=True, text=True).stdout.strip()
        ok = len(clips) == 9 and final.exists() and abs(float(dur or 0) - 110.5) < 1.5
        return ok, f"{len(clips)} clips (esperado 9, rechazados fuera) · videoinforme {dur} s"


def r4():
    try:
        import playwright  # noqa
    except ImportError:
        return None, "Playwright no instalado"
    test = AQUI / "test_codificador.py"
    r = subprocess.run([sys.executable, str(test), str(KIT)], capture_output=True, text=True, timeout=180)
    ok = r.returncode == 0 and "ERRORES: []" in r.stdout
    return ok, (r.stdout.strip().splitlines() or ["sin salida"])[-1][:120] if ok else (r.stderr or r.stdout)[-200:]


def r6():
    """Datos: normalizar Wyscout y FBref, cuadrantes, Excel y concordancia."""
    D = SKILLS / "datos-plataformas" / "scripts"
    with tempfile.TemporaryDirectory() as d:
        msgs = []
        for f, fuente in (("export_wyscout_sintetico.xlsx", "wyscout"), ("export_fbref_sintetico.xlsx", "fbref")):
            out = Path(d) / f"{fuente}.csv"
            r = subprocess.run([sys.executable, str(D / "normalizar_exportacion.py"), str(FIX / f), "--salida", str(out), "--competicion", "Test", "--temporada", "T"], capture_output=True, text=True)
            rep = json.loads(Path(str(out).replace(".csv", "_calidad.json")).read_text(encoding="utf-8"))
            if rep["fuente"] != fuente or r.returncode != 0: return False, f"{fuente}: {rep['summary']}"
            msgs.append(rep["summary"].split(":")[0])
        r = subprocess.run([sys.executable, str(D / "graficos_scouting.py"), "cuadrantes", str(Path(d) / "wyscout.csv"), "--x", "duelos_aereos", "--y", "duelos_aereos_ganados_pct", "--salida", str(Path(d) / "c.png")], capture_output=True, text=True)
        if r.returncode != 0: return False, "cuadrantes: " + r.stderr[-150:]
        r = subprocess.run([sys.executable, str(SKILLS / "excel-scouting" / "scripts" / "excel_scouting.py"), "--salida", str(Path(d) / "x.xlsx")], capture_output=True, text=True)
        if r.returncode != 0: return False, "excel: " + r.stderr[-150:]
        r = subprocess.run([sys.executable, str(SKILLS / "observacion-sistematica" / "scripts" / "concordancia.py"), str(FIX / "eventos_codificador.csv"), str(FIX / "eventos_observador_B.csv")], capture_output=True, text=True)
        k = json.loads(r.stdout).get("kappa")
        return k is not None, f"normaliza {' y '.join(msgs)} · cuadrantes · Excel · kappa {k}"


def r7():
    """Export de equipo de Wyscout: filas Promedio apartadas, efectividad calculada, hoja Supervisión."""
    import pandas as pd
    D = SKILLS / "datos-plataformas" / "scripts"
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "equipo.xlsx"
        pd.DataFrame({"Partido": ["Promedio", "Promedio adversarios", "A - B 2:1", "C - A 0:0"], "Equipo": ["A", "Adv", "A", "A"],
                      "Posición": ["-", "-", "-", "-"], "Minutos jugados": [90] * 4, "Goles": [1, 0.5, 2, 0],
                      "Remates": [12, 8, 16, 8], "xG": [1.4, 0.7, 1.9, 0.8]}).to_excel(src, index=False)
        mp = Path(d) / "m.json"; mp.write_text('{"Partido": "jugador"}', encoding="utf-8")
        out = Path(d) / "eq.csv"
        subprocess.run([sys.executable, str(D / "normalizar_exportacion.py"), str(src), "--mapeo", str(mp), "--salida", str(out),
                        "--competicion", "T", "--temporada", "T"], capture_output=True, text=True)
        n = len(pd.read_csv(out)); res = Path(str(out).replace(".csv", "_resumen.csv"))
        ef = pd.read_csv(out)["efectividad_tiro"].tolist()
        if n != 2 or not res.exists() or ef[0] != 0.125: return False, f"filas {n}, resumen {res.exists()}, efectividad {ef}"
        r = subprocess.run([sys.executable, str(SKILLS / "excel-scouting" / "scripts" / "excel_scouting.py"), "--salida", str(Path(d) / "x.xlsx")], capture_output=True, text=True)
        import openpyxl
        hojas = openpyxl.load_workbook(Path(d) / "x.xlsx").sheetnames
        if "Supervisión" not in hojas: return False, f"hojas {hojas}"
        return True, "2 filas resumen apartadas · efectividad 0.125 · hoja Supervisión"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=1); ap.add_argument("--sin-video", action="store_true"); ap.add_argument("--sin-navegador", action="store_true")
    ap.add_argument("--pdf-referencia"); ap.add_argument("--estructura", default="E1")
    a = ap.parse_args()
    pruebas = [("R1 validador acepta informe bueno", r1), ("R2 validador detecta informe malo", r2)]
    pruebas.append(("R6 datos, Excel y concordancia", r6))
    pruebas.append(("R7 export de equipo y supervisión", r7))
    if not a.sin_video: pruebas.append(("R3 exportador de clips", r3))
    if not a.sin_navegador: pruebas.append(("R4 codificador en navegador", r4))
    if a.pdf_referencia:
        pruebas.append((f"R5 informe de referencia {Path(a.pdf_referencia).name}", lambda: (lambda c, o: (c == 0, o["summary"]))(*validar(a.pdf_referencia, a.estructura))))
    filas, total_ok = [], True
    for nombre, f in pruebas:
        res = [f() for _ in range(a.k)]
        if any(r[0] is None for r in res):
            filas.append((nombre, "OMITIDA", res[0][1])); continue
        ok = all(r[0] for r in res)  # pass^k: todas las repeticiones deben pasar
        total_ok &= ok
        filas.append((nombre, f"PASS^{a.k}" if ok else "FAIL", res[-1][1]))
    ancho = max(len(n) for n, _, _ in filas)
    for n, e, d in filas:
        print(f"{n.ljust(ancho)}  {e:8}  {d}")
    linea = f"- {datetime.date.today()} · regresión · " + " · ".join(f"{n.split()[0]} {e}" for n, e, _ in filas)
    print("\nPara evals/registro.md:\n" + linea)
    sys.exit(0 if total_ok else 1)


if __name__ == "__main__":
    main()
