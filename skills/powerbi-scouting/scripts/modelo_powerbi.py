#!/usr/bin/env python3
"""Prepara un modelo en estrella para Power BI a partir de CSV normalizados (normalizar_exportacion.py),
eventos del codificador y el expediente de seguimiento.

Salida en la carpeta indicada:
  dim_jugador.csv · dim_equipo.csv · dim_competicion.csv · fact_rendimiento.csv
  [fact_eventos.csv si se pasa --eventos] · [fact_seguimiento.csv si se pasa --seguimiento]
  LEEME_POWERBI.md con relaciones, medidas DAX y páginas sugeridas.

Uso: python modelo_powerbi.py --datos a_normalizado.csv [b_normalizado.csv …] --salida modelo_pbi [--eventos eventos.csv] [--seguimiento seguimiento.csv]
"""
import argparse, hashlib
from pathlib import Path
import pandas as pd


def clave(*partes):
    return hashlib.md5("|".join(str(p).strip().lower() for p in partes).encode()).hexdigest()[:10]


DAX = r"""
## Relaciones (una a varias, dirección única)
- dim_jugador[id_jugador] → fact_rendimiento[id_jugador], fact_eventos[id_jugador], fact_seguimiento[id_jugador]
- dim_equipo[id_equipo] → fact_rendimiento[id_equipo]
- dim_competicion[id_competicion] → fact_rendimiento[id_competicion]

## Medidas DAX
```
Minutos = SUM ( fact_rendimiento[minutos] )
Goles = SUM ( fact_rendimiento[goles] )
Goles p90 = DIVIDE ( [Goles] * 90, [Minutos] )
xG p90 = DIVIDE ( SUM ( fact_rendimiento[xg] ) * 90, [Minutos] )
Goles - xG = [Goles] - SUM ( fact_rendimiento[xg] )
Media grupo Goles p90 =
    CALCULATE ( [Goles p90], ALLSELECTED ( dim_jugador ) )
Percentil Goles p90 =
    VAR v = [Goles p90]
    VAR t = ALLSELECTED ( dim_jugador[id_jugador] )
    RETURN DIVIDE ( COUNTROWS ( FILTER ( t, [Goles p90] <= v ) ), COUNTROWS ( t ) )
Muestra suficiente = IF ( [Minutos] >= 900, "Sí", "No" )
Eventos + = CALCULATE ( COUNTROWS ( fact_eventos ), fact_eventos[signo] = "+" )
Eventos - = CALCULATE ( COUNTROWS ( fact_eventos ), fact_eventos[signo] = "-" )
Balance acciones = [Eventos +] - [Eventos -]
Última valoración =
    VAR f = MAX ( fact_seguimiento[fecha] )
    RETURN CALCULATE ( MAX ( fact_seguimiento[valoracion] ), fact_seguimiento[fecha] = f )
```

## Páginas sugeridas
1. **Buscador**: segmentadores de competición, posición, edad, minutos (filtro de página ≥ 900) + tabla con medidas.
2. **Cuadrantes**: dispersión con dos medidas p90 y líneas de media (Análisis → Línea media).
3. **Jugador**: tarjetas (minutos, goles p90, xG p90, percentiles) + evolución de valoraciones del seguimiento.
4. **Vídeo**: eventos por fase y signo del codificador (matriz fase × etiqueta).
Regla: no comparar sin filtro de muestra mínima; rotular fuente y corte en cada página.
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datos", nargs="+", required=True); ap.add_argument("--salida", required=True)
    ap.add_argument("--eventos"); ap.add_argument("--seguimiento")
    a = ap.parse_args(); out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    df = pd.concat([pd.read_csv(p) for p in a.datos], ignore_index=True)
    for c in ("competicion", "temporada", "equipo", "posicion"):
        if c not in df: df[c] = ""
    df["id_jugador"] = [clave(r.jugador, r.get("nacimiento", "")) for _, r in df.iterrows()]
    df["id_equipo"] = [clave(e) for e in df["equipo"]]
    df["id_competicion"] = [clave(c, t) for c, t in zip(df["competicion"], df["temporada"])]
    dj = [c for c in ("id_jugador", "jugador", "nacimiento", "edad", "nacionalidad", "pie", "altura", "posicion", "valor_mercado", "fin_contrato") if c in df]
    df[dj].drop_duplicates("id_jugador").to_csv(out / "dim_jugador.csv", index=False)
    df[["id_equipo", "equipo"]].drop_duplicates().to_csv(out / "dim_equipo.csv", index=False)
    df[["id_competicion", "competicion", "temporada"]].drop_duplicates().to_csv(out / "dim_competicion.csv", index=False)
    num = [c for c in df.columns if df[c].dtype.kind in "if" and c not in ("edad", "altura", "peso", "valor_mercado")]
    df[["id_jugador", "id_equipo", "id_competicion"] + num].to_csv(out / "fact_rendimiento.csv", index=False)
    hechos = ["fact_rendimiento"]
    if a.eventos:
        raw = Path(a.eventos).read_text(encoding="utf-8-sig"); sep = ";" if raw.splitlines()[0].count(";") >= raw.splitlines()[0].count(",") else ","
        ev = pd.read_csv(a.eventos, sep=sep)
        ev["id_jugador"] = [clave(j, "") for j in ev.get("jugador", "")]
        ev.to_csv(out / "fact_eventos.csv", index=False); hechos.append("fact_eventos")
    if a.seguimiento:
        sg = pd.read_csv(a.seguimiento); sg["id_jugador"] = [clave(j, "") for j in sg["jugador"]]
        sg.to_csv(out / "fact_seguimiento.csv", index=False); hechos.append("fact_seguimiento")
    (out / "LEEME_POWERBI.md").write_text("# Modelo para Power BI\n\nCarga todos los CSV con Obtener datos → Texto/CSV.\n" + DAX, encoding="utf-8")
    print(f"{len(df)} filas · {df['id_jugador'].nunique()} jugadores · hechos: {', '.join(hechos)} → {out.resolve()}")


if __name__ == "__main__":
    main()
