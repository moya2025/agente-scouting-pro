#!/usr/bin/env python3
"""Evals de regresión del agente de scouting (patrón eval-harness de ECC: pass^k para lo crítico).

Ejecuta, sin red y en segundos:
  R1  validador: el informe bueno de referencia pasa
  R2  validador: el informe malo falla en las 6 reglas críticas esperadas
  R3  exportador de clips: genera clips, listas y videoinforme con el vídeo de ejemplo y el CSV del codificador
  R4  codificador (opcional, requiere Playwright): flujo completo en Chrome
  R10–R12 conectores de fuentes y base de ligas (servidor local de muestras, sin internet)
  R13 contenido metodológico mínimo de las skills (reglas, rival, calidad, métricas) y libro de estilo
  R15 análisis de equipo: perfil frente a la liga, señales con muestra mínima y skills de conocimiento del juego
  R14 extracción diaria a la base local (servidor de muestras): prioridades, lotes de 20, cuota, errores de plan, reanudación e importación manual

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


def r8():
    """Integración de fuentes: laboratorio completo (cruce, decisiones, unidades, coordenadas)."""
    import pandas as pd, shutil
    S = SKILLS / "integracion-fuentes" / "scripts"; L = SKILLS / "integracion-fuentes" / "assets" / "laboratorio"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); shutil.copy(L / "maestro.csv", d / "maestro.csv")
        def run(*args):
            return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)
        run(S / "cruzar_jugadores.py", "--maestro", d / "maestro.csv", "--fuente", L / "fuente_a_agregado.csv", "--proveedor", "wyscout",
            "--nombre", "Jugador", "--equipo", "Equipo", "--temporada", "Temporada", "--nacimiento", "Nacimiento",
            "--alias-equipos", L / "equipos_alias.csv", "--unico", "--salida", d / "a")
        ca = pd.read_csv(d / "a" / "cruce.csv")
        if (ca["estado"] == "auto").sum() != 7 or ca.loc[ca["nombre_fuente"] == "Pablo Ferrer", "estado"].iloc[0] != "nuevo":
            return False, "cruce A: " + str(ca["estado"].value_counts().to_dict())
        run(S / "cruzar_jugadores.py", "--maestro", d / "maestro.csv", "--fuente", L / "fuente_c_tracking.csv", "--proveedor", "tracking",
            "--nombre", "Nombre", "--equipo", "Equipo", "--dorsal", "Dorsal", "--alias-equipos", L / "equipos_alias.csv", "--unico", "--salida", d / "c")
        cc = pd.read_csv(d / "c" / "cruce.csv")
        if (cc["estado"] == "revision").sum() != 2 or "J004" not in " ".join(cc["alternativas"].fillna("")):
            return False, "cruce C sin revisión del dorsal"
        (d / "dec.csv").write_text("proveedor,clave_fuente,id_propio\ntracking,d ruiz|montana||4,J004\n", encoding="utf-8")
        run(S / "cruzar_jugadores.py", "--maestro", d / "maestro.csv", "--fuente", L / "fuente_c_tracking.csv", "--proveedor", "tracking",
            "--nombre", "Nombre", "--equipo", "Equipo", "--dorsal", "Dorsal", "--alias-equipos", L / "equipos_alias.csv", "--unico",
            "--decisiones", d / "dec.csv", "--salida", d / "c2")
        if (pd.read_csv(d / "c2" / "cruce.csv")["estado"] == "auto").sum() != 6: return False, "decisión humana no aplicada"
        run(S / "unificar_unidades.py", L / "fuente_c_tracking.csv", "--conv", "Distancia (millas):millas>km", "--salida", d / "u.csv")
        km = pd.read_csv(d / "u.csv")["Distancia (km)"].iloc[0]
        run(S / "unificar_coordenadas.py", L / "fuente_b_eventos.csv", "--proveedor", "statsbomb", "--periodo", "periodo",
            "--invertir-periodo", "2", "--salida", d / "e.csv")
        e = pd.read_csv(d / "e.csv"); tiros = e[e["tipo"] == "Tiro"]
        if abs(km - 10.3) > 0.05 or not (tiros["x_m"] > 52.5).all(): return False, f"unidades {km} / tiros {tiros['x_m'].tolist()}"
        return True, "cruce 7 auto + 1 nuevo · dorsal a revisión y decisión aplicada · 6,4 mi = 10,3 km · tiros hacia la portería rival"


def r9():
    """evolucionar-agente: no aplica sin SÍ ni con huella distinta; aplica, registra y deshace."""
    E = SKILLS / "evolucionar-agente" / "scripts" / "evolucion.py"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "club").mkdir(); f = d / "club" / "parametros.json"; f.write_text('{"datos":{"min_minutos_p90":450}}', encoding="utf-8")
        run = lambda *a: subprocess.run([sys.executable, str(E), *map(str, a)], capture_output=True, text=True)
        run("preparar", "--raiz", d, "--id", "t", "--titulo", "t", "--peticion", "600 minutos")
        p = d / ".evolucion" / "t" / "propuesta" / "club"; p.mkdir(parents=True); (p / "parametros.json").write_text('{"datos":{"min_minutos_p90":600}}', encoding="utf-8")
        run("propuesta", "--raiz", d, "--id", "t")
        hu = json.loads((d / ".evolucion" / "t" / "cambio.json").read_text(encoding="utf-8"))["huella"]
        if run("aplicar", "--raiz", d, "--id", "t", "--confirmacion", "vale", "--huella", hu).returncode == 0 or "600" in f.read_text():
            return False, "aplicó sin SÍ"
        if run("aplicar", "--raiz", d, "--id", "t", "--confirmacion", "SI", "--huella", "x").returncode == 0: return False, "aplicó con huella distinta"
        if run("aplicar", "--raiz", d, "--id", "t", "--confirmacion", "SI", "--huella", hu).returncode != 0 or "600" not in f.read_text():
            return False, "no aplicó con SÍ"
        run("deshacer", "--raiz", d, "--id", "t", "--confirmacion", "SI")
        if "450" not in f.read_text() or not (d / "evolucion" / "REGISTRO.md").exists(): return False, "no deshizo o no registró"
        return True, "rechaza sin SÍ y con huella distinta · aplica con SÍ · registra · deshace"


CF = SKILLS / "conectores-fuentes" / "scripts"


def _con(datos, *args, extra_env=None):
    import os
    env = {**os.environ, "AGENTE_DATOS": str(datos), **(extra_env or {})}
    if not (extra_env or {}).get("AGENTE_SIN_RED"): env.pop("AGENTE_SIN_RED", None)
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)


def r10():
    """Conectores: sin conexión por defecto; no sale sin --online, sin confirmación ni con AGENTE_SIN_RED=1."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); C = CF / "conectar.py"
        casos = [_con(d, C, "descargar", "openfootball", "temporada", "--codigo", "es.1", "--temporada", "2024-25"),
                 _con(d, C, "descargar", "openfootball", "temporada", "--codigo", "es.1", "--temporada", "2024-25", "--online"),
                 _con(d, C, "descargar", "openfootball", "temporada", "--codigo", "es.1", "--temporada", "2024-25", "--online", "--si", extra_env={"AGENTE_SIN_RED": "1"}),
                 _con(d, C, "probar", "--todas")]
        codigos = [c.returncode for c in casos]
        hay = list((d / "crudo").rglob("*.json")) + ([d / "manifiesto.csv"] if (d / "manifiesto.csv").exists() else [])
        if codigos != [3, 3, 3, 3] or hay: return False, f"códigos {codigos} · archivos {len(hay)}"
        e = json.loads(_con(d, C, "estado", "--json").stdout)
        if e["modo"] != "offline": return False, "modo por defecto no es offline"
        return True, "4 intentos sin permiso bloqueados (sin --online, sin SÍ, red bloqueada, probar) · 0 archivos · modo offline"


