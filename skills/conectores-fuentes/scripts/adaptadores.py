"""Adaptadores de fuentes: traducen «qué quiero» en peticiones concretas (URL, archivo local, cabeceras).

No hacen red: solo planifican. La descarga, el permiso, la caché y el manifiesto los gestiona conectar.py.
Cada petición lleva el nombre de la credencial que necesita, nunca su valor.
"""
from dataclasses import dataclass, field
import json, os, re
from pathlib import Path


@dataclass
class Peticion:
    fuente: str
    url: str
    destino: str                 # ruta relativa dentro de datos/crudo/<fuente>/
    cabeceras_credencial: dict = field(default_factory=dict)   # {"x-apisports-key": "APIFOOTBALL_KEY"}
    paginada: bool = False


# ---------------------------------------------------------------- temporadas

def temporada_canonica(t):
    """'2024-25', '2024/2025', '24/25', '2425', '2024' → '2024-25' o '2024' (año natural)."""
    t = str(t).strip()
    m = re.fullmatch(r"(\d{4})[-/](\d{2}|\d{4})", t)
    if m: return f"{m.group(1)}-{m.group(2)[-2:]}"
    m = re.fullmatch(r"(\d{2})[-/]?(\d{2})", t)
    if m and len(t) in (4, 5): return f"20{m.group(1)}-{m.group(2)}"
    if re.fullmatch(r"\d{4}", t): return t
    raise ValueError(f"temporada no reconocida: {t}")


def anio_inicio(t):
    return int(temporada_canonica(t)[:4])


def football_data_temporada(t):           # '2024-25' → '2425'
    c = temporada_canonica(t)
    if "-" not in c: raise ValueError("football-data usa temporadas de dos años en las ligas principales (p. ej. 2024-25)")
    return c[2:4] + c[5:7]


def statsbomb_nombre_temporada(t):        # '2020-21' → '2020/2021'; '1981' → '1981'
    c = temporada_canonica(t)
    return c if "-" not in c else f"{c[:4]}/{int(c[:4]) + 1}"


# ---------------------------------------------------------------- base URL

def base(fuente_cfg):
    """Permite sustituir la URL base (espejo propio, pruebas locales) con AGENTE_BASE_URL_<ID>."""
    var = "AGENTE_BASE_URL_" + fuente_cfg["id"].upper().replace("-", "_")
    return os.environ.get(var, fuente_cfg.get("base_url", "")).rstrip("/")


# ---------------------------------------------------------------- planificadores

def plan_statsbomb(cfg, op, a, crudo):
    b = base(cfg)
    if op == "competiciones":
        return [Peticion("statsbomb", f"{b}/competitions.json", "competitions.json")]
    if op == "partidos":
        comp, temp = a["competicion"], a.get("temporada_id")
        if temp is None:
            temp = statsbomb_temporada_id(crudo, comp, a["temporada"])
        return [Peticion("statsbomb", f"{b}/matches/{comp}/{temp}.json", f"matches/{comp}/{temp}.json")]
    if op in ("eventos", "alineaciones", "360"):
        carpeta = {"eventos": "events", "alineaciones": "lineups", "360": "three-sixty"}[op]
        ids = a.get("partidos") or statsbomb_partidos_en_cache(crudo, a["competicion"], a.get("temporada_id"), a.get("temporada"))
        ids = ids[: int(a.get("max_partidos") or 20)]
        return [Peticion("statsbomb", f"{b}/{carpeta}/{i}.json", f"{carpeta}/{i}.json") for i in ids]
    raise ValueError(f"statsbomb: operación desconocida {op}")


def statsbomb_temporada_id(crudo, comp, temporada):
    f = crudo / "statsbomb" / "competitions.json"
    if not f.exists():
        raise LookupError("primero descarga las competiciones de StatsBomb (operación 'competiciones')")
    nombre = statsbomb_nombre_temporada(temporada)
    for c in json.loads(f.read_text(encoding="utf-8")):
        if int(c["competition_id"]) == int(comp) and c["season_name"] == nombre:
            return c["season_id"]
    raise LookupError(f"StatsBomb no tiene la temporada {nombre} de la competición {comp} en sus datos abiertos")


