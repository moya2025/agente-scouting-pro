#!/usr/bin/env python3
"""Dibuja un once ideal (o plantilla fantasma) en un campo, en SVG y PNG, con la línea gráfica de los informes.

Entrada CSV (separador , o ;) con columnas: puesto, jugador, equipo, nota (opcional), alternativa (opcional).
Puestos válidos según el sistema: POR, LD, LI, DFC1, DFC2, DFC3, CAD, CAI, MCD, MC1, MC2, MCO, ED, EI, MD, MI, DC1, DC2.

Uso: python once_ideal.py once.csv --sistema 4-3-3 --titulo "Once ideal · Jornada 15" [--subtitulo "..."] --salida once
"""
import argparse, csv, subprocess, shutil
from pathlib import Path

SISTEMAS = {  # x (0-68 ancho), y (0-105 largo, 0 = portería propia)
    "4-3-3": {"POR": (34, 9), "LD": (60, 28), "DFC1": (42, 22), "DFC2": (26, 22), "LI": (8, 28), "MCD": (34, 42),
              "MC1": (48, 55), "MC2": (20, 55), "ED": (58, 82), "DC1": (34, 90), "EI": (10, 82)},
    "4-4-2": {"POR": (34, 9), "LD": (60, 28), "DFC1": (42, 22), "DFC2": (26, 22), "LI": (8, 28), "MD": (60, 58),
              "MC1": (42, 52), "MC2": (26, 52), "MI": (8, 58), "DC1": (42, 88), "DC2": (26, 88)},
    "4-2-3-1": {"POR": (34, 9), "LD": (60, 28), "DFC1": (42, 22), "DFC2": (26, 22), "LI": (8, 28), "MC1": (44, 45),
                "MC2": (24, 45), "ED": (58, 72), "MCO": (34, 70), "EI": (10, 72), "DC1": (34, 92)},
    "3-5-2": {"POR": (34, 9), "DFC1": (50, 22), "DFC2": (34, 20), "DFC3": (18, 22), "CAD": (62, 55), "MC1": (46, 50),
              "MCD": (34, 42), "MC2": (22, 50), "CAI": (6, 55), "DC1": (42, 88), "DC2": (26, 88)},
}
NAVY, GOLD = "#111b2e", "#d8b46b"


def esc(s): return str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--sistema", default="4-3-3", choices=SISTEMAS)
    ap.add_argument("--titulo", default="Once ideal"); ap.add_argument("--subtitulo", default=""); ap.add_argument("--salida", default="once")
    a = ap.parse_args()
    raw = Path(a.csv).read_text(encoding="utf-8-sig"); sep = ";" if raw.splitlines()[0].count(";") > raw.splitlines()[0].count(",") else ","
    filas = {r["puesto"].strip().upper(): r for r in csv.DictReader(raw.splitlines(), delimiter=sep)}
    pos = SISTEMAS[a.sistema]; S = 9  # escala px por metro
    W, Hh = 68 * S + 80, 105 * S + 170
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}" font-family="Inter, Segoe UI, Arial">',
         f'<rect width="{W}" height="{Hh}" fill="{NAVY}"/>',
         f'<text x="40" y="52" fill="white" font-size="30" font-family="Georgia, Libre Baskerville, serif" font-weight="700">{esc(a.titulo)}</text>',
         f'<text x="40" y="84" fill="{GOLD}" font-size="16" font-style="italic">{esc(a.subtitulo)} · {a.sistema}</text>']
    ox, oy = 40, 110
    def P(x, y): return ox + x * S, oy + (105 - y) * S
    L = 'stroke="#d9e3d6" stroke-width="2" fill="none" opacity=".75"'
    o.append(f'<rect x="{ox}" y="{oy}" width="{68*S}" height="{105*S}" fill="#1f5a3c"/>')
    for k in range(7): o.append(f'<rect x="{ox}" y="{oy + k*15*S}" width="{68*S}" height="{7.5*S}" fill="#236443"/>')
    o += [f'<rect x="{ox}" y="{oy}" width="{68*S}" height="{105*S}" {L}/>', f'<line x1="{ox}" y1="{oy+52.5*S}" x2="{ox+68*S}" y2="{oy+52.5*S}" {L}/>',
          f'<circle cx="{ox+34*S}" cy="{oy+52.5*S}" r="{9.15*S}" {L}/>',
          f'<rect x="{ox+13.85*S}" y="{oy}" width="{40.3*S}" height="{16.5*S}" {L}/>', f'<rect x="{ox+13.85*S}" y="{oy+88.5*S}" width="{40.3*S}" height="{16.5*S}" {L}/>']
    faltan = []
    for p, (x, y) in pos.items():
        cx, cy = P(x, y); r = filas.get(p)
        if not r: faltan.append(p)
        nombre = esc(r["jugador"]) if r else "—"; eq = esc(r.get("equipo", "")) if r else ""
        nota = esc(r.get("nota", "")) if r else ""; alt = esc(r.get("alternativa", "")) if r else ""
        o.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="white" stroke="{GOLD}" stroke-width="3"/>')
        o.append(f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="12" font-weight="700" fill="{NAVY}">{nota or esc(p)}</text>')
        o.append(f'<text x="{cx}" y="{cy+40}" text-anchor="middle" font-size="15" font-weight="700" fill="white">{nombre}</text>')
        o.append(f'<text x="{cx}" y="{cy+58}" text-anchor="middle" font-size="12" fill="{GOLD}">{eq}</text>')
        if alt: o.append(f'<text x="{cx}" y="{cy+74}" text-anchor="middle" font-size="11" fill="#cfd8e6" font-style="italic">alt.: {alt}</text>')
    o.append(f'<text x="40" y="{Hh-22}" fill="#9aa3b2" font-size="12">Círculo: nota del scout (1–10) o puesto. Elaboración propia.</text></svg>')
    svg = Path(a.salida + ".svg"); svg.write_text("\n".join(o), encoding="utf-8")
    png = Path(a.salida + ".png")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": Hh}); pg.goto(svg.resolve().as_uri())
            pg.screenshot(path=str(png)); b.close()
    except Exception as e:
        png = None; print("PNG no generado (instala Playwright o abre el SVG):", e)
    if faltan: print("Puestos sin jugador:", ", ".join(faltan))
    print(svg.resolve(), png.resolve() if png else "")


if __name__ == "__main__":
    main()