def r11():
    """Conectores: descarga de 5 fuentes contra el servidor de muestras, caché, paginación, cuota y errores sin insistir."""
    sys.path.insert(0, str(CF)); import servidor_muestras as sm
    srv, url, hits = sm.arrancar()
    env = {f"AGENTE_BASE_URL_{k}": f"{url}/{v}" for k, v in (("STATSBOMB", "statsbomb"), ("OPENFOOTBALL", "openfootball"),
           ("FOOTBALL_DATA", "football-data"), ("CLUBELO", "clubelo"), ("API_FOOTBALL", "api-football"))}
    env["APIFOOTBALL_KEY"] = sm.CLAVE_PRUEBA
    try:
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); C = CF / "conectar.py"; club = d / "club"; club.mkdir()
            (club / "parametros.json").write_text('{"conexion": {"pausa_segundos": 0}}', encoding="utf-8")
            env["AGENTE_CLUB"] = str(club)
            run = lambda *a, e=None: _con(d, C, *a, "--online", "--si", extra_env={**env, **(e or {})})
            ordenes = [("statsbomb", "competiciones"), ("statsbomb", "partidos", "--competicion", "11", "--temporada", "2020-21"),
                       ("openfootball", "temporada", "--codigo", "es.1", "--temporada", "2024-25"),
                       ("football-data", "temporada", "--codigo", "SP1", "--temporada", "2024-25"),
                       ("football-data", "temporada", "--codigo", "ARG", "--temporada", "2024"),
                       ("clubelo", "fecha", "--fecha", "2025-01-15"), ("api-football", "ligas"),
                       ("api-football", "partidos", "--codigo", "140", "--temporada", "2023-24"),
                       ("api-football", "jugadores", "--codigo", "140", "--temporada", "2023-24")]
            for o in ordenes:
                r = run("descargar", *o)
                if r.returncode != 0: return False, f"{o[0]} {o[1]}: {r.stdout[-200:]}{r.stderr[-200:]}"
            n1 = len(hits)
            if not (d / "crudo" / "api-football" / "players_140_2023_p2.json").exists(): return False, "no siguió la paginación"
            for o in ordenes: run("descargar", *o)
            if len(hits) != n1: return False, f"repite descargas en caché ({len(hits) - n1})"
            err = run("descargar", "api-football", "partidos", "--codigo", "140", "--temporada", "2025-26")
            mala = run("descargar", "api-football", "status", e={"APIFOOTBALL_KEY": "otra"})
            if err.returncode == 0 or "Free plans" not in err.stdout or mala.returncode == 0 or "401" not in mala.stdout:
                return False, "errores de plan o de clave no detectados"
            manifiesto = (d / "manifiesto.csv").read_text(encoding="utf-8")
            if sm.CLAVE_PRUEBA in manifiesto + err.stdout + mala.stdout + err.stderr + mala.stderr: return False, "la clave aparece en manifiesto o salida"
            usadas = json.loads(next((d / ".cuota").glob("api-football-*.json")).read_text())["usadas"]
            filas = len((d / "manifiesto.csv").read_text(encoding="utf-8").splitlines()) - 1
            return True, f"{n1} peticiones a 5 fuentes · 2.ª pasada 0 (caché) · 2 páginas de jugadores · error de plan y clave rechazada sin reintentos · cuota {usadas} · {filas} filas de manifiesto sin claves"
    finally:
        srv.shutdown()


