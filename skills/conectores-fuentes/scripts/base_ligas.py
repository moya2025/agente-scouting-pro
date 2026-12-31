#!/usr/bin/env python3
"""Base de datos local de ligas de interés (SQLite, sin servidor, funciona sin conexión).

Órdenes:
  init                         crea datos/ligas.sqlite
  sembrar [--archivo CSV]      carga ligas y códigos por fuente (club/ligas_interes.csv si existe; si no, la semilla del agente)
  resolver                     comprueba los códigos con lo descargado (competiciones de StatsBomb, ligas de API-Football, archivos bajados)
  sugerir --liga POR2          sin red: candidatos de API-Football (leagues.json descargado) para un código dudoso
  cargar                       lee todo lo que hay en datos/crudo/ y llena partidos, equipos, elo, detalle de partidos,
                               clasificaciones, jugadores por temporada y exportaciones manuales
  consultar ligas|cobertura|partidos|equipos|elo|clasificacion|jugadores|estadisticas|manual|extracciones
            [--liga ES1] [--temporada 2024-25] [--csv]
  sql "SELECT …"               consulta libre de solo lectura
  exportar TABLA               escribe datos/procesado/<tabla>.csv (para Power BI, Excel o pandas)

Los códigos que no cuadran quedan en estado 'revision' para que los decida una persona (misma regla que el cruce de jugadores).
"""
import argparse, csv, json, os, re, sqlite3, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SEMILLA = AQUI.parent / "assets" / "ligas_interes.csv"
FUENTES_CODIGO = ["football_data", "openfootball", "api_football", "statsbomb", "clubelo"]
ID_FUENTE = {"football_data": "football-data", "openfootball": "openfootball", "api_football": "api-football", "statsbomb": "statsbomb", "clubelo": "clubelo"}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS ligas (id TEXT PRIMARY KEY, nombre TEXT, pais TEXT, nivel INTEGER, genero TEXT, calendario TEXT, interes INTEGER);
CREATE TABLE IF NOT EXISTS codigos (liga_id TEXT, fuente TEXT, codigo TEXT, estado TEXT, nota TEXT, PRIMARY KEY (liga_id, fuente));
CREATE TABLE IF NOT EXISTS equipos (fuente TEXT, nombre_fuente TEXT, clave TEXT, pais TEXT, PRIMARY KEY (fuente, nombre_fuente));
CREATE TABLE IF NOT EXISTS partidos (fuente TEXT, liga_id TEXT, temporada TEXT, fecha TEXT, local TEXT, visitante TEXT,
  clave_local TEXT, clave_visitante TEXT, goles_local INTEGER, goles_visitante INTEGER, id_fuente TEXT, extra TEXT,
  UNIQUE (fuente, liga_id, temporada, fecha, clave_local, clave_visitante));
CREATE TABLE IF NOT EXISTS elo (fecha TEXT, club TEXT, clave TEXT, pais TEXT, nivel INTEGER, elo REAL, liga_id TEXT, PRIMARY KEY (fecha, club));
CREATE INDEX IF NOT EXISTS ix_partidos_liga ON partidos (liga_id, temporada);
CREATE TABLE IF NOT EXISTS estadisticas_equipo_partido (fuente TEXT, id_partido TEXT, liga_id TEXT, temporada TEXT, equipo TEXT, clave_equipo TEXT,
  tipo TEXT, valor TEXT, PRIMARY KEY (fuente, id_partido, equipo, tipo));
CREATE TABLE IF NOT EXISTS alineaciones (fuente TEXT, id_partido TEXT, liga_id TEXT, temporada TEXT, equipo TEXT, formacion TEXT, entrenador TEXT,
  jugador_id TEXT, jugador TEXT, dorsal INTEGER, posicion TEXT, titular INTEGER, casilla TEXT, PRIMARY KEY (fuente, id_partido, equipo, jugador_id));
CREATE TABLE IF NOT EXISTS eventos_partido (fuente TEXT, id_partido TEXT, liga_id TEXT, temporada TEXT, orden INTEGER, minuto INTEGER, anadido INTEGER,
  equipo TEXT, jugador_id TEXT, jugador TEXT, asistente TEXT, tipo TEXT, detalle TEXT, PRIMARY KEY (fuente, id_partido, orden));
CREATE TABLE IF NOT EXISTS jugadores_partido (fuente TEXT, id_partido TEXT, liga_id TEXT, temporada TEXT, fecha TEXT, equipo TEXT, jugador_id TEXT,
  jugador TEXT, minutos INTEGER, posicion TEXT, nota REAL, goles INTEGER, asistencias INTEGER, tiros INTEGER, tiros_puerta INTEGER,
  pases INTEGER, pases_clave INTEGER, precision_pases REAL, entradas INTEGER, intercepciones INTEGER, duelos INTEGER, duelos_ganados INTEGER,
  regates INTEGER, regates_ok INTEGER, faltas_cometidas INTEGER, faltas_recibidas INTEGER, amarillas INTEGER, rojas INTEGER, extra TEXT,
  PRIMARY KEY (fuente, id_partido, jugador_id));
