#!/usr/bin/env python3
"""Extracción diaria a la base local (datos/ligas.sqlite) de todas las ligas de interés.

Solo usa fuentes con acceso autorizado: API-Football (clave gratuita), Football-Data.co.uk, OpenFootball,
ClubElo y StatsBomb Open Data. Las webs que prohíben el acceso automatizado (FBref, Transfermarkt, Sofascore,
FotMob, WhoScored, Understat, Opta Analyst, WorldFootball, StatBunker, Soccerway, Flashscore) no se descargan:
sus exportaciones manuales entran con  conectar.py importar  y se cargan en la misma base.

Órdenes:
  plan      [--fecha AAAA-MM-DD]                  sin red: qué haría hoy y cuánta cuota gastaría
  ejecutar  --online [--si] [--fecha AAAA-MM-DD]  descarga lo del día, rellena huecos con la cuota que sobre y carga la base
  estado                                          sin red: últimas extracciones, huecos pendientes y cuota de hoy
  programar [--hora 07:15] [--crear]             tarea diaria del sistema (Programador de tareas de Windows o cron)

Orden de prioridad del día (API-Football, dentro del tope conexion.api_football_max_dia menos extraccion.reserva_api):
  1. partidos de ayer y de hoy de TODO el mundo con 1 petición por fecha (se filtran las ligas de interés)
  2. detalle de los partidos terminados (estadísticas, alineaciones, eventos y jugadores) en lotes de 20 por petición
  3. clasificación de las ligas que jugaron ayer
  4. con lo que sobre: calendario de la temporada de cada liga, detalle de partidos antiguos y jugadores por temporada
Los archivos de Football-Data, OpenFootball y ClubElo no gastan cuota y se refrescan una vez al día.
"""
import argparse, datetime, json, os, platform, shlex, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import adaptadores as ad  # noqa: E402
import conectar as cn  # noqa: E402
import base_ligas as bl  # noqa: E402

CLAVE_API = {"x-apisports-key": "APIFOOTBALL_KEY"}
TERMINADOS = {"FT", "AET", "PEN"}


def p(seccion_clave, defecto):
    return cn.parametro("extraccion", seccion_clave, defecto)


# ---------------------------------------------------------------- temporadas actuales

def temporada_actual(calendario, hoy):
    """Año de inicio de la temporada en curso: europeo de julio a junio; anual = año natural."""
    if calendario == "anual": return hoy.year
    return hoy.year if hoy.month >= 7 else hoy.year - 1


def ligas_activas(con):
    """Ligas de interés con sus códigos utilizables (no en revisión)."""
    tope = int(p("interes_max", 3))
    filas = con.execute("SELECT id, calendario, interes FROM ligas WHERE interes <= ? ORDER BY interes, id", (tope,)).fetchall()
    return [(i, cal, inter, bl.codigos_liga(con, i)) for i, cal, inter in filas]


# ---------------------------------------------------------------- estado entre días

def _estado_archivo(datos):
    return datos / ".extraccion" / "estado.json"


def leer_estado(datos):
    try: return json.loads(_estado_archivo(datos).read_text(encoding="utf-8"))
    except (OSError, ValueError): return {"detalle": [], "calendario": {}, "jugadores": {}, "sin_plan": {}}


def guardar_estado(datos, e):
    f = _estado_archivo(datos); f.parent.mkdir(parents=True, exist_ok=True)
    e["detalle"] = sorted(set(map(str, e["detalle"])))
    f.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- planificación

def peticiones_archivos(ligas, hoy, cfgs):
    """Fuentes sin cuota: un archivo por liga y día (temporada en curso)."""
    res = []
    for liga, cal, _, cod in ligas:
        t = temporada_actual(cal, hoy)
        temp = f"{t}-{str(t + 1)[-2:]}" if cal != "anual" else str(t)
        if cod.get("football-data"):        # los códigos de 3 letras (ARG, BRA, AUT…) son un archivo con todas las temporadas
            res += ad.plan_football_data(cfgs["football-data"], "temporada", {"codigo": cod["football-data"], "temporada": f"{t}-{str(t + 1)[-2:]}"}, None)
        if cod.get("openfootball"):
            res += ad.plan_openfootball(cfgs["openfootball"], "temporada", {"codigo": cod["openfootball"], "temporada": temp}, None)
    vistos, unicos = set(), []
    for x in res:
        if x.url not in vistos: vistos.add(x.url); unicos.append(x)
    if any(cod.get("clubelo") for *_, cod in ligas):
        unicos += ad.plan_clubelo(cfgs["clubelo"], "fecha", {"fecha": hoy.isoformat()}, None)
    return unicos