def r12():
    """Base de ligas: semilla, verificación de códigos (uno a revisión), carga de 6 fuentes y cruce de equipos."""
    import sqlite3, shutil as sh
    M = SKILLS / "conectores-fuentes" / "assets" / "muestras"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); crudo = d / "crudo"
        for f in M.rglob("*"):
            if f.is_file() and f.name != "LEEME.md":
                rel = f.relative_to(M); fuente = rel.parts[0]; resto = Path(*rel.parts[1:])
                if fuente == "clubelo": resto = Path(f"elo_{resto}.csv")
                if fuente == "api-football":
                    n = resto.name
                    resto = Path({"leagues": "leagues.json", "status": "status.json"}.get(n, n.replace("__league-", "_").replace("__season-", "_").replace("__page-", "_p") + ".json"))
                destino = crudo / fuente / resto; destino.parent.mkdir(parents=True, exist_ok=True); sh.copy(f, destino)
        B = CF / "base_ligas.py"
        for o in ("sembrar", "resolver", "cargar"):
            r = _con(d, B, o)
            if r.returncode != 0: return False, f"{o}: {r.stderr[-300:]}"
        con = sqlite3.connect(d / "ligas.sqlite")
        rev = con.execute("SELECT liga_id, fuente FROM codigos WHERE estado='revision'").fetchall()
        cuenta = dict(con.execute("SELECT fuente || ' ' || liga_id || ' ' || temporada, count(*) FROM partidos GROUP BY 1").fetchall())
        esperado = {"football-data ES1 2024-25": 4, "football-data ARG1 2024": 2, "football-data ARG1 2023": 1, "openfootball ES1 2024-25": 3,
                    "statsbomb ES1 2020-21": 2, "api-football ES1 2023-24": 2}
        elo = con.execute("SELECT count(*), sum(liga_id IS NOT NULL) FROM elo").fetchone()
        claves = {r[0] for r in con.execute("SELECT clave FROM equipos")}
        if rev != [("ARG1", "api-football")]: return False, f"revisión {rev}"
        if cuenta != esperado: return False, f"partidos {cuenta}"
        if elo != (4, 4): return False, f"elo {elo}"
        if not {"atlantico", "montana"} <= claves or len([c for c in claves if "atlantico" in c]) != 1: return False, f"equipos {sorted(claves)}"
        return True, "semilla de ligas · ARG1/API-Football a revisión por país distinto · 14 partidos de 4 fuentes · 4 Elo con liga · «CD Atlántico» = «CD Atlantico»"