CREATE TABLE IF NOT EXISTS clasificacion (fuente TEXT, liga_id TEXT, temporada TEXT, fecha_dato TEXT, grupo TEXT, posicion INTEGER, equipo TEXT,
  clave TEXT, pj INTEGER, g INTEGER, e INTEGER, p INTEGER, gf INTEGER, gc INTEGER, puntos INTEGER, forma TEXT,
  PRIMARY KEY (fuente, liga_id, temporada, fecha_dato, grupo, equipo));
CREATE TABLE IF NOT EXISTS jugadores_temporada (fuente TEXT, liga_id TEXT, temporada TEXT, jugador_id TEXT, jugador TEXT, equipo TEXT, edad INTEGER,
  nacionalidad TEXT, posicion TEXT, partidos INTEGER, minutos INTEGER, goles INTEGER, asistencias INTEGER, nota REAL, extra TEXT,
  PRIMARY KEY (fuente, liga_id, temporada, jugador_id, equipo));
CREATE TABLE IF NOT EXISTS importaciones (archivo TEXT PRIMARY KEY, fuente TEXT, fecha TEXT, filas INTEGER, columnas TEXT);
CREATE TABLE IF NOT EXISTS datos_manuales (archivo TEXT, fuente TEXT, fila INTEGER, datos TEXT, PRIMARY KEY (archivo, fila));
CREATE TABLE IF NOT EXISTS extracciones (fecha_utc TEXT, fuente TEXT, peticiones INTEGER, cache INTEGER, no_existe INTEGER, nota TEXT);
"""


def carpeta_datos():
    sys.path.insert(0, str(AQUI))
    from conectar import carpeta_datos as cd
    return cd()


def conectar_bd(datos=None):
    datos = datos or carpeta_datos()
    con = sqlite3.connect(datos / "ligas.sqlite"); con.executescript(ESQUEMA); return con


def clave_equipo(nombre):
    """Clave para unir equipos entre fuentes: sin tildes, minúsculas, sin siglas de forma jurídica."""
    n = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    quitar = {"fc", "cf", "cd", "ud", "sd", "rcd", "ca", "sc", "ac", "afc", "club", "de", "futbol", "football", "calcio", "sad", "sv", "vfl", "vfb", "fk", "if", "bk", "real"}
    partes = [p for p in n.split() if p not in quitar]
    return " ".join(partes) or n.strip()


def alias_equipos():
    """club/equipos_alias.csv (columnas alias,canonico) manda sobre la clave automática."""
    f = Path.cwd() / "club" / "equipos_alias.csv"
    if not f.exists(): return {}
    with f.open(encoding="utf-8") as h:
        return {clave_equipo(r["alias"]): clave_equipo(r["canonico"]) for r in csv.DictReader(h)}


def temporada_de(liga_cal, inicio, fin=None):
    if liga_cal == "anual" and fin is None: return str(inicio)
    return f"{inicio}-{str(fin if fin else int(inicio) + 1)[-2:]}"


# ---------------------------------------------------------------- órdenes

def cmd_init(a):
    conectar_bd(); print("Base creada:", carpeta_datos() / "ligas.sqlite")


def cmd_sembrar(a):
    archivo = Path(a.archivo) if a.archivo else (Path.cwd() / "club" / "ligas_interes.csv" if (Path.cwd() / "club" / "ligas_interes.csv").exists() else SEMILLA)
    con = conectar_bd(); n = 0
    with archivo.open(encoding="utf-8") as h:
        for r in csv.DictReader(h):
            con.execute("INSERT OR REPLACE INTO ligas VALUES (?,?,?,?,?,?,?)", (r["id"], r["nombre"], r["pais"], int(r["nivel"] or 0), r["genero"], r["calendario"], int(r["interes"] or 3)))
            for c in FUENTES_CODIGO:
                if r.get(c):
                    previo = con.execute("SELECT estado FROM codigos WHERE liga_id=? AND fuente=?", (r["id"], ID_FUENTE[c])).fetchone()
                    con.execute("INSERT OR REPLACE INTO codigos VALUES (?,?,?,?,?)", (r["id"], ID_FUENTE[c], r[c], previo[0] if previo else "propuesto", ""))
            n += 1
    con.commit(); print(f"{n} ligas sembradas desde {archivo}")


def cmd_resolver(a):
    con, crudo = conectar_bd(), carpeta_datos() / "crudo"
    cambios = {"verificado": 0, "revision": 0}
    ligas = {r[0]: r for r in con.execute("SELECT id, nombre, pais, nivel, genero FROM ligas")}
    # StatsBomb: el código debe existir en competitions.json con el mismo género
    f = crudo / "statsbomb" / "competitions.json"
    if f.exists():
        comp = {}
        for c in json.loads(f.read_text(encoding="utf-8")): comp[str(c["competition_id"])] = c
        for liga_id, cod in con.execute("SELECT liga_id, codigo FROM codigos WHERE fuente='statsbomb'").fetchall():
            c = comp.get(cod); gen = "femenino" if ligas[liga_id][4] == "femenino" else "masculino"
            if c is None: _ausente(con, liga_id, "statsbomb", cambios); continue
            ok = (c["competition_gender"] == "female") == (gen == "femenino")
            _marcar(con, liga_id, "statsbomb", ok, cambios, "" if ok else f"StatsBomb dice {c['competition_name']} ({c['competition_gender']})")
    # API-Football: /leagues descargado una vez; se compara el país
    f = crudo / "api-football" / "leagues.json"
    if f.exists():
        idx = {str(x["league"]["id"]): x for x in json.loads(f.read_text(encoding="utf-8")).get("response", [])}
        traduce = {"España": "Spain", "Inglaterra": "England", "Alemania": "Germany", "Italia": "Italy", "Francia": "France", "Países Bajos": "Netherlands",
                   "Portugal": "Portugal", "Bélgica": "Belgium", "Escocia": "Scotland", "Turquía": "Turkey", "Grecia": "Greece", "Austria": "Austria",
                   "Suiza": "Switzerland", "Dinamarca": "Denmark", "Polonia": "Poland", "Suecia": "Sweden", "Noruega": "Norway", "Argentina": "Argentina",
                   "Brasil": "Brazil", "México": "Mexico", "Estados Unidos": "USA", "Japón": "Japan", "Europa": "World"}
        traduce.update(PAISES_API)
        for liga_id, cod in con.execute("SELECT liga_id, codigo FROM codigos WHERE fuente='api-football'").fetchall():
            x = idx.get(cod); pais = traduce.get(ligas[liga_id][2], ligas[liga_id][2])
            if x is None: _ausente(con, liga_id, "api-football", cambios); continue
            tipo_ok = "type" not in x["league"] or x["league"]["type"] == ("Cup" if ligas[liga_id][3] == 0 else "League")
            ok = x["country"]["name"] == pais and tipo_ok
            _marcar(con, liga_id, "api-football", ok, cambios,
                    f"API-Football: {x['league']['name']}" if ok else f"API-Football dice {x['league']['name']} ({x['country']['name']}, {x['league'].get('type', '?')})")
    # Archivos descargados: si existe el archivo, el código funciona
    for liga_id, fuente, cod in con.execute("SELECT liga_id, fuente, codigo FROM codigos WHERE fuente IN ('openfootball','football-data')").fetchall():
        patron = f"*/{cod}.json" if fuente == "openfootball" else (f"new/{cod}.csv" if len(cod) == 3 and cod.isupper() else f"mmz4281/*/{cod}.csv")
        if list((crudo / fuente).glob(patron)): _marcar(con, liga_id, fuente, True, cambios, "")
    con.commit()
    print(f"Códigos verificados: {cambios['verificado']} · a revisión: {cambios['revision']} · sin dato para decidir: {cambios.get('sin_dato', 0)}")
    for r in con.execute("SELECT liga_id, fuente, codigo, nota FROM codigos WHERE estado='revision'"):
        print("  revisar:", *r)


PAISES_API = {"Chequia": "Czech-Republic", "Croacia": "Croatia", "Serbia": "Serbia", "Ucrania": "Ukraine", "Rumanía": "Romania",
              "Hungría": "Hungary", "Bulgaria": "Bulgaria", "Rusia": "Russia", "Irlanda": "Ireland", "Finlandia": "Finland",
              "Egipto": "Egypt", "Marruecos": "Morocco", "Sudáfrica": "South-Africa", "Argelia": "Algeria", "Túnez": "Tunisia",
              "Nigeria": "Nigeria", "Uruguay": "Uruguay", "Colombia": "Colombia", "África": "World", "Sudamérica": "World"}


def cmd_sugerir(a):
    """Lista ligas de API-Football del mismo país (y tipo) para corregir un código propuesto o en revisión."""
    con, crudo = conectar_bd(), carpeta_datos() / "crudo"
    f = crudo / "api-football" / "leagues.json"
    if not f.exists(): sys.exit("Falta api-football/leagues.json: descárgalo una vez con  conectar.py descargar api-football ligas --online")
    fila = con.execute("SELECT nombre, pais, nivel FROM ligas WHERE id=?", (a.liga,)).fetchone()
    if not fila: sys.exit(f"Liga desconocida: {a.liga}")
    pais = PAISES_API.get(fila[1], fila[1])
    pais = {"España": "Spain", "Inglaterra": "England", "Alemania": "Germany", "Italia": "Italy", "Francia": "France",
            "Países Bajos": "Netherlands", "Bélgica": "Belgium", "Escocia": "Scotland", "Turquía": "Turkey", "Grecia": "Greece",
            "Suiza": "Switzerland", "Dinamarca": "Denmark", "Polonia": "Poland", "Suecia": "Sweden", "Noruega": "Norway",
            "Brasil": "Brazil", "México": "Mexico", "Japón": "Japan"}.get(pais, pais)
    actual = con.execute("SELECT codigo, estado FROM codigos WHERE liga_id=? AND fuente='api-football'", (a.liga,)).fetchone()
    print(f"{a.liga} · {fila[0]} ({fila[1]}) · código actual: {actual[0] + ' (' + actual[1] + ')' if actual else 'ninguno'}")
    for x in json.loads(f.read_text(encoding="utf-8")).get("response", []):
        if x["country"]["name"] == pais:
            print(f"  {x['league']['id']:>6}  {x['league'].get('type', ''):7} {x['league']['name']}")
    print("Para fijarlo: edita club/ligas_interes.csv (columna api_football) y repite  sembrar  y  resolver.")


def _marcar(con, liga_id, fuente, ok, cambios, nota):
    con.execute("UPDATE codigos SET estado=?, nota=? WHERE liga_id=? AND fuente=?", ("verificado" if ok else "revision", nota, liga_id, fuente))
    cambios["verificado" if ok else "revision"] += 1


def _ausente(con, liga_id, fuente, cambios):
    con.execute("UPDATE codigos SET nota=? WHERE liga_id=? AND fuente=? AND estado='propuesto'", ("no aparece en la lista descargada", liga_id, fuente))
    cambios["sin_dato"] = cambios.get("sin_dato", 0) + 1


def codigos_liga(con, liga_id):
    return {f: c for f, c in con.execute("SELECT fuente, codigo FROM codigos WHERE liga_id=? AND estado != 'revision'", (liga_id,))}


def _por_codigo(con, fuente):
    return {c: (l, cal) for l, c, cal in con.execute("SELECT c.liga_id, c.codigo, l.calendario FROM codigos c JOIN ligas l ON l.id=c.liga_id WHERE c.fuente=?", (fuente,))}


def tanteo_openfootball(score):
    """El proveedor usa tanto {"ft":[a,b]} como [a,b]; nulos no son ceros."""
    ft = score.get("ft") if isinstance(score, dict) else score
    if isinstance(ft, (list, tuple)) and len(ft) == 2 and all(type(v) is int and v >= 0 for v in ft):
        return ft
    return [None, None]


def cmd_cargar(a):
    con, crudo = conectar_bd(), carpeta_datos() / "crudo"; al = alias_equipos(); n = {}
    def clave(x): k = clave_equipo(x); return al.get(k, k)
    def partido(fuente, liga, temp, fecha, loc, vis, gl, gv, idf="", extra=None):
        for nom in (loc, vis):
            con.execute("INSERT OR IGNORE INTO equipos VALUES (?,?,?,?)", (fuente, nom, clave(nom), ""))
        con.execute("INSERT OR REPLACE INTO partidos VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (fuente, liga, temp, fecha, loc, vis, clave(loc), clave(vis), gl, gv, str(idf), json.dumps(extra or {}, ensure_ascii=False)))
        n[fuente] = n.get(fuente, 0) + 1

    # football-data (ligas principales): mmz4281/2425/SP1.csv
    fd = _por_codigo(con, "football-data")
    for f in (crudo / "football-data").glob("mmz4281/*/*.csv"):
        liga = fd.get(f.stem)
        if not liga: continue
        s = f.parent.name; temp = f"20{s[:2]}-{s[2:]}"
        for r in _leer_csv(f):
            if not r.get("HomeTeam"): continue
            extra = {k: r[k] for k in ("HxG", "AxG", "HS", "AS", "HST", "AST", "HC", "AC", "HF", "AF", "HY", "AY", "HR", "AR", "Referee") if r.get(k) not in (None, "")}
            partido("football-data", liga[0], temp, _fecha(r["Date"]), r["HomeTeam"], r["AwayTeam"], _int(r.get("FTHG")), _int(r.get("FTAG")), extra=extra)
    # football-data (ligas extra): new/ARG.csv, todas las temporadas
    for f in (crudo / "football-data").glob("new/*.csv"):
        liga = fd.get(f.stem)
        if not liga: continue
        for r in _leer_csv(f):
            if not r.get("Home"): continue
            sea = r.get("Season", ""); m = re.match(r"(\d{4})/(\d{4})", sea)
            temp = temporada_de(liga[1], m.group(1), m.group(2)) if m else sea
            partido("football-data", liga[0], temp, _fecha(r["Date"]), r["Home"], r["Away"], _int(r.get("HG")), _int(r.get("AG")))
    # OpenFootball: 2024-25/es.1.json
    of = _por_codigo(con, "openfootball")
    for f in (crudo / "openfootball").glob("*/*.json"):
        liga = of.get(f.stem)
        if not liga: continue
        temp = f.parent.name
        for m in json.loads(f.read_text(encoding="utf-8")).get("matches", []):
            ft = tanteo_openfootball(m.get("score"))
            partido("openfootball", liga[0], temp, m.get("date", ""), m["team1"], m["team2"], ft[0], ft[1], extra={"jornada": m.get("round", "")})
    # StatsBomb: matches/11/90.json
    sb = _por_codigo(con, "statsbomb")
    for f in (crudo / "statsbomb").glob("matches/*/*.json"):
        liga = sb.get(f.parent.name)
        if not liga: continue
        for m in json.loads(f.read_text(encoding="utf-8")):
            sn = m["season"]["season_name"]; mm = re.match(r"(\d{4})/(\d{4})", sn)
            temp = temporada_de(liga[1], mm.group(1), mm.group(2)) if mm else sn
            partido("statsbomb", liga[0], temp, m["match_date"], m["home_team"]["home_team_name"], m["away_team"]["away_team_name"],
                    m.get("home_score"), m.get("away_score"), m["match_id"], {"eventos": (crudo / "statsbomb" / "events" / f"{m['match_id']}.json").exists()})
    # API-Football: fixtures_140_2023.json
    af = _por_codigo(con, "api-football")
    for f in (crudo / "api-football").glob("fixtures_*_*.json"):
        _, cod, anio = f.stem.split("_")
        liga = af.get(cod)
        if not liga: continue
        temp = temporada_de(liga[1], int(anio))
        for x in json.loads(f.read_text(encoding="utf-8")).get("response", []):
            partido("api-football", liga[0], temp, x["fixture"]["date"][:10], x["teams"]["home"]["name"], x["teams"]["away"]["name"],
                    x["goals"]["home"], x["goals"]["away"], x["fixture"]["id"])
    # ClubElo: elo_2025-01-15.csv → asignado a la liga por país y nivel
    pais_nivel = {(c, nv): l for l, c, nv in con.execute("SELECT c.liga_id, c.codigo, l.nivel FROM codigos c JOIN ligas l ON l.id=c.liga_id WHERE c.fuente='clubelo'")}
    for f in (crudo / "clubelo").glob("elo_*.csv"):
        fecha = f.stem[4:]
        for r in _leer_csv(f):
            liga = pais_nivel.get((r.get("Country"), _int(r.get("Level"))))
            con.execute("INSERT OR REPLACE INTO elo VALUES (?,?,?,?,?,?,?)", (fecha, r["Club"], clave(r["Club"]), r.get("Country"), _int(r.get("Level")), float(r["Elo"]), liga))
            n["clubelo"] = n.get("clubelo", 0) + 1
    _cargar_api_diario(con, crudo, af, clave, partido, n)
    _cargar_jugadores_temporada(con, crudo, af, n)
    _cargar_manual(con, crudo, n)
    con.commit()
    print("Cargado:", ", ".join(f"{k} {v}" for k, v in n.items()) or "nada (no hay descargas en datos/crudo)")


TERMINADOS = {"FT", "AET", "PEN"}


def _cargar_api_diario(con, crudo, af, clave, partido, n):
    """API-Football diario: fixtures por fecha, detalle por lotes de ids (estadísticas, alineaciones, eventos, jugadores) y clasificaciones."""
    base = crudo / "api-football" / "diario"
    def liga_temp(lg):
        liga = af.get(str(lg["id"]))
        return (liga[0], temporada_de(liga[1], int(lg["season"]))) if liga else (None, None)
    for f in sorted(base.glob("fechas/*.json")):
        for x in _json(f).get("response", []):
            liga, temp = liga_temp(x["league"])
            if not liga: continue
            partido("api-football", liga, temp, x["fixture"]["date"][:10], x["teams"]["home"]["name"], x["teams"]["away"]["name"],
                    x["goals"]["home"], x["goals"]["away"], x["fixture"]["id"], {"estado": x["fixture"].get("status", {}).get("short", "")})
    for f in sorted(base.glob("detalle/*.json")):
        for x in _json(f).get("response", []):
            liga, temp = liga_temp(x["league"])
            if not liga: continue
            idp, fecha = str(x["fixture"]["id"]), x["fixture"]["date"][:10]
            partido("api-football", liga, temp, fecha, x["teams"]["home"]["name"], x["teams"]["away"]["name"],
                    x["goals"]["home"], x["goals"]["away"], idp, {"estado": x["fixture"].get("status", {}).get("short", ""), "detalle": True})
            for tabla in ("estadisticas_equipo_partido", "alineaciones", "eventos_partido", "jugadores_partido"):
                con.execute(f"DELETE FROM {tabla} WHERE fuente='api-football' AND id_partido=?", (idp,))
            for s in x.get("statistics", []):
                eq = s["team"]["name"]
                for st in s.get("statistics", []):
                    con.execute("INSERT OR REPLACE INTO estadisticas_equipo_partido VALUES (?,?,?,?,?,?,?,?)",
                                ("api-football", idp, liga, temp, eq, clave(eq), st["type"], None if st["value"] is None else str(st["value"])))
                    n["estadisticas"] = n.get("estadisticas", 0) + 1
            for al in x.get("lineups", []):
                eq = al["team"]["name"]
                for titular, lista in ((1, al.get("startXI", [])), (0, al.get("substitutes", []))):
                    for j in lista:
                        j = j["player"]
                        con.execute("INSERT OR REPLACE INTO alineaciones VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                    ("api-football", idp, liga, temp, eq, al.get("formation"), (al.get("coach") or {}).get("name"),
                                     str(j.get("id")), j.get("name"), j.get("number"), j.get("pos"), titular, j.get("grid")))
                        n["alineaciones"] = n.get("alineaciones", 0) + 1
            for i, e in enumerate(x.get("events", [])):
                con.execute("INSERT OR REPLACE INTO eventos_partido VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            ("api-football", idp, liga, temp, i, e["time"].get("elapsed"), e["time"].get("extra"), e["team"]["name"],
                             str((e.get("player") or {}).get("id")), (e.get("player") or {}).get("name"), (e.get("assist") or {}).get("name"),
                             e.get("type"), e.get("detail")))
                n["eventos"] = n.get("eventos", 0) + 1
            for eqj in x.get("players", []):
                eq = eqj["team"]["name"]
                for pj in eqj.get("players", []):
                    jug, st = pj["player"], (pj.get("statistics") or [{}])[0]
                    g, ps, du, dr, fo, ca, sh, ta = (st.get(k) or {} for k in ("games", "passes", "duels", "dribbles", "fouls", "cards", "shots", "tackles"))
                    gl = st.get("goals") or {}
                    con.execute("INSERT OR REPLACE INTO jugadores_partido VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                ("api-football", idp, liga, temp, fecha, eq, str(jug.get("id")), jug.get("name"), _int(g.get("minutes")), g.get("position"),
                                 _num(g.get("rating")), _int(gl.get("total")), _int(gl.get("assists")), _int(sh.get("total")), _int(sh.get("on")),
                                 _int(ps.get("total")), _int(ps.get("key")), _num(str(ps.get("accuracy") or "").rstrip("%")), _int(ta.get("total")),
                                 _int(ta.get("interceptions")), _int(du.get("total")), _int(du.get("won")), _int(dr.get("attempts")), _int(dr.get("success")),
                                 _int(fo.get("committed")), _int(fo.get("drawn")), _int(ca.get("yellow")), _int(ca.get("red")),
                                 json.dumps(st, ensure_ascii=False)))
                    n["jugadores_partido"] = n.get("jugadores_partido", 0) + 1
    for f in sorted(base.glob("clasificacion/*/*.json")):
        fecha_dato = f.parent.name
        for x in _json(f).get("response", []):
            liga, temp = liga_temp(x["league"])
            if not liga: continue
            for grupo in x["league"].get("standings", []):
                for r in grupo:
                    t, al = r["team"]["name"], r.get("all") or {}
                    con.execute("INSERT OR REPLACE INTO clasificacion VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                ("api-football", liga, temp, fecha_dato, r.get("group") or "", r.get("rank"), t, clave(t), al.get("played"), al.get("win"),
                                 al.get("draw"), al.get("lose"), (al.get("goals") or {}).get("for"), (al.get("goals") or {}).get("against"),
                                 r.get("points"), r.get("form")))
                    n["clasificacion"] = n.get("clasificacion", 0) + 1


def _cargar_jugadores_temporada(con, crudo, af, n):
    for f in sorted((crudo / "api-football").glob("players_*_*_p*.json")):
        m = re.match(r"players_(\d+)_(\d{4})_p\d+$", f.stem)
        liga = af.get(m.group(1)) if m else None
        if not liga: continue
        temp = temporada_de(liga[1], int(m.group(2)))
        for x in _json(f).get("response", []):
            p = x["player"]
            for st in x.get("statistics", []):
                if str((st.get("league") or {}).get("id", m.group(1))) != m.group(1): continue
                g, gl = st.get("games") or {}, st.get("goals") or {}
                con.execute("INSERT OR REPLACE INTO jugadores_temporada VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            ("api-football", liga[0], temp, str(p.get("id")), p.get("name"), (st.get("team") or {}).get("name"), _int(p.get("age")),
                             p.get("nationality"), g.get("position"), _int(g.get("appearences")), _int(g.get("minutes")), _int(gl.get("total")),
                             _int(gl.get("assists")), _num(g.get("rating")), json.dumps(st, ensure_ascii=False)))
                n["jugadores_temporada"] = n.get("jugadores_temporada", 0) + 1


def _cargar_manual(con, crudo, n):
    """Exportaciones manuales (FBref «Share & Export», notas de Transfermarkt…) importadas con conectar.py importar."""
    for f in sorted(crudo.glob("*/manual/*.csv")):
        rel = str(f.relative_to(crudo))
        if con.execute("SELECT 1 FROM importaciones WHERE archivo=?", (rel,)).fetchone(): continue
        filas = _leer_csv_manual(f)
        for i, r in enumerate(filas):
            con.execute("INSERT OR REPLACE INTO datos_manuales VALUES (?,?,?,?)", (rel, f.parts[-3], i, json.dumps(r, ensure_ascii=False)))
        con.execute("INSERT OR REPLACE INTO importaciones VALUES (?,?,?,?,?)",
                    (rel, f.parts[-3], f.name[:8], len(filas), ",".join(filas[0].keys()) if filas else ""))
        n["manual"] = n.get("manual", 0) + len(filas)


def _leer_csv_manual(f):
    """CSV con una o dos filas de cabecera (FBref pone una fila de grupos encima de la de columnas)."""
    lineas = [l for l in f.read_bytes().decode("utf-8-sig", errors="replace").splitlines() if l.strip()]
    filas = list(csv.reader(lineas))
    if len(filas) > 2 and sum(1 for c in filas[0] if not c.strip()) > len(filas[0]) / 3:
        grupos, cab = filas[0], filas[1]
        cab = [(f"{g.strip()} · {c}" if g.strip() and not g.startswith("Unnamed") else c) for g, c in zip(grupos + [""] * len(cab), cab)]
        filas = [cab] + filas[2:]
    cab, vistas = [], {}
    for c in filas[0]:
        c = c.strip() or "col"; vistas[c] = vistas.get(c, 0) + 1
        cab.append(c if vistas[c] == 1 else f"{c}_{vistas[c]}")
    return [dict(zip(cab, r)) for r in filas[1:] if any(x.strip() for x in r) and r[:len(cab)] != filas[0][:len(r)]]


def _json(f):
    try: return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}


def _num(x):
    try: return float(x)
    except (TypeError, ValueError): return None


def _leer_csv(f):
    txt = f.read_bytes().decode("utf-8-sig", errors="replace")
    return list(csv.DictReader(txt.splitlines()))


def _int(x):
    try: return int(float(x))
    except (TypeError, ValueError): return None


def _fecha(d):
    m = re.match(r"(\d{2})/(\d{2})/(\d{2,4})", d or "")
    if not m: return d
    y = m.group(3); y = ("20" + y) if len(y) == 2 else y
    return f"{y}-{m.group(2)}-{m.group(1)}"


CONSULTAS = {
    "ligas": "SELECT l.id, l.nombre, l.pais, l.nivel, l.genero, l.interes, group_concat(c.fuente || ':' || c.codigo || (CASE c.estado WHEN 'verificado' THEN ' ✓' WHEN 'revision' THEN ' ?' ELSE '' END), '  ') AS codigos FROM ligas l LEFT JOIN codigos c ON c.liga_id=l.id GROUP BY l.id ORDER BY l.interes, l.pais, l.nivel",
    "cobertura": "SELECT liga_id, temporada, fuente, count(*) AS partidos, sum(goles_local IS NOT NULL) AS con_resultado FROM partidos {w} GROUP BY liga_id, temporada, fuente ORDER BY liga_id, temporada, fuente",
    "partidos": "SELECT fuente, liga_id, temporada, fecha, local, goles_local, goles_visitante, visitante FROM partidos {w} ORDER BY fecha",
    "equipos": "SELECT clave, group_concat(DISTINCT fuente || ':' || nombre_fuente) AS nombres FROM equipos GROUP BY clave ORDER BY clave",
    "elo": "SELECT fecha, liga_id, club, round(elo) AS elo FROM elo {w} ORDER BY fecha, elo DESC",
    "clasificacion": "SELECT liga_id, temporada, fecha_dato, posicion, equipo, pj, g, e, p, gf, gc, puntos, forma FROM clasificacion c {w} AND fecha_dato = (SELECT max(fecha_dato) FROM clasificacion x WHERE x.liga_id=c.liga_id AND x.temporada=c.temporada) ORDER BY liga_id, temporada, grupo, posicion",
    "jugadores": "SELECT liga_id, temporada, jugador, equipo, count(*) AS pj, sum(minutos) AS minutos, sum(goles) AS goles, sum(asistencias) AS asist, sum(tiros) AS tiros, sum(pases_clave) AS pases_clave, round(avg(nota), 2) AS nota FROM jugadores_partido {w} GROUP BY liga_id, temporada, jugador_id, equipo ORDER BY minutos DESC",
    "estadisticas": "SELECT liga_id, temporada, equipo, tipo, count(*) AS partidos, round(avg(CAST(replace(valor, '%', '') AS REAL)), 2) AS media FROM estadisticas_equipo_partido {w} GROUP BY liga_id, temporada, equipo, tipo ORDER BY equipo, tipo",
    "manual": "SELECT fuente, archivo, fecha, filas, substr(columnas, 1, 80) AS columnas FROM importaciones ORDER BY fecha DESC",
    "extracciones": "SELECT * FROM extracciones ORDER BY fecha_utc DESC LIMIT 40",
}


TABLAS = ("ligas", "codigos", "equipos", "partidos", "elo", "estadisticas_equipo_partido", "alineaciones", "eventos_partido",
          "jugadores_partido", "clasificacion", "jugadores_temporada", "importaciones", "datos_manuales", "extracciones")


def cmd_consultar(a):
    con = conectar_bd(); cond, par = [], []
    if a.liga: cond.append("liga_id = ?"); par.append(a.liga)
    if a.temporada and a.que != "elo": cond.append("temporada = ?"); par.append(a.temporada)
    w = ("WHERE " + " AND ".join(cond)) if cond else ""
    if a.que == "clasificacion": w = w or "WHERE 1=1"
    sql = CONSULTAS[a.que].format(w=w)
    if a.que in ("ligas", "equipos", "manual", "extracciones"): par = []
    _imprimir(con.execute(sql, par), a.csv)


def cmd_sql(a):
    if not re.match(r"\s*(select|with)\b", a.consulta, re.I): sys.exit("Solo consultas de lectura (SELECT / WITH).")
    _imprimir(conectar_bd().execute(a.consulta), a.csv)


def cmd_exportar(a):
    con = conectar_bd(); dest = carpeta_datos() / "procesado"; dest.mkdir(exist_ok=True)
    cur = con.execute(f"SELECT * FROM {a.tabla}") if a.tabla in TABLAS else sys.exit("tabla desconocida")
    f = dest / f"{a.tabla}.csv"
    with f.open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h); w.writerow([d[0] for d in cur.description]); w.writerows(cur)
    print("Exportado:", f)


def _imprimir(cur, como_csv=False):
    cols = [d[0] for d in cur.description]; filas = cur.fetchall()
    if como_csv:
        w = csv.writer(sys.stdout); w.writerow(cols); w.writerows(filas); return
    anchos = [max(len(str(c)), *(len(str(f[i])) for f in filas)) if filas else len(c) for i, c in enumerate(cols)]
    anchos = [min(x, 60) for x in anchos]
    print("  ".join(c.ljust(anchos[i]) for i, c in enumerate(cols)))
    for f in filas: print("  ".join(str(v if v is not None else "")[:60].ljust(anchos[i]) for i, v in enumerate(f)))
    print(f"({len(filas)} filas)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="orden", required=True)
    sp.add_parser("init").set_defaults(f=cmd_init)
    p = sp.add_parser("sembrar"); p.add_argument("--archivo"); p.set_defaults(f=cmd_sembrar)
    sp.add_parser("resolver").set_defaults(f=cmd_resolver)
    p = sp.add_parser("sugerir"); p.add_argument("--liga", required=True); p.set_defaults(f=cmd_sugerir)
    sp.add_parser("cargar").set_defaults(f=cmd_cargar)
    p = sp.add_parser("consultar"); p.add_argument("que", choices=list(CONSULTAS)); p.add_argument("--liga"); p.add_argument("--temporada"); p.add_argument("--csv", action="store_true"); p.set_defaults(f=cmd_consultar)
    p = sp.add_parser("sql"); p.add_argument("consulta"); p.add_argument("--csv", action="store_true"); p.set_defaults(f=cmd_sql)
    p = sp.add_parser("exportar"); p.add_argument("tabla"); p.set_defaults(f=cmd_exportar)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