def api_fecha(cfg, d):
    return ad.Peticion("api-football", f"{ad.base(cfg)}/fixtures?date={d}", f"diario/fechas/{d}.json", CLAVE_API)


def api_detalle(cfg, ids):
    ids = sorted(int(i) for i in ids)
    return ad.Peticion("api-football", f"{ad.base(cfg)}/fixtures?ids={'-'.join(map(str, ids))}", f"diario/detalle/{ids[0]}_{ids[-1]}_{len(ids)}.json", CLAVE_API)


def api_clasificacion(cfg, liga, season, hoy):
    return ad.Peticion("api-football", f"{ad.base(cfg)}/standings?league={liga}&season={season}", f"diario/clasificacion/{hoy}/{liga}_{season}.json", CLAVE_API)


def api_calendario(cfg, liga, season):
    return ad.Peticion("api-football", f"{ad.base(cfg)}/fixtures?league={liga}&season={season}", f"fixtures_{liga}_{season}.json", CLAVE_API)


def api_jugadores(cfg, liga, season, pagina):
    return ad.Peticion("api-football", f"{ad.base(cfg)}/players?league={liga}&season={season}&page={pagina}", f"players_{liga}_{season}_p{pagina}.json", CLAVE_API)


def partidos_de_archivo(ruta, codigos_api):
    """(id, liga_api, season, estado) de un archivo de fixtures, solo de ligas de interés."""
    try: r = json.loads(Path(ruta).read_text(encoding="utf-8")).get("response", [])
    except (OSError, ValueError): return []
    return [(str(x["fixture"]["id"]), str(x["league"]["id"]), x["league"].get("season"), x["fixture"].get("status", {}).get("short", ""))
            for x in r if str(x.get("league", {}).get("id")) in codigos_api]


# ---------------------------------------------------------------- ejecución

class Presupuesto:
    def __init__(self, datos):
        self.datos = datos
        self.tope = int(cn.parametro("conexion", "api_football_max_dia", 90)) - int(p("reserva_api", 5))
    def queda(self):
        return max(0, self.tope - cn.cuota_usada(self.datos, "api-football"))


def bajar(pet, cfgs, datos, informe, refrescar=False):
    """Una petición; devuelve la ruta o None. Los errores de plan marcan la liga-temporada y siguen; los demás paran la API."""
    try:
        estado, ruta = cn.bajar(pet, cfgs, datos, refrescar)
    except cn.Parar as e:
        msg = str(e)
        if msg.startswith("API-Football responde con error"):
            informe["errores_plan"].append((pet.url.split("?")[-1], msg)); return "plan", None
        raise
    informe[pet.fuente][estado] = informe[pet.fuente].get(estado, 0) + 1
    return estado, ruta


