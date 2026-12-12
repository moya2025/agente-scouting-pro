#!/usr/bin/env python3
"""Convierte coordenadas de cualquier proveedor a un sistema común: metros, origen abajo a la izquierda,
ataque de izquierda a derecha.

Sistemas de entrada (--proveedor):
  opta        0–100 × 0–100, origen abajo-izquierda (Y hacia arriba)
  wyscout     0–100 × 0–100, origen arriba-izquierda (Y hacia abajo)
  statsbomb   120 × 80 yardas, origen arriba-izquierda
  metrica     0–1 × 0–1, origen arriba-izquierda
  centro_m    metros con origen en el centro del campo (tracking tipo SkillCorner)
  metros      ya en metros, origen abajo-izquierda (solo normaliza dirección)

Uso:
  python unificar_coordenadas.py eventos.csv --proveedor statsbomb [--x x --y y] [--x2 end_x --y2 end_y]
         [--largo 105 --ancho 68] [--periodo periodo --invertir-periodo 2] [--dibujo validacion.png]
         [--salida eventos_m.csv]

Notas:
- Los sistemas en % no saben cuánto mide el campo: con --largo/--ancho reales del estadio la conversión es exacta;
  por defecto 105 × 68 y queda anotado en el informe de calidad.
- Si el proveedor NO normaliza la dirección de ataque por parte, usa --invertir-periodo 2 (gira 180° esas filas).
- Comprueba siempre con --dibujo antes de analizar.
"""
import argparse, json, sys
from pathlib import Path
import pandas as pd

SISTEMAS = {
    # proveedor: (ancho_escala_x, alto_escala_y, y_invertida, origen_centro)
    "opta": (100.0, 100.0, False, False),
    "wyscout": (100.0, 100.0, True, False),
    "statsbomb": (120.0, 80.0, True, False),
    "metrica": (1.0, 1.0, True, False),
    "centro_m": (None, None, False, True),
    "metros": (None, None, False, False),
}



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

def convertir(x, y, proveedor, largo=105.0, ancho=68.0):
    """Devuelve (x_m, y_m) en metros, origen abajo-izquierda. Acepta escalares o Series de pandas."""
    if proveedor not in SISTEMAS:
        raise ValueError(f"Proveedor desconocido: {proveedor}. Usa uno de {list(SISTEMAS)}")
    ex, ey, inv, centro = SISTEMAS[proveedor]
    if centro:
        return x + largo / 2, y + ancho / 2
    if ex is None:
        return x, y
    xm = x / ex * largo
    ym = y / ey * ancho
    if inv:
        ym = ancho - ym
    return xm, ym


def dibujar(df, salida, largo, ancho, titulo):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(figsize=(10, 6.6))
    ax.add_patch(Rectangle((0, 0), largo, ancho, fill=False, lw=1.5))
    ax.plot([largo / 2, largo / 2], [0, ancho], color="k", lw=1)
    ax.add_patch(Circle((largo / 2, ancho / 2), 9.15, fill=False))
    for x0 in (0, largo - 16.5):
        ax.add_patch(Rectangle((x0, ancho / 2 - 20.16), 16.5, 40.32, fill=False))
    ax.scatter(df["x_m"], df["y_m"], s=18, c="#14325c", alpha=.75, zorder=3)
    if "x2_m" in df:
        for _, r in df.dropna(subset=["x2_m"]).iterrows():
            ax.annotate("", (r["x2_m"], r["y2_m"]), (r["x_m"], r["y_m"]), arrowprops=dict(arrowstyle="->", color="#c9a227", lw=.8))
    ax.set_xlim(-3, largo + 3); ax.set_ylim(-3, ancho + 3); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo + " · ataque →", fontsize=11)
    fig.savefig(salida, dpi=130, bbox_inches="tight"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo"); ap.add_argument("--proveedor", required=True, choices=list(SISTEMAS))
    ap.add_argument("--x", default="x"); ap.add_argument("--y", default="y")
    ap.add_argument("--x2"); ap.add_argument("--y2")
    ap.add_argument("--largo", type=float, default=float(parametro("integracion", "campo_largo_m", 105)))
    ap.add_argument("--ancho", type=float, default=float(parametro("integracion", "campo_ancho_m", 68)))
    ap.add_argument("--periodo"); ap.add_argument("--invertir-periodo", type=int, action="append", default=[])
    ap.add_argument("--dibujo"); ap.add_argument("--salida")
    a = ap.parse_args()
    df = pd.read_csv(a.archivo)
    checks = []
    for c in [a.x, a.y] + [c for c in (a.x2, a.y2) if c]:
        if c not in df:
            sys.exit(json.dumps({"status": "error", "summary": f"Falta la columna {c}"}, ensure_ascii=False))
    df["x_m"], df["y_m"] = convertir(df[a.x].astype(float), df[a.y].astype(float), a.proveedor, a.largo, a.ancho)
    if a.x2:
        df["x2_m"], df["y2_m"] = convertir(df[a.x2].astype(float), df[a.y2].astype(float), a.proveedor, a.largo, a.ancho)
    if a.invertir_periodo:
        if not a.periodo or a.periodo not in df:
            sys.exit(json.dumps({"status": "error", "summary": "--invertir-periodo necesita --periodo con la columna de parte"}, ensure_ascii=False))
        m = df[a.periodo].isin(a.invertir_periodo)
        for cx, cy in (("x_m", "y_m"), ("x2_m", "y2_m")):
            if cx in df:
                df.loc[m, cx] = a.largo - df.loc[m, cx]; df.loc[m, cy] = a.ancho - df.loc[m, cy]
        checks.append({"check": "direccion", "resultado": "pasa", "detalle": f"Giradas {int(m.sum())} filas de los periodos {a.invertir_periodo}"})
    fuera = int(((df["x_m"] < -1) | (df["x_m"] > a.largo + 1) | (df["y_m"] < -1) | (df["y_m"] > a.ancho + 1)).sum())
    checks.append({"check": "rango", "resultado": "aviso" if fuera else "pasa",
                   "detalle": f"{fuera} puntos fuera del campo: ¿proveedor o escala equivocados?" if fuera else "Todos los puntos dentro del campo"})
    if a.proveedor in ("opta", "wyscout", "metrica") and (a.largo, a.ancho) == (105.0, 68.0):
        checks.append({"check": "dimensiones", "resultado": "aviso",
                       "detalle": "Escala en % convertida con 105 × 68 m por defecto: indica --largo/--ancho reales si los sabes"})
    df["sistema_coord"] = f"metros_origen_abajo_izq_{a.largo:g}x{a.ancho:g}"
    df["proveedor_coord"] = a.proveedor
    salida = Path(a.salida or Path(a.archivo).with_name(Path(a.archivo).stem + "_m.csv"))
    df.to_csv(salida, index=False, encoding="utf-8")
    arts = [str(salida)]
    if a.dibujo:
        dibujar(df, a.dibujo, a.largo, a.ancho, f"{Path(a.archivo).name} ({a.proveedor} → metros)"); arts.append(a.dibujo)
    rep = {"status": "aviso" if any(c["resultado"] != "pasa" for c in checks) else "ok",
           "summary": f"{len(df)} filas de {a.proveedor} a metros ({a.largo:g} × {a.ancho:g})", "checks": checks,
           "next_actions": [c["detalle"] for c in checks if c["resultado"] != "pasa"] or ["Revisa el dibujo y analiza"],
           "artifacts": arts}
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