def statsbomb_partidos_en_cache(crudo, comp, temp_id, temporada):
    if temp_id is None: temp_id = statsbomb_temporada_id(crudo, comp, temporada)
    f = crudo / "statsbomb" / "matches" / str(comp) / f"{temp_id}.json"
    if not f.exists():
        raise LookupError("primero descarga los partidos de esa competición y temporada (operación 'partidos')")
    return [m["match_id"] for m in json.loads(f.read_text(encoding="utf-8"))]


def plan_openfootball(cfg, op, a, crudo):
    if op != "temporada": raise ValueError("openfootball: solo la operación 'temporada'")
    t = temporada_canonica(a["temporada"])
    return [Peticion("openfootball", f"{base(cfg)}/{t}/{a['codigo']}.json", f"{t}/{a['codigo']}.json")]


def plan_football_data(cfg, op, a, crudo):
    if op != "temporada": raise ValueError("football-data: solo la operación 'temporada'")
    cod = a["codigo"]
    if len(cod) == 3 and cod.isalpha() and cod.isupper():      # ligas extra (ARG, BRA, USA…): un archivo con todas las temporadas
        return [Peticion("football-data", f"{base(cfg)}/new/{cod}.csv", f"new/{cod}.csv")]
    s = football_data_temporada(a["temporada"])
    return [Peticion("football-data", f"{base(cfg)}/mmz4281/{s}/{cod}.csv", f"mmz4281/{s}/{cod}.csv")]


def plan_clubelo(cfg, op, a, crudo):
    if op != "fecha": raise ValueError("clubelo: solo la operación 'fecha' (AAAA-MM-DD)")
    return [Peticion("clubelo", f"{base(cfg)}/{a['fecha']}", f"elo_{a['fecha']}.csv")]


def plan_api_football(cfg, op, a, crudo):
    b, k = base(cfg), {"x-apisports-key": "APIFOOTBALL_KEY"}
    if op == "status": return [Peticion("api-football", f"{b}/status", "status.json", k)]
    if op == "ligas": return [Peticion("api-football", f"{b}/leagues", "leagues.json", k)]
    liga, temp = a["codigo"], anio_inicio(a["temporada"])
    rutas = {
        "partidos": ("fixtures", f"league={liga}&season={temp}"),
        "clasificacion": ("standings", f"league={liga}&season={temp}"),
        "equipos": ("teams", f"league={liga}&season={temp}"),
        "jugadores": ("players", f"league={liga}&season={temp}&page=1"),
        "goleadores": ("players/topscorers", f"league={liga}&season={temp}"),
    }
    if op not in rutas: raise ValueError(f"api-football: operación desconocida {op}")
    ep, q = rutas[op]
    return [Peticion("api-football", f"{b}/{ep}?{q}", f"{ep.replace('/', '_')}_{liga}_{temp}" + ("_p1" if op == "jugadores" else "") + ".json", k,
                     paginada=(op == "jugadores"))]


PLANIFICADORES = {
    "statsbomb": plan_statsbomb,
    "openfootball": plan_openfootball,
    "football-data": plan_football_data,
    "clubelo": plan_clubelo,
    "api-football": plan_api_football,
}

OPERACIONES = {
    "statsbomb": "competiciones | partidos --competicion 11 --temporada 2020-21 | eventos|alineaciones|360 --competicion 11 --temporada 2020-21 [--max-partidos 20]",
    "openfootball": "temporada --codigo es.1 --temporada 2024-25",
    "football-data": "temporada --codigo SP1 --temporada 2024-25  (ligas extra: --codigo ARG, un archivo con todas las temporadas)",
    "clubelo": "fecha --fecha 2025-01-15",
    "api-football": "status | ligas | partidos|clasificacion|equipos|jugadores|goleadores --codigo 140 --temporada 2023-24",
    "kaggle": "buscar --texto football | dataset --codigo propietario/nombre",
    "soccernet": "etiquetas [--partes train,valid,test]  (vídeos solo con SOCCERNET_PASSWORD tras firmar el NDA)",
}