def ejecutar(a, hoy, simular=False):
    cfgs, datos = cn.catalogo(), cn.carpeta_datos()
    datos.mkdir(parents=True, exist_ok=True)
    con = bl.conectar_bd(datos)
    if not con.execute("SELECT count(*) FROM ligas").fetchone()[0]:
        bl.cmd_sembrar(argparse.Namespace(archivo=None))
    ligas = ligas_activas(con)
    codigos_api = {cod["api-football"]: (liga, cal, inter) for liga, cal, inter, cod in ligas if cod.get("api-football")}
    fechas = [(hoy - datetime.timedelta(days=d)).isoformat() for d in range(int(p("dias_atras", 1)), -1, -1)]
    archivos = peticiones_archivos(ligas, hoy, cfgs)
    hay_clave = bool(cn.credencial("APIFOOTBALL_KEY"))
    pres = Presupuesto(datos)

    if simular:
        print(f"Plan del {hoy} · {len(ligas)} ligas de interés ({len(codigos_api)} con código de API-Football)")
        print(f"  Sin cuota: {len(archivos)} archivos (Football-Data, OpenFootball, ClubElo)")
        if not hay_clave: print("  API-Football: sin clave (APIFOOTBALL_KEY). Ejecuta  conectar.py preparar api-football"); return
        print(f"  API-Football: {len(fechas)} peticiones por fecha + detalle en lotes de 20 + clasificaciones de las ligas que jugaron")
        print(f"  Cuota disponible hoy para la extracción: {pres.queda()} (tope {pres.tope}, reserva {p('reserva_api', 5)})")
        print("  Lo que sobre se usa para rellenar huecos: calendario de temporada, detalle antiguo y jugadores por temporada.")
        return

    fuentes = ["football-data", "openfootball", "clubelo"] + (["api-football"] if hay_clave else [])
    cn.permiso(fuentes, a)
    informe = {f: {} for f in ("football-data", "openfootball", "clubelo", "statsbomb", "api-football")}
    informe.update({"errores_plan": [], "parada": None, "notas": []})
    estado = leer_estado(datos)

    # 1. Archivos sin cuota (un refresco al día)
    for pet in archivos:
        destino = datos / "crudo" / pet.fuente / pet.destino
        fresco = destino.exists() and datetime.date.fromtimestamp(destino.stat().st_mtime) >= hoy and pet.fuente != "clubelo"
        try: bajar(pet, cfgs, datos, informe, refrescar=not fresco and pet.fuente != "clubelo")
        except cn.Parar as e: informe["notas"].append(str(e))
    comp = datos / "crudo" / "statsbomb" / "competitions.json"
    if not comp.exists() or (datetime.date.today() - datetime.date.fromtimestamp(comp.stat().st_mtime)).days >= 7:
        try: bajar(ad.plan_statsbomb(cfgs["statsbomb"], "competiciones", {}, None)[0], cfgs, datos, informe, refrescar=True)
        except cn.Parar as e: informe["notas"].append(str(e))

    # 2. API-Football por prioridad
    if not hay_clave:
        informe["notas"].append("API-Football omitida: falta APIFOOTBALL_KEY (conectar.py preparar api-football)")
    else:
        cfg = cfgs["api-football"]
        try:
            terminados, jugaron = [], {}
            lg = datos / "crudo" / "api-football" / "leagues.json"          # lista de ligas: verifica códigos (1 petición al mes)
            if not lg.exists() or (datetime.date.today() - datetime.date.fromtimestamp(lg.stat().st_mtime)).days >= 30:
                bajar(ad.plan_api_football(cfg, "ligas", {}, None)[0], cfgs, datos, informe, refrescar=True)
            for d in fechas:
                if not pres.queda(): raise cn.Parar("cuota del día agotada")
                _, ruta = bajar(api_fecha(cfg, d), cfgs, datos, informe, refrescar=True)
                for idp, liga, season, est in partidos_de_archivo(ruta, codigos_api) if ruta else []:
                    if est in TERMINADOS:
                        terminados.append((codigos_api[liga][2], idp)); jugaron[(liga, season)] = codigos_api[liga][2]
            pendientes = [i for _, i in sorted(terminados) if i not in set(estado["detalle"])]
            hecho = _detalle(pendientes, cfg, cfgs, datos, informe, estado, pres)
            for (liga, season), _ in sorted(jugaron.items(), key=lambda x: x[1]):
                if not pres.queda(): raise cn.Parar("cuota del día agotada")
                if f"{liga}_{season}" in estado["sin_plan"]: continue
                r, _ = bajar(api_clasificacion(cfg, liga, season, hoy.isoformat()), cfgs, datos, informe)
                if r == "plan": estado["sin_plan"][f"{liga}_{season}"] = hoy.isoformat()
            _relleno(codigos_api, hoy, cfg, cfgs, datos, informe, estado, pres)
            informe["notas"].append(f"detalle de {hecho} partidos nuevos")
        except cn.Parar as e:
            informe["parada"] = str(e)
        guardar_estado(datos, estado)

    # 3. Carga en la base
    import contextlib, io
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        bl.cmd_resolver(argparse.Namespace())
        bl.cmd_cargar(argparse.Namespace())
    ahora = cn._ahora()
    for fuente in ("football-data", "openfootball", "clubelo", "statsbomb", "api-football"):
        r = informe[fuente]
        if r: con.execute("INSERT INTO extracciones VALUES (?,?,?,?,?,?)", (ahora, fuente, r.get("descargado", 0), r.get("cache", 0), r.get("no_existe", 0),
                                                                              (informe["parada"] or "") if fuente == "api-football" else ""))
    con.commit()
    _imprimir_informe(informe, salida.getvalue().strip(), cn.cuota_usada(datos, "api-football"), pres.tope)
    with (datos / ".extraccion" / "registro.jsonl").open("a", encoding="utf-8") as h:
        h.write(json.dumps({"fecha_utc": ahora, **{k: v for k, v in informe.items()}}, ensure_ascii=False) + "\n")