def r13():
    """Las skills conservan las reglas de método que no deben perderse al editar."""
    import re
    exigido = {
        "reglas-scouting/SKILL.md": ["Muestra insuficiente", "Conclusión en una frase", "Según el destinatario"],
        "analisis-rival/SKILL.md": ["diez cajas", "qué hacemos nosotros", "Espacios de fase", "10–20 min"],
        "fase-calidad/SKILL.md": ["Varios observadores", "Profecía autocumplida", "jugador propio del puesto"],
        "datos-plataformas/SKILL.md": ["Dominancia y estilo", "Dobles posiciones", "metricas_avanzadas.md"],
        "datos-plataformas/references/metricas_avanzadas.md": ["Packing", "PPDA", "Field tilt", "xBU", "PSxG", "Comparar ligas"],
    }
    for rel, frases in exigido.items():
        f = SKILLS / rel
        if not f.exists(): return False, f"falta {rel}"
        texto = f.read_text(encoding="utf-8")
        for fr in frases:
            if fr not in texto: return False, f"{rel}: falta «{fr}»"
    prohibidas = re.compile(r"\b(aport\w*|cohorte\w*)\b", re.I)
    for f in list(SKILLS.glob("*/SKILL.md")) + list(SKILLS.glob("*/references/*.md")):
        lineas = [l for l in f.read_text(encoding="utf-8").splitlines() if "nunca" not in l.lower() and "no se usan" not in l.lower()]
        m = prohibidas.search("\n".join(lineas))
        if m: return False, f"{f.relative_to(SKILLS)}: palabra prohibida «{m.group(0)}»"
    return True, f"{sum(len(v) for v in exigido.values())} reglas de método presentes · libro de estilo sin palabras prohibidas"


