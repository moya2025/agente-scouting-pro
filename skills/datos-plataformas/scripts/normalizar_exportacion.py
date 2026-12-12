#!/usr/bin/env python3
"""Normaliza exportaciones de plataformas de scouting a un esquema común.

Fuentes reconocidas: Wyscout (Excel de Estadísticas o Advanced search, en español o inglés),
FBref (Share & Export, con fila de grupos de columnas), BeSoccer Pro (exportación de búsqueda) y
cualquier CSV/Excel genérico con un archivo de mapeo.

Uso:
  python normalizar_exportacion.py ARCHIVO.xlsx|csv [--fuente auto|wyscout|fbref|besoccer|generico]
         [--mapeo mapeo.json] [--competicion "..."] [--temporada "..."] [--min-minutos 450]
         [--salida jugadores_normalizados.csv]

Salida: CSV con columnas canónicas + todas las originales (prefijo src_), columnas *_p90 calculadas,
y un informe de calidad en JSON (contrato de observación: status, summary, checks, next_actions, artifacts).
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path
import pandas as pd

CANON = ["jugador", "equipo", "competicion", "temporada", "posicion", "edad", "nacimiento", "nacionalidad",
         "pie", "altura", "peso", "valor_mercado", "fin_contrato", "partidos", "titularidades", "minutos",
         "goles", "asistencias", "xg", "npxg", "xa", "tiros", "pases", "pases_precision", "duelos", "duelos_ganados_pct",
         "duelos_aereos", "duelos_aereos_ganados_pct", "regates", "regates_exito_pct", "centros", "recuperaciones",
         "intercepciones", "tarjetas_amarillas", "tarjetas_rojas", "elo", "potencial"]

ALIAS = {
    "jugador": ["jugador", "player", "nombre", "name"],
    "equipo": ["equipo", "team", "squad", "club", "equipo durante el periodo seleccionado"],
    "competicion": ["competicion", "competition", "comp", "liga", "league"],
    "temporada": ["temporada", "season"],
    "posicion": ["posicion", "position", "pos", "posicion especifica", "posicion principal"],
    "edad": ["edad", "age"],
    "nacimiento": ["fecha de nacimiento", "born", "ano", "birth", "nacimiento"],
    "nacionalidad": ["nacionalidad", "nation", "pais de nacimiento", "pasaporte", "nationality"],
    "pie": ["pie", "foot", "pie preferido"],
    "altura": ["altura", "height"],
    "peso": ["peso", "weight"],
    "valor_mercado": ["valor de mercado", "market value", "valor de mercado (transfermarkt)", "valor mercado"],
    "fin_contrato": ["vencimiento contrato", "contract expires", "fin contrato", "fin de contrato", "contrato hasta"],
    "partidos": ["partidos jugados", "matches played", "mp", "pj", "partidos"],
    "titularidades": ["titularidades", "starts"],
    "minutos": ["minutos jugados", "minutes played", "min", "minutos"],
    "goles": ["goles", "goals", "gls"],
    "asistencias": ["asistencias", "assists", "ast"],
    "xg": ["xg", "goles esperados", "expected goals"],
    "npxg": ["npxg"],
    "xa": ["xa", "xag", "asistencias esperadas", "expected assists"],
    "tiros": ["remates", "tiros", "shots", "sh"],
    "pases": ["pases", "passes", "att", "pases intentados"],
    "pases_precision": ["precision pases, %", "pases precisos, %", "accurate passes, %", "cmp%", "% pases"],
    "duelos": ["duelos", "duels"],
    "duelos_ganados_pct": ["duelos ganados, %", "duels won, %"],
    "duelos_aereos": ["duelos aereos en los 90", "aerial duels per 90", "duelos aereos"],
    "duelos_aereos_ganados_pct": ["duelos aereos ganados, %", "aerial duels won, %"],
    "regates": ["regates", "dribbles", "regates intentados"],
    "regates_exito_pct": ["regates realizados, %", "successful dribbles, %", "regates con exito %"],
    "centros": ["centros", "crosses"],
    "recuperaciones": ["recuperaciones", "recoveries", "balones recuperados"],
    "intercepciones": ["intercepciones", "interceptions", "int"],
    "tarjetas_amarillas": ["tarjetas amarillas", "yellow cards", "crdy", "amarillas"],
    "tarjetas_rojas": ["tarjetas rojas", "red cards", "crdr", "rojas"],
    "elo": ["elo"],
    "potencial": ["potencial", "potential"],
}
# columnas de conteo a las que se calcula *_p90 si no vienen ya por 90
CONTEO = ["goles", "asistencias", "xg", "npxg", "xa", "tiros", "pases", "duelos", "regates", "centros",
          "recuperaciones", "intercepciones"]



def parametro(seccion, clave, defecto):
    """Lee un parámetro: club/parametros.json (carpeta de trabajo o AGENTE_CLUB) > config/parametros.json del agente > defecto."""
    import json as _j, os as _o
    from pathlib import Path as _P
    rutas = []
    if _o.environ.get("AGENTE_CLUB"): rutas.append(_P(_o.environ["AGENTE_CLUB"]) / "parametros.json")
    rutas.append(_P.cwd() / "club" / "parametros.json")
    rutas += [p / "config" / "parametros.json" for p in _P(__file__).resolve().parents]
    for r in rutas:
        try:
            v = _j.loads(r.read_text(encoding="utf-8")).get(seccion, {}).get(clave)
            if v is not None: return v
        except (OSError, ValueError):
            continue
    return defecto

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    return re.sub(r"\s+", " ", s)


def leer(ruta, fuente):
    p = Path(ruta)
    if p.suffix.lower() in (".xlsx", ".xls"):
        crudo = pd.read_excel(p, header=None, nrows=3)
    else:
        raw = p.read_text(encoding="utf-8-sig", errors="replace")
        sep = ";" if raw.splitlines()[0].count(";") > raw.splitlines()[0].count(",") else ","
        crudo = pd.read_csv(p, header=None, nrows=3, sep=sep)
    fila0 = [norm(x) for x in crudo.iloc[0].tolist()]
    fila1 = [norm(x) for x in crudo.iloc[1].tolist()] if len(crudo) > 1 else []
    # FBref: primera fila = grupos ("playing time", "performance", "per 90 minutes"), segunda = cabeceras
    es_fbref = any(x in ("playing time", "performance", "per 90 minutes", "expected") for x in fila0) and \
        any(x in ("player", "squad") for x in fila1)
    header = 1 if es_fbref else 0
    if p.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(p, header=header)
    else:
        df = pd.read_csv(p, header=header, sep=sep)
    if fuente == "auto":
        cols = {norm(c) for c in df.columns}
        if es_fbref or {"squad", "90s"} & cols:
            fuente = "fbref"
        elif {"elo", "reap"} & cols or "potencial" in cols:
            fuente = "besoccer"
        elif {"minutos jugados", "minutes played"} & cols or "equipo durante el periodo seleccionado" in cols:
            fuente = "wyscout"
        else:
            fuente = "generico"
    return df, fuente


def renombrar(df, fuente, mapeo):
    ren, usados = {}, set()
    cols = list(df.columns)
    if fuente == "fbref":
        # columnas duplicadas por pandas (Gls.1, Ast.1, xG.1…) = bloque "Per 90 Minutes"
        for c in cols:
            m = re.match(r"^(.*)\.1$", str(c))
            if m:
                ren[c] = f"{norm(m.group(1))}_p90_src"
    for canon, alias in ALIAS.items():
        for c in cols:
            if c in ren or norm(c) in usados:
                continue
            if norm(c) in alias:
                ren[c] = canon; usados.add(norm(c)); break
    for orig, canon in (mapeo or {}).items():
        if orig in df.columns:
            ren[orig] = canon
    out = df.rename(columns=ren)
    # quitar filas de cabecera repetidas (FBref repite cabeceras cada 25 filas)
    if "jugador" in out.columns:
        out = out[out["jugador"].astype(str).str.lower().ne("player")]
    return out, ren


def a_num(s):
    if s.dtype.kind in "if":
        return s
    t = s.astype(str).str.replace(" ", "", regex=False).str.replace("%", "", regex=False)
    t = t.str.replace(r"(?<=\d)\.(?=\d{3}(\D|$))", "", regex=True).str.replace(",", ".", regex=False)
    return pd.to_numeric(t, errors="coerce")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo"); ap.add_argument("--fuente", default="auto"); ap.add_argument("--mapeo")
    ap.add_argument("--competicion"); ap.add_argument("--temporada"); ap.add_argument("--min-minutos", type=float, default=float(parametro("datos", "min_minutos_p90", 450)))
    ap.add_argument("--salida")
    a = ap.parse_args()
    mapeo = json.loads(Path(a.mapeo).read_text(encoding="utf-8")) if a.mapeo else None
    df, fuente = leer(a.archivo, a.fuente)
    src_cols = list(df.columns)
    df, ren = renombrar(df, fuente, mapeo)
    if a.competicion: df["competicion"] = a.competicion
    if a.temporada: df["temporada"] = a.temporada
    if "minutos" in df: df["minutos"] = a_num(df["minutos"])
    for c in CANON:
        if c in df and c not in ("jugador", "equipo", "competicion", "temporada", "posicion", "nacionalidad", "pie",
                                 "fin_contrato", "nacimiento"):
            df[c] = a_num(df[c])
    checks = []
    # filas resumen (Wyscout equipo: «Promedio» del equipo y de los adversarios; totales y medias de otras fuentes)
    resumen_re = re.compile(r"^(promedio|average|media|total|totales|league average|squad total|opponent total)\b", re.I)
    primeras = [c for c in df.columns[:3]]
    es_resumen = pd.Series(False, index=df.index)
    for c in primeras:
        es_resumen |= df[c].astype(str).str.strip().str.match(resumen_re)
    n_res = int(es_resumen.sum())
    salida_base = Path(a.salida or Path(a.archivo).with_name(Path(a.archivo).stem + "_normalizado.csv"))
    if n_res:
        df[es_resumen].to_csv(str(salida_base).replace(".csv", "_resumen.csv"), index=False, encoding="utf-8")
        df = df[~es_resumen].copy()
    checks.append({"check": "filas_resumen", "resultado": "aviso" if n_res else "pasa",
                   "detalle": f"{n_res} filas de promedio/total apartadas en *_resumen.csv (no son jugadores ni partidos)" if n_res
                   else "Sin filas de promedio/total"})
    # métricas derivadas marcadas con * en informes (calculadas por el agente)
    if "goles" in df and "tiros" in df:
        df["efectividad_tiro"] = (df["goles"] / df["tiros"]).round(3).where(df["tiros"] > 0)
    if "goles" in df and "xg" in df:
        df["goles_menos_xg"] = (df["goles"] - df["xg"]).round(2)
    # por 90
    if "minutos" in df:
        for c in CONTEO:
            if c in df and f"{c}_p90" not in df:
                df[f"{c}_p90"] = (df[c] / df["minutos"] * 90).round(3).where(df["minutos"] > 0)
        df["muestra_suficiente"] = df["minutos"] >= a.min_minutos
        pocos = int((~df["muestra_suficiente"]).sum())
        checks.append({"check": "muestra", "resultado": "aviso" if pocos else "pasa",
                       "detalle": f"{pocos} jugadores con menos de {a.min_minutos:.0f} min: sus valores por 90 no son comparables"})
    else:
        checks.append({"check": "minutos", "resultado": "falla", "detalle": "Sin columna de minutos: no se puede calcular por 90"})
    faltan = [c for c in ("jugador", "equipo", "posicion", "minutos") if c not in df]
    checks.append({"check": "columnas_clave", "resultado": "falla" if faltan else "pasa",
                   "detalle": "Faltan: " + ", ".join(faltan) if faltan else "jugador, equipo, posición y minutos presentes"})
    for c in ("competicion", "temporada"):
        if c not in df:
            checks.append({"check": c, "resultado": "aviso", "detalle": f"Indica --{c} para que el dato quede trazable"})
    dup = int(df.duplicated(subset=[c for c in ("jugador", "equipo") if c in df]).sum()) if "jugador" in df else 0
    checks.append({"check": "duplicados", "resultado": "aviso" if dup else "pasa", "detalle": f"{dup} filas duplicadas jugador+equipo"})
    if fuente == "fbref":
        sin_avanzadas = not any(c in df for c in ("xg", "npxg", "xa"))
        checks.append({"check": "fbref_2026", "resultado": "aviso" if sin_avanzadas else "pasa",
                       "detalle": "FBref sin estadísticas avanzadas desde el 20-01-2026: xG/xA deben venir de otra fuente" if sin_avanzadas else "Incluye columnas avanzadas (exportación anterior a 2026)"})
    orden = [c for c in CANON if c in df] + [c for c in df.columns if c not in CANON]
    df = df[orden]
    salida = salida_base
    df.to_csv(salida, index=False, encoding="utf-8")
    errores = [c for c in checks if c["resultado"] == "falla"]
    rep = {"status": "error" if errores else ("aviso" if any(c["resultado"] == "aviso" for c in checks) else "ok"),
           "summary": f"{fuente}: {len(df)} filas, {len([c for c in CANON if c in df])} columnas canónicas, {len(src_cols)} originales",
           "fuente": fuente, "mapeo_aplicado": {str(k): v for k, v in ren.items()}, "checks": checks,
           "next_actions": [c["detalle"] for c in checks if c["resultado"] != "pasa"] or ["Listo para graficos_scouting.py o Power BI"],
           "artifacts": [str(salida.resolve())]}
    Path(str(salida).replace(".csv", "_calidad.json")).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("status", "summary", "next_actions", "artifacts")}, ensure_ascii=False, indent=1))
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