def _detalle(ids, cfg, cfgs, datos, informe, estado, pres):
    hecho = 0
    for i in range(0, len(ids), 20):
        if not pres.queda(): raise cn.Parar("cuota del día agotada")
        lote = ids[i:i + 20]
        r, ruta = bajar(api_detalle(cfg, lote), cfgs, datos, informe)
        if ruta:
            estado["detalle"] += lote; hecho += len(lote)
    return hecho


def _relleno(codigos_api, hoy, cfg, cfgs, datos, informe, estado, pres):
    """Con la cuota sobrante: calendario de cada liga, detalle de partidos ya jugados y jugadores por temporada."""
    orden = sorted(codigos_api.items(), key=lambda x: (x[1][2], x[1][0]))
    for liga, (lid, cal, _) in orden:                                   # a) calendario de la temporada (una vez)
        season = temporada_actual(cal, hoy); k = f"{liga}_{season}"
        if k in estado["calendario"] or k in estado["sin_plan"]: continue
        if not pres.queda(): raise cn.Parar("cuota del día agotada")
        r, ruta = bajar(api_calendario(cfg, liga, season), cfgs, datos, informe)
        if r == "plan": estado["sin_plan"][k] = hoy.isoformat()
        elif ruta or r == "no_existe": estado["calendario"][k] = hoy.isoformat()
    hechos = set(estado["detalle"])                                       # b) detalle de partidos ya jugados
    antiguos = []
    for k in estado["calendario"]:
        liga, season = k.split("_")
        for idp, _, _, est in partidos_de_archivo(datos / "crudo" / "api-football" / f"fixtures_{liga}_{season}.json", codigos_api):
            if est in TERMINADOS and idp not in hechos: antiguos.append((codigos_api[liga][2], idp))
    _detalle([i for _, i in sorted(antiguos)], cfg, cfgs, datos, informe, estado, pres)
    for liga, (lid, cal, _) in orden:                                   # c) jugadores por temporada (paginado, se reanuda)
        season = temporada_actual(cal, hoy); k = f"{liga}_{season}"
        if k in estado["sin_plan"]: continue
        cur = estado["jugadores"].get(k, {"siguiente": 1, "total": None, "fecha": ""})
        while cur["total"] is None or cur["siguiente"] <= cur["total"]:
            if not pres.queda(): estado["jugadores"][k] = cur; raise cn.Parar("cuota del día agotada")
            r, ruta = bajar(api_jugadores(cfg, liga, season, cur["siguiente"]), cfgs, datos, informe)
            if r == "plan": estado["sin_plan"][k] = hoy.isoformat(); break
            if not ruta: cur["total"] = cur["siguiente"] - 1; break
            try: cur["total"] = int(json.loads(ruta.read_text(encoding="utf-8"))["paging"]["total"])
            except (OSError, ValueError, KeyError): cur["total"] = cur["siguiente"]
            cur["siguiente"] += 1
        cur["fecha"] = hoy.isoformat(); estado["jugadores"][k] = cur


