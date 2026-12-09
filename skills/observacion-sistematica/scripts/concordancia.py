#!/usr/bin/env python3
"""Concordancia entre observadores (o entre dos visionados del mismo observador) sobre eventos codificados.

Empareja eventos de dos CSV del codificador (o de LincePlus exportado a CSV con columnas tiempo y categoría)
por cercanía temporal y calcula: % de acuerdo, kappa de Cohen sobre la categoría y eventos sin pareja.

Uso: python concordancia.py observador_A.csv observador_B.csv [--ventana 3] [--campo etiqueta] [--tiempo tc_evento]
Interpretación orientativa de kappa (Landis y Koch, 1977): <0,20 leve · 0,21–0,40 aceptable · 0,41–0,60 moderada ·
0,61–0,80 sustancial · >0,80 casi perfecta.
"""
import argparse, csv, json
from collections import Counter
from pathlib import Path


def leer(ruta, tcol, ccol):
    raw = Path(ruta).read_text(encoding="utf-8-sig"); sep = ";" if raw.splitlines()[0].count(";") >= raw.splitlines()[0].count(",") else ","
    out = []
    for r in csv.DictReader(raw.splitlines(), delimiter=sep):
        if (r.get("estado") or "").lower() in ("rechazado", "pendiente"): continue
        try: t = float(str(r.get(tcol, "")).replace(",", "."))
        except ValueError: continue
        out.append((t, (r.get(ccol) or "").strip().upper()))
    return sorted(out)


def kappa(pares):
    n = len(pares)
    if n == 0: return None, 0
    po = sum(a == b for a, b in pares) / n
    ca, cb = Counter(a for a, _ in pares), Counter(b for _, b in pares)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return (1.0 if pe == 1 else (po - pe) / (1 - pe)), po


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--ventana", type=float, default=3.0); ap.add_argument("--campo", default="etiqueta"); ap.add_argument("--tiempo", default="tc_evento")
    a = ap.parse_args()
    A, B = leer(a.a, a.tiempo, a.campo), leer(a.b, a.tiempo, a.campo)
    usados, pares, solo_a = set(), [], []
    for t, c in A:
        cand = [(abs(t - tb), j) for j, (tb, _) in enumerate(B) if j not in usados and abs(t - tb) <= a.ventana]
        if cand:
            _, j = min(cand); usados.add(j); pares.append((c, B[j][1]))
        else:
            solo_a.append((t, c))
    solo_b = [B[j] for j in range(len(B)) if j not in usados]
    k, po = kappa(pares)
    nivel = "sin datos" if k is None else ("leve" if k <= .2 else "aceptable" if k <= .4 else "moderada" if k <= .6 else "sustancial" if k <= .8 else "casi perfecta")
    desacuerdos = Counter((x, y) for x, y in pares if x != y).most_common(5)
    rep = {"status": "ok" if k is not None else "error",
           "summary": f"{len(pares)} eventos emparejados (±{a.ventana}s) · acuerdo {po*100:.1f}% · kappa {k:.2f} ({nivel})" if k is not None else "Sin eventos emparejados",
           "emparejados": len(pares), "solo_en_A": len(solo_a), "solo_en_B": len(solo_b),
           "acuerdo_pct": round(po * 100, 1) if pares else None, "kappa": round(k, 3) if k is not None else None, "nivel": nivel,
           "desacuerdos_frecuentes": [{"A": x, "B": y, "veces": n} for (x, y), n in desacuerdos],
           "next_actions": ["Revisar definiciones observables de las categorías con más desacuerdo", "Ver juntos los eventos sin pareja (detección distinta)"] if k is not None and k < .61 else ["Concordancia suficiente para usar los datos"]}
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
