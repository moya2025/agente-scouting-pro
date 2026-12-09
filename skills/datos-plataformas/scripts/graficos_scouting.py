#!/usr/bin/env python3
"""Gráficos de scouting a partir de un CSV normalizado (normalizar_exportacion.py).

Tipos:
  cuadrantes  dispersión X/Y con líneas en la media (o mediana) y 4 cuadrantes rotulados
  ranking     barras horizontales ordenadas de una métrica
  radar       percentiles de 1–3 jugadores frente a su grupo de comparación

Uso:
  python graficos_scouting.py cuadrantes datos.csv --x duelos_aereos --y duelos_aereos_ganados_pct [--posicion DC] [--min-minutos 900] [--destacar "Nombre"]
  python graficos_scouting.py ranking datos.csv --metrica goles_p90 [--top 20]
  python graficos_scouting.py radar datos.csv --jugadores "A;B" --metricas "goles_p90,xg_p90,regates_p90,..."
Opciones comunes: --salida grafico.png --titulo "..." --fuente "Wyscout, LaLiga 25/26, corte 01-12"
Siempre rotula el grupo de comparación (n, minutos mínimos, posición) y la fuente al pie.
"""
import argparse, math, sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY, GOLD, GRIS, ROJO, VERDE = "#111b2e", "#b8924a", "#9aa3b2", "#a4484d", "#4f8a7d"


def grupo(df, a):
    g = df.copy()
    if a.posicion and "posicion" in g:
        g = g[g["posicion"].astype(str).str.contains(a.posicion, case=False, na=False)]
    if "minutos" in g:
        g = g[g["minutos"] >= a.min_minutos]
    return g


def pie(fig, a, g):
    txt = f"Grupo de comparación: n={len(g)}" + (f" · posición {a.posicion}" if a.posicion else "") + f" · ≥{a.min_minutos:.0f} min"
    if a.fuente: txt += f" · Fuente: {a.fuente}"
    fig.text(0.01, 0.01, txt, fontsize=7.5, color="#6b7280")


def cuadrantes(df, a):
    g = grupo(df, a).dropna(subset=[a.x, a.y])
    if len(g) < 5: sys.exit(f"Grupo demasiado pequeño ({len(g)}): baja --min-minutos o quita --posicion")
    cx = g[a.x].median() if a.centro == "mediana" else g[a.x].mean()
    cy = g[a.y].median() if a.centro == "mediana" else g[a.y].mean()
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(g[a.x], g[a.y], s=28, color=GRIS, alpha=.8, edgecolor="white", linewidth=.5)
    ax.axvline(cx, color=GOLD, lw=1, ls="--"); ax.axhline(cy, color=GOLD, lw=1, ls="--")
    dest = [s.strip() for s in (a.destacar or "").split(";") if s.strip()]
    for _, r in g.iterrows():
        es = any(d.lower() in str(r.get("jugador", "")).lower() for d in dest)
        top = (r[a.x] > g[a.x].quantile(.9)) or (r[a.y] > g[a.y].quantile(.9))
        if es or (top and not dest):
            ax.annotate(str(r.get("jugador", "")), (r[a.x], r[a.y]), fontsize=7.5, color=NAVY if not es else ROJO,
                        xytext=(3, 3), textcoords="offset points")
        if es: ax.scatter([r[a.x]], [r[a.y]], s=70, color=ROJO, zorder=3)
    xl, yl = ax.get_xlim(), ax.get_ylim()
    for (tx, ty, lab, ha, va) in [(xl[1], yl[1], "más volumen · más eficacia", "right", "top"),
                                  (xl[0], yl[1], "menos volumen · más eficacia", "left", "top"),
                                  (xl[1], yl[0], "más volumen · menos eficacia", "right", "bottom"),
                                  (xl[0], yl[0], "menos volumen · menos eficacia", "left", "bottom")]:
        ax.text(tx, ty, lab, fontsize=8, color=GOLD, ha=ha, va=va, alpha=.9)
    ax.set_xlabel(a.x); ax.set_ylabel(a.y)
    ax.set_title(a.titulo or f"{a.y} vs {a.x}", color=NAVY, fontsize=13, loc="left")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.text(cx, yl[1], f" {a.centro} {cx:.2f}", fontsize=7, color=GOLD, va="top")
    ax.text(xl[1], cy, f"{a.centro} {cy:.2f} ", fontsize=7, color=GOLD, ha="right", va="bottom")
    pie(fig, a, g); return fig


