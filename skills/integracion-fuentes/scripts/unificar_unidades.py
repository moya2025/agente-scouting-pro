#!/usr/bin/env python3
"""Pasa columnas a las unidades canónicas del agente.

Canónicas: distancia en metros (m) · distancia recorrida en km · velocidad en km/h · altura en cm · peso en kg ·
porcentaje en 0–100 · valor en € numéricos.

Uso:
  python unificar_unidades.py datos.csv --conv "distancia_total:millas>km" --conv "vel_max:mph>kmh" \
         --conv "altura:pies_pulgadas>cm" --conv "precision:frac>pct" --conv "valor:texto_eur>eur" [--salida ...]

Cada --conv es  columna:origen>destino . La columna convertida sustituye a la original y se guarda una copia
<columna>__orig con el valor de origen para poder auditar.
"""
import argparse, json, re, sys
from pathlib import Path
import pandas as pd

FACTORES = {
    ("yd", "m"): 0.9144, ("m", "yd"): 1 / 0.9144, ("millas", "km"): 1.609344, ("millas", "m"): 1609.344,
    ("km", "m"): 1000.0, ("m", "km"): 0.001, ("ft", "m"): 0.3048, ("mph", "kmh"): 1.609344, ("ms", "kmh"): 3.6,
    ("kmh", "ms"): 1 / 3.6, ("ft", "cm"): 30.48, ("in", "cm"): 2.54, ("m", "cm"): 100.0, ("lb", "kg"): 0.45359237,
    ("frac", "pct"): 100.0, ("pct", "frac"): 0.01,
}


def pies_pulgadas_a_cm(v):
    """'6\\'1"', '6-1', '6 ft 1 in', '185' (ya cm) → cm."""
    if pd.isna(v): return None
    s = str(v).strip().lower()
    m = re.match(r"^(\d)\s*(?:'|ft|-|\s)\s*(\d{1,2})?", s)
    if m and not re.match(r"^\d{3}", s):
        return round(int(m.group(1)) * 30.48 + int(m.group(2) or 0) * 2.54, 1)
    try:
        x = float(s.replace(",", "."))
        return round(x * 100, 1) if x < 3 else x
    except ValueError:
        return None


def texto_a_eur(v):
    """'1,5 M €', '€1.5m', '800 k', '1.500.000' → euros (no convierte divisas: indica la fecha y la divisa)."""
    if pd.isna(v): return None
    s = str(v).lower().replace("€", "").replace("eur", "").strip()
    mult = 1
    if re.search(r"(m|mill|mio)\.?$", s): mult = 1_000_000; s = re.sub(r"(m|mill|mio)\.?$", "", s).strip()
    elif re.search(r"(k|mil)\.?$", s): mult = 1_000; s = re.sub(r"(k|mil)\.?$", "", s).strip()
    if s.count(".") > 1 or (s.count(".") == 1 and len(s.split(".")[-1]) == 3 and "," not in s):
        s = s.replace(".", "")
    s = s.replace(",", ".")
    try:
        return float(s) * mult
    except ValueError:
        return None


def convertir(serie, origen, destino):
    if origen == "pies_pulgadas" and destino == "cm":
        return serie.map(pies_pulgadas_a_cm)
    if origen == "texto_eur" and destino == "eur":
        return serie.map(texto_a_eur)
    if origen == "frac" and destino == "pct":
        num = pd.to_numeric(serie, errors="coerce")
        return num * 100 if num.max(skipna=True) <= 1 else num  # ya estaba en 0–100
    f = FACTORES.get((origen, destino))
    if f is None:
        raise ValueError(f"Conversión no soportada: {origen}>{destino}. Disponibles: {sorted(set(FACTORES))}")
    return (pd.to_numeric(serie, errors="coerce") * f).round(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo"); ap.add_argument("--conv", action="append", required=True); ap.add_argument("--salida")
    a = ap.parse_args()
    df = pd.read_csv(a.archivo); hechas = []
    for c in a.conv:
        m = re.match(r"^(.+):(\w+)>(\w+)$", c)
        if not m: sys.exit(f"Formato inválido: {c} (usa columna:origen>destino)")
        col, o, d = m.groups()
        if col not in df: sys.exit(f"No existe la columna {col}")
        df[f"{col}__orig"] = df[col]
        nuevo = re.sub(r"\((.*?)\)", f"({d})", col) if "(" in col else col  # «Distancia (millas)» → «Distancia (km)»
        df[nuevo] = convertir(df[col], o, d)
        if nuevo != col: df = df.drop(columns=[col])
        nulos = int(df[nuevo].isna().sum() - df[f"{col}__orig"].isna().sum())
        hechas.append({"columna": nuevo, "origen": col, "de": o, "a": d, "no_convertidos": nulos})
    salida = Path(a.salida or Path(a.archivo).with_name(Path(a.archivo).stem + "_unidades.csv"))
    df.to_csv(salida, index=False, encoding="utf-8")
    print(json.dumps({"status": "aviso" if any(h["no_convertidos"] for h in hechas) else "ok",
                      "summary": f"{len(hechas)} columnas convertidas", "conversiones": hechas, "artifacts": [str(salida)]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