def r14():
    """Extracción diaria contra el servidor de muestras: sin permiso no sale; con permiso llena la base y respeta la cuota."""
    import sqlite3
    sys.path.insert(0, str(CF)); import servidor_muestras as sm
    raiz = SKILLS / "conectores-fuentes" / "assets" / "muestras_diaria"
    srv, url, hits = sm.arrancar(0, raiz)
    env = {f"AGENTE_BASE_URL_{k}": f"{url}/{v}" for k, v in (("STATSBOMB", "statsbomb"), ("OPENFOOTBALL", "openfootball"),
           ("FOOTBALL_DATA", "football-data"), ("CLUBELO", "clubelo"), ("API_FOOTBALL", "api-football"))}
    env["APIFOOTBALL_KEY"] = sm.CLAVE_PRUEBA
    E = CF / "extraccion_diaria.py"
    semilla = (SKILLS / "conectores-fuentes" / "assets" / "ligas_interes.csv").read_text(encoding="utf-8").splitlines()
    try:
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); club = d / "club"; club.mkdir()
            (club / "ligas_interes.csv").write_text("\n".join([semilla[0]] + [l for l in semilla if l.split(",")[0] in ("ES1", "ARG1", "EGY1")]) + "\n", encoding="utf-8")
            (club / "parametros.json").write_text('{"conexion": {"pausa_segundos": 0}}', encoding="utf-8")
            env["AGENTE_CLUB"] = str(club)
            corre = lambda *a, e=None: subprocess.run([sys.executable, str(E), *a], capture_output=True, text=True, cwd=d, stdin=subprocess.DEVNULL,
                                                      env={**__import__("os").environ, "AGENTE_DATOS": str(d / "datos"), **env, **(e or {})})
            sin = corre("ejecutar", "--fecha", "2026-12-27")
            if sin.returncode != 3 or hits or [f for f in (d / "datos").rglob("*") if f.is_file() and f.name != "ligas.sqlite"]: return False, f"sin --online salió a la red ({sin.returncode}, {len(hits)})"
            r1 = corre("ejecutar", "--fecha", "2026-12-27", "--online", "--si")
            if r1.returncode != 0: return False, r1.stdout[-300:] + r1.stderr[-300:]
            cuota = lambda: json.loads(next((d / "datos" / ".cuota").glob("api-football-*.json")).read_text())["usadas"]
            c1 = cuota()
            con = sqlite3.connect(d / "datos" / "ligas.sqlite"); q = lambda s: con.execute(s).fetchall()
            ids = [h for h in hits if "fixtures__ids" in h]
            checks = {
                "partidos api ES1": q("SELECT count(*) FROM partidos WHERE fuente='api-football' AND liga_id='ES1' AND temporada='2026-27'") == [(5,)],
                "liga ajena fuera": q("SELECT count(*) FROM partidos WHERE id_fuente='9901'") == [(0,)],
                "lote de 20": ids == ["api-football/fixtures__ids-9101-9102-9103-9201", "api-football/fixtures__ids-9100"],
                "goles = eventos": q("SELECT count(*) FROM eventos_partido WHERE tipo='Goal'") == [(8,)],
                "formacion": ("4-3-3",) in q("SELECT DISTINCT formacion FROM alineaciones"),
                "jugadores partido": q("SELECT count(*) FROM jugadores_partido") == [(110,)],
                "clasificacion": q("SELECT count(*) FROM clasificacion WHERE liga_id='ES1'") == [(4,)],
                "jugadores temporada (2 páginas)": q("SELECT count(*) FROM jugadores_temporada") == [(3,)],
                "football-data y openfootball": q("SELECT count(*) FROM partidos WHERE fuente IN ('football-data','openfootball')") == [(4,)],
                "xG de football-data": q("SELECT json_extract(extra,'$.HxG') FROM partidos WHERE fuente='football-data' AND fecha='2026-12-26'") == [("1.74",)],
                "códigos verificados": q("SELECT count(*) FROM codigos WHERE fuente='api-football' AND estado='verificado'") == [(3,)],
                "cuota 11": c1 == 11,
                "error de plan sin parar": "league=128&season=2026" in r1.stdout,
            }
            mal = [k for k, v in checks.items() if not v]
            if mal: return False, "falla: " + ", ".join(mal) + f" · cuota {c1} · {r1.stdout[-400:]}"
            n_antes = q("SELECT count(*) FROM partidos")[0][0]
            corre("ejecutar", "--fecha", "2026-12-27", "--online", "--si")
            if cuota() - c1 != 2 or q("SELECT count(*) FROM partidos")[0][0] != n_antes: return False, f"2.ª pasada: cuota +{cuota() - c1}, partidos {n_antes}"
            # tope de cuota: para y deja el resto para mañana
            d2 = d / "otra"; d2.mkdir()
            (club / "parametros.json").write_text('{"conexion": {"pausa_segundos": 0, "api_football_max_dia": 4}, "extraccion": {"reserva_api": 0}}', encoding="utf-8")
            r3 = corre("ejecutar", "--fecha", "2026-12-27", "--online", "--si", e={"AGENTE_DATOS": str(d2)})
            c3 = json.loads(next((d2 / ".cuota").glob("api-football-*.json")).read_text())["usadas"]
            if c3 != 4 or "parada" not in r3.stdout: return False, f"tope de cuota: {c3} · {r3.stdout[-200:]}"
            # exportación manual (CSV con dos filas de cabecera, como FBref) a la base
            csvm = d / "fbref_equipo.csv"
            csvm.write_text(",,Playing Time,Playing Time,Performance\nPlayer,Nation,MP,Min,Gls\nIker Prado,es ESP,16,1300,2\nNico Arenal,es ESP,12,900,0\n", encoding="utf-8")
            r4 = subprocess.run([sys.executable, str(CF / "conectar.py"), "importar", "fbref", str(csvm)], capture_output=True, text=True, cwd=d,
                                env={**__import__("os").environ, "AGENTE_DATOS": str(d / "datos"), "AGENTE_CLUB": str(club)})
            fila = q("SELECT datos FROM datos_manuales WHERE fuente='fbref' AND fila=0")
            if r4.returncode != 0 or not fila or json.loads(fila[0][0]).get("Playing Time · Min") != "1300": return False, f"importación manual: {r4.stdout}{r4.stderr}"
            if sm.CLAVE_PRUEBA in (d / "datos" / "manifiesto.csv").read_text(encoding="utf-8") + r1.stdout: return False, "la clave aparece en manifiesto o salida"
            return True, (f"sin permiso 0 peticiones · 1.ª pasada cuota {c1}: 5 partidos ES1, detalle de 5 en 2 lotes, 8 goles, 110 jugadores-partido, "
                          f"clasificación, 3 jugadores por temporada, plan sin acceso anotado · 2.ª pasada +2 sin duplicados · tope 4 respetado · CSV manual a la base")
    finally:
        srv.shutdown()


