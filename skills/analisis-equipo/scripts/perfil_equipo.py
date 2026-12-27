#!/usr/bin/env python3
"""Perfil de un equipo frente a su liga, a partir de la base local (datos/ligas.sqlite). Sin red.

  python perfil_equipo.py --equipo "CD Atlántico" --liga ES1 --temporada 2026-27 [--ultimos 10] [--json] [--salida perfil.md]

Calcula por partido, a favor y en contra: goles, tiros, tiros a puerta, xG (si el proveedor lo da), posesión, córners,
faltas y tarjetas; goles por tramos de 15 minutos; sistemas usados; local frente a visitante. Compara cada indicador con
todos los equipos de la liga y marca SEÑALES (cuartil peor) y FORTALEZAS (cuartil mejor). Con menos partidos que
el mínimo, no marca nada: dice «muestra insuficiente».

Las señales son hipótesis para comprobar en vídeo, no conclusiones: el catálogo de causas y correcciones está en
skills/conocimiento-juego/references/catalogo_deficiencias.md.
"""
import argparse, json, sqlite3, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "conectores-fuentes" / "scripts"))
import base_ligas as bl  # noqa: E402

# indicador → (tipo en estadisticas_equipo_partido, ¿más es mejor?)
INDICADORES = {
    "tiros": ("Total Shots", True), "tiros_puerta": ("Shots on Goal", True), "xg": ("expected_goals", True),
    "posesion": ("Ball Possession", None), "corners": ("Corner Kicks", True), "faltas": ("Fouls", False),
    "amarillas": ("Yellow Cards", False),
}
PISTAS = {
    "goles_contra": "Encaja mucho: mira transiciones, defensa del área y tramos de los goles.",
    "tiros_contra": "Concede muchos tiros: distancias entre líneas, altura del bloque y presión sin orientar.",
    "xg_contra": "Concede ocasiones de calidad: pérdidas en zona de inicio o defensa del área.",
    "tiros_puerta_contra": "Concede muchos tiros a puerta: revisa al portero (PSxG) y la defensa del área.",
    "corners_contra": "Muchos córners en contra: centros laterales y defensa de banda.",
    "goles": "Marca poco: finalización, ocupación del área y último pase.",
    "tiros": "Genera pocos tiros: progresión y llegada al último tercio.",
    "xg": "Genera poca calidad de ocasión: tiros lejanos o forzados, poco juego en el área.",
    "tiros_puerta": "Poca precisión: calidad de remate y decisiones en el último pase.",
    "faltas": "Muchas faltas: temporización de los duelos y presión tardía.",
    "amarillas": "Muchas tarjetas: duelos mal temporizados o faltas tácticas frecuentes.",
    "puntos": "Suma poco para lo que genera o concede: compara puntos con xG a favor y en contra.",
}
TRAMOS = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90+"]