def ranking(df, a):
    g = grupo(df, a).dropna(subset=[a.metrica]).sort_values(a.metrica, ascending=False).head(a.top)
    fig, ax = plt.subplots(figsize=(9, max(3, .32 * len(g) + 1)))
    dest = [s.strip().lower() for s in (a.destacar or "").split(";") if s.strip()]
    cols = [ROJO if any(d in str(j).lower() for d in dest) else NAVY for j in g.get("jugador", [])]
    ax.barh(g.get("jugador", g.index).astype(str)[::-1], g[a.metrica][::-1], color=cols[::-1])
    for i, v in enumerate(g[a.metrica][::-1]): ax.text(v, i, f" {v:.2f}", va="center", fontsize=8)
    ax.set_title(a.titulo or f"Ranking · {a.metrica}", color=NAVY, loc="left")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    pie(fig, a, grupo(df, a)); fig.tight_layout(rect=(0, .03, 1, 1)); return fig


def radar(df, a):
    g = grupo(df, a)
    mets = [m.strip() for m in a.metricas.split(",") if m.strip() in g.columns]
    if len(mets) < 4: sys.exit("El radar necesita al menos 4 métricas presentes en el CSV")
    pct = g[mets].rank(pct=True) * 100
    jug = [j.strip() for j in a.jugadores.split(";")]
    ang = [n / len(mets) * 2 * math.pi for n in range(len(mets))] + [0]
    fig = plt.figure(figsize=(8, 8)); ax = plt.subplot(111, polar=True)
    for k, j in enumerate(jug):
        fila = g[g["jugador"].astype(str).str.contains(j, case=False, na=False)]
        if fila.empty: print(f"aviso: {j} no está en el grupo de comparación", file=sys.stderr); continue
        vals = pct.loc[fila.index[0], mets].tolist(); vals += vals[:1]
        c = [NAVY, GOLD, ROJO][k % 3]
        ax.plot(ang, vals, color=c, lw=2, label=f"{fila.iloc[0]['jugador']}"); ax.fill(ang, vals, color=c, alpha=.15)
    ax.set_xticks(ang[:-1]); ax.set_xticklabels(mets, fontsize=8); ax.set_ylim(0, 100); ax.set_yticks([25, 50, 75])
    ax.set_title(a.titulo or "Percentiles en el grupo de comparación", color=NAVY, pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1), fontsize=8)
    pie(fig, a, g); return fig


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tipo", choices=["cuadrantes", "ranking", "radar"]); ap.add_argument("csv")
    ap.add_argument("--x"); ap.add_argument("--y"); ap.add_argument("--metrica"); ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--jugadores", default=""); ap.add_argument("--metricas", default="")
    ap.add_argument("--posicion"); ap.add_argument("--min-minutos", type=float, default=450)
    ap.add_argument("--centro", choices=["media", "mediana"], default="media")
    ap.add_argument("--destacar", default=""); ap.add_argument("--titulo"); ap.add_argument("--fuente", default="")
    ap.add_argument("--salida")
    a = ap.parse_args()
    df = pd.read_csv(a.csv)
    fig = {"cuadrantes": cuadrantes, "ranking": ranking, "radar": radar}[a.tipo](df, a)
    out = a.salida or f"{a.tipo}.png"
    fig.savefig(out, dpi=160, bbox_inches="tight"); print(Path(out).resolve())


if __name__ == "__main__":
    main()