def r15():
    """Perfil de equipo con una liga sintética de 6 equipos: detecta la señal, respeta la muestra mínima y las skills nuevas existen."""
    import itertools, sqlite3
    for rel, frases in {"conocimiento-juego/SKILL.md": ["Separa saber de diagnosticar", "catalogo_deficiencias.md"],
                        "conocimiento-juego/references/catalogo_deficiencias.md": ["Síntoma", "Corrección", "Formato de salida"],
                        "conocimiento-juego/references/posiciones_y_roles.md": ["Carrilero", "falso 9"],
                        "analisis-equipo/SKILL.md": ["perfil_equipo.py", "Confirmar en vídeo", "Plan de mejora"]}.items():
        texto = (SKILLS / rel).read_text(encoding="utf-8") if (SKILLS / rel).exists() else ""
        falta = [f for f in frases if f not in texto]
        if falta: return False, f"{rel}: falta {falta}"
    sys.path.insert(0, str(CF)); import base_ligas as bl
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); con = bl.conectar_bd(d)
        equipos = ["Alfa", "Beta", "Gamma", "Delta", "Épsilon", "Fénix"]
        for n, (a, b) in enumerate(itertools.combinations(equipos, 2)):
            idp = str(500 + n); gl, gv = (0, 3) if a == "Fénix" else ((3, 0) if b == "Fénix" else (1, 1))
            con.execute("INSERT INTO partidos VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", ("api-football", "XX1", "2026-27", f"2026-10-{n + 1:02d}", a, b,
                        bl.clave_equipo(a), bl.clave_equipo(b), gl, gv, idp, "{}"))
            for eq, rival in ((a, b), (b, a)):
                tiros = 4 if eq == "Fénix" else (18 if rival == "Fénix" else 10)
                con.execute("INSERT INTO estadisticas_equipo_partido VALUES (?,?,?,?,?,?,?,?)", ("api-football", idp, "XX1", "2026-27", eq, bl.clave_equipo(eq), "Total Shots", str(tiros)))
        con.commit()
        env = {**__import__("os").environ, "AGENTE_DATOS": str(d)}
        P = SKILLS / "analisis-equipo" / "scripts" / "perfil_equipo.py"
        r = subprocess.run([sys.executable, str(P), "--equipo", "Fenix", "--liga", "XX1", "--temporada", "2026-27", "--json"], capture_output=True, text=True, env=env)
        if r.returncode != 0: return False, r.stderr[-300:]
        j = json.loads(r.stdout); sen = {s["indicador"] for s in j["senales"]}
        if not {"tiros_contra", "goles_contra", "tiros", "puntos"} <= sen or j["partidos"] != 5: return False, f"señales {sorted(sen)} · partidos {j['partidos']}"
        r2 = subprocess.run([sys.executable, str(P), "--equipo", "Fénix", "--liga", "XX1", "--temporada", "2026-27", "--ultimos", "3"], capture_output=True, text=True, env=env)
        if "Muestra insuficiente" not in r2.stdout or "Señales" in r2.stdout: return False, "no respeta la muestra mínima"
        r3 = subprocess.run([sys.executable, str(P), "--equipo", "Alfa", "--liga", "XX1", "--temporada", "2026-27", "--json"], capture_output=True, text=True, env=env)
        if any(s["indicador"] == "tiros_contra" for s in json.loads(r3.stdout)["senales"]): return False, "marca señal en un equipo normal"
        return True, f"liga sintética de 6 equipos · Fénix: {len(sen)} señales (tiros en contra, goles en contra…) · muestra mínima respetada · sin falsas señales"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=1); ap.add_argument("--sin-video", action="store_true"); ap.add_argument("--sin-navegador", action="store_true")
    ap.add_argument("--pdf-referencia"); ap.add_argument("--estructura", default="E1")
    a = ap.parse_args()
    pruebas = [("R1 validador acepta informe bueno", r1), ("R2 validador detecta informe malo", r2)]
    pruebas.append(("R6 datos, Excel y concordancia", r6))
    pruebas.append(("R7 export de equipo y supervisión", r7))
    pruebas.append(("R8 integración de fuentes", r8))
    pruebas.append(("R9 evolución con confirmación", r9))
    pruebas.append(("R10 conectores sin red por defecto", r10))
    pruebas.append(("R11 conectores de 5 fuentes", r11))
    pruebas.append(("R12 base de ligas", r12))
    pruebas.append(("R13 contenido metodológico", r13))
    pruebas.append(("R14 extracción diaria", r14))
    pruebas.append(("R15 análisis de equipo", r15))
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