def _imprimir_informe(inf, carga, usadas, tope):
    print("Extracción diaria")
    for f in ("football-data", "openfootball", "clubelo", "statsbomb", "api-football"):
        r = inf[f]
        if r: print(f"  {f:14} descargados {r.get('descargado', 0)} · caché {r.get('cache', 0)} · no existen {r.get('no_existe', 0)}")
    print(f"  cuota API-Football usada hoy: {usadas} de {tope} para extracción")
    for url, msg in inf["errores_plan"][:8]: print(f"  sin acceso en tu plan: {url}")
    if inf["parada"]: print(f"  parada: {inf['parada']} (mañana sigue donde lo dejó)")
    for n in inf["notas"]: print(f"  nota: {n}")
    for linea in carga.splitlines(): print(f"  base: {linea.strip()}")


# ---------------------------------------------------------------- órdenes

def _hoy(a):
    return datetime.date.fromisoformat(a.fecha) if getattr(a, "fecha", None) else datetime.date.today()


def cmd_plan(a): ejecutar(a, _hoy(a), simular=True)


def cmd_ejecutar(a): ejecutar(a, _hoy(a))


def cmd_estado(a):
    datos = cn.carpeta_datos(); con = bl.conectar_bd(datos); e = leer_estado(datos)
    print(f"Cuota API-Football usada hoy: {cn.cuota_usada(datos, 'api-football')}")
    print(f"Partidos con detalle: {len(e['detalle'])} · calendarios bajados: {len(e['calendario'])} · sin acceso en tu plan: {len(e['sin_plan'])}")
    pend = {k: v for k, v in e["jugadores"].items() if v.get("total") is None or v["siguiente"] <= v["total"]}
    print(f"Jugadores por temporada pendientes: {len(pend)} ligas")
    for k in sorted(e["sin_plan"]): print("  sin acceso:", k)
    bl._imprimir(con.execute("SELECT fecha_utc, fuente, peticiones, cache, no_existe, nota FROM extracciones ORDER BY fecha_utc DESC LIMIT 15"))


def cmd_programar(a):
    """Programa la extracción diaria. Crear la tarea es el permiso del usuario para conectarse cada día (por eso lleva --si)."""
    py, script, carpeta = sys.executable, str(Path(__file__).resolve()), str(Path.cwd())
    if platform.system() == "Windows":
        tr = f'cmd /c cd /d "{carpeta}" && "{py}" "{script}" ejecutar --online --si >> "{carpeta}\\datos\\.extraccion\\diaria.log" 2>&1'
        orden = ["schtasks", "/Create", "/F", "/SC", "DAILY", "/ST", a.hora, "/TN", "AgenteScouting-ExtraccionDiaria", "/TR", tr]
        print("Tarea de Windows (Programador de tareas):\n  " + subprocess.list2cmdline(orden))
        if a.crear:
            (Path(carpeta) / "datos" / ".extraccion").mkdir(parents=True, exist_ok=True)
            r = subprocess.run(orden, capture_output=True, text=True); print(r.stdout or r.stderr)
        else:
            print("Repite con --crear para darla de alta. Para quitarla:  schtasks /Delete /TN AgenteScouting-ExtraccionDiaria /F")
    else:
        h, m = a.hora.split(":")
        linea = f"{int(m)} {int(h)} * * * cd {shlex.quote(carpeta)} && {shlex.quote(py)} {shlex.quote(script)} ejecutar --online --si >> datos/.extraccion/diaria.log 2>&1"
        print("Línea de cron (crontab -e):\n  " + linea)
        if a.crear: print("En macOS y Linux pégala tú con  crontab -e : el agente no edita tu crontab.")
    print("La clave se lee del llavero o de la variable APIFOOTBALL_KEY; no se escribe en la tarea.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="orden", required=True)
    x = sp.add_parser("plan"); x.add_argument("--fecha"); x.set_defaults(f=cmd_plan)
    x = sp.add_parser("ejecutar"); x.add_argument("--fecha"); x.add_argument("--online", action="store_true"); x.add_argument("--si", action="store_true")
    x.set_defaults(f=cmd_ejecutar)
    sp.add_parser("estado").set_defaults(f=cmd_estado)
    x = sp.add_parser("programar"); x.add_argument("--hora", default=p("hora", "07:15")); x.add_argument("--crear", action="store_true"); x.set_defaults(f=cmd_programar)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