def tramo(m):
    m = m or 0
    return TRAMOS[min(5, max(0, (m - 1) // 15))] if m <= 90 else "76-90+"


def _num(v):
    try: return float(str(v).replace("%", ""))
    except (TypeError, ValueError): return None


def perfiles_liga(con, liga, temporada, ultimos=None):
    """Por equipo (clave): lista de partidos con indicadores a favor y en contra."""
    filas = con.execute("""SELECT id_fuente, fecha, clave_local, clave_visitante, local, visitante, goles_local, goles_visitante
                           FROM partidos WHERE fuente='api-football' AND liga_id=? AND temporada=? AND goles_local IS NOT NULL
                           ORDER BY fecha""", (liga, temporada)).fetchall()
    stats = defaultdict(dict)
    for idp, eq, tipo, valor in con.execute("""SELECT id_partido, clave_equipo, tipo, valor FROM estadisticas_equipo_partido
                                               WHERE liga_id=? AND temporada=?""", (liga, temporada)):
        stats[idp].setdefault(eq, {})[tipo] = _num(valor)
    nombres, equipos = {}, defaultdict(list)
    for idp, fecha, cl, cv, nl, nv, gl, gv in filas:
        nombres[cl], nombres[cv] = nl, nv
        for yo, el, gf, gc, local in ((cl, cv, gl, gv, True), (cv, cl, gv, gl, False)):
            fila = {"id": idp, "fecha": fecha, "local": local, "goles": gf, "goles_contra": gc, "puntos": 3 if gf > gc else (1 if gf == gc else 0)}
            s_yo, s_el = stats.get(idp, {}).get(yo, {}), stats.get(idp, {}).get(el, {})
            for k, (tipo, _) in INDICADORES.items():
                fila[k] = s_yo.get(tipo)
                if k != "posesion": fila[k + "_contra"] = s_el.get(tipo)
            equipos[yo].append(fila)
    if ultimos:
        equipos = {k: v[-ultimos:] for k, v in equipos.items()}
    return equipos, nombres


def medias(partidos):
    claves = [k for k in partidos[0] if k not in ("id", "fecha", "local")]
    res = {}
    for k in claves:
        vals = [p[k] for p in partidos if p[k] is not None]
        res[k] = round(statistics.mean(vals), 2) if vals else None
    return res


def direccion(k):
    if k in ("goles", "puntos"): return True
    if k == "goles_contra": return False
    base = k[:-7] if k.endswith("_contra") else k
    mejor = INDICADORES.get(base, (None, None))[1]
    if mejor is None: return None
    return (not mejor) if k.endswith("_contra") else mejor


def perfil(con, equipo, liga, temporada, ultimos=None, minimo=5):
    equipos, nombres = perfiles_liga(con, liga, temporada, ultimos)
    clave = bl.clave_equipo(equipo)
    if clave not in equipos:
        cand = [nombres[k] for k in equipos if clave in k or k in clave]
        raise SystemExit(f"No encuentro «{equipo}» con partidos de API-Football en {liga} {temporada}." + (f" ¿Quizá {', '.join(cand)}?" if cand else ""))
    pj = equipos[clave]
    liga_medias = {k: medias(v) for k, v in equipos.items() if v}
    yo = liga_medias[clave]
    tabla, senales, fortalezas = [], [], []
    for k, v in yo.items():
        otros = [m[k] for m in liga_medias.values() if m.get(k) is not None]
        if v is None or len(otros) < 3:
            tabla.append({"indicador": k, "equipo": v, "media_liga": None, "puesto": None, "de": len(otros)}); continue
        d = direccion(k)
        mejor = (lambda x: x > v) if d is not False else (lambda x: x < v)       # posesión (sin dirección): más arriba = puesto 1
        mejores, peores = sum(1 for x in otros if mejor(x)), sum(1 for x in otros if x != v and not mejor(x))
        fila = {"indicador": k, "equipo": v, "media_liga": round(statistics.mean(otros), 2), "puesto": mejores + 1, "de": len(otros)}
        tabla.append(fila)
        if d is None or len(pj) < minimo: continue
        cuartil = max(1, round(len(otros) / 4))
        if mejores >= len(otros) - cuartil: senales.append(fila)
        elif peores >= len(otros) - cuartil: fortalezas.append(fila)
    goles_tramo = {"a_favor": Counter(), "en_contra": Counter()}
    ids = [p["id"] for p in pj]
    if ids:
        marca = ",".join("?" * len(ids))
        for idp, eq, minuto in con.execute(f"""SELECT id_partido, equipo, minuto FROM eventos_partido
                                                WHERE tipo='Goal' AND detalle != 'Missed Penalty' AND id_partido IN ({marca})""", ids):
            lado = "a_favor" if bl.clave_equipo(eq) == clave else "en_contra"
            goles_tramo[lado][tramo(minuto)] += 1
        sistemas = Counter()
        for idp, eq, form in con.execute(f"SELECT DISTINCT id_partido, equipo, formacion FROM alineaciones WHERE id_partido IN ({marca})", ids):
            if bl.clave_equipo(eq) == clave and form: sistemas[form] += 1
    else:
        sistemas = Counter()
    casa = [p for p in pj if p["local"]]; fuera = [p for p in pj if not p["local"]]
    return {"equipo": nombres.get(clave, equipo), "liga": liga, "temporada": temporada, "partidos": len(pj), "minimo": minimo,
            "muestra_suficiente": len(pj) >= minimo, "tabla": tabla, "senales": senales, "fortalezas": fortalezas,
            "goles_por_tramo": {k: {t: v.get(t, 0) for t in TRAMOS} for k, v in goles_tramo.items()},
            "sistemas": dict(sistemas.most_common()),
            "local": medias(casa) if casa else {}, "visitante": medias(fuera) if fuera else {},
            "fuente": "API-Football (estadísticas por partido) vía base local"}


NOMBRES = {"goles": "Goles", "goles_contra": "Goles en contra", "puntos": "Puntos", "tiros": "Tiros", "tiros_contra": "Tiros en contra",
           "tiros_puerta": "Tiros a puerta", "tiros_puerta_contra": "Tiros a puerta en contra", "xg": "xG", "xg_contra": "xG en contra",
           "posesion": "Posesión (%)", "corners": "Córners", "corners_contra": "Córners en contra", "faltas": "Faltas",
           "faltas_contra": "Faltas recibidas", "amarillas": "Amarillas", "amarillas_contra": "Amarillas del rival"}


def a_markdown(r):
    L = [f"# Perfil de {r['equipo']} · {r['liga']} {r['temporada']}", "",
         f"Partidos con datos: {r['partidos']} · fuente: {r['fuente']} · comparación: todos los equipos de la liga con datos (incluido este).", ""]
    if not r["muestra_suficiente"]:
        L += [f"**Muestra insuficiente** ({r['partidos']} partidos; mínimo {r['minimo']}): se muestran los números sin marcar señales.", ""]
    L += ["| Indicador por partido | Equipo | Media liga | Puesto |", "|---|---|---|---|"]
    for f in r["tabla"]:
        L.append(f"| {NOMBRES.get(f['indicador'], f['indicador'])} | {f['equipo'] if f['equipo'] is not None else '—'} | "
                 f"{f['media_liga'] if f['media_liga'] is not None else '—'} | {str(f['puesto']) + ' de ' + str(f['de']) if f['puesto'] else '—'} |")
    if r["senales"]:
        L += ["", "## Señales de debilidad (cuartil peor de la liga)"]
        for f in r["senales"]:
            L.append(f"- **{NOMBRES.get(f['indicador'], f['indicador'])}**: {f['equipo']} por partido (liga {f['media_liga']}; puesto {f['puesto']} de {f['de']}). "
                     f"{PISTAS.get(f['indicador'], '')}")
    if r["fortalezas"]:
        L += ["", "## Fortalezas (cuartil mejor)"]
        L += [f"- **{NOMBRES.get(f['indicador'], f['indicador'])}**: {f['equipo']} (liga {f['media_liga']}; puesto {f['puesto']} de {f['de']})." for f in r["fortalezas"]]
    L += ["", "## Goles por tramos de 15 minutos", "| Tramo | " + " | ".join(TRAMOS) + " |", "|---|" + "---|" * len(TRAMOS)]
    for lado, nombre in (("a_favor", "A favor"), ("en_contra", "En contra")):
        L.append(f"| {nombre} | " + " | ".join(str(r["goles_por_tramo"][lado][t]) for t in TRAMOS) + " |")
    if r["sistemas"]:
        L += ["", "## Sistemas de partida", ", ".join(f"{k} ({v})" for k, v in r["sistemas"].items())]
    if r["local"] and r["visitante"]:
        L += ["", "## Local y visitante", f"- Puntos por partido: local {r['local'].get('puntos')} · visitante {r['visitante'].get('puntos')}",
              f"- Goles en contra por partido: local {r['local'].get('goles_contra')} · visitante {r['visitante'].get('goles_contra')}"]
    L += ["", "> Las señales son hipótesis: confírmalas en vídeo con `analisis-equipo` y el catálogo de `conocimiento-juego`. "
              "Con datos por partido no se ve el juego sin balón (presión, distancias, desmarques)."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--equipo", required=True); ap.add_argument("--liga", required=True); ap.add_argument("--temporada", required=True)
    ap.add_argument("--ultimos", type=int); ap.add_argument("--minimo", type=int)
    ap.add_argument("--json", action="store_true"); ap.add_argument("--salida")
    a = ap.parse_args()
    sys.path.insert(0, str(AQUI.parents[1] / "conectores-fuentes" / "scripts"))
    import conectar as cn
    minimo = a.minimo or int(cn.parametro("analisis_equipo", "min_partidos", 5))
    con = sqlite3.connect(bl.carpeta_datos() / "ligas.sqlite")
    r = perfil(con, a.equipo, a.liga, a.temporada, a.ultimos, minimo)
    texto = json.dumps(r, ensure_ascii=False, indent=1) if a.json else a_markdown(r)
    if a.salida: Path(a.salida).write_text(texto, encoding="utf-8"); print("Escrito:", a.salida)
    else: print(texto)


if __name__ == "__main__":
    main()
