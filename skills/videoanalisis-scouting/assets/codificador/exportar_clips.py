#!/usr/bin/env python3
"""Exportador de clips y videoinforme a partir de eventos.csv (itinerario técnico).

Hace lo mismo que EXPORTAR_CLIPS.ps1, con los mismos comandos de ffmpeg:
  1. corta cada evento validado en un clip 1280x720 con rótulo inferior,
  2. monta una lista por fase / etiqueta / jugador con su cartela,
  3. monta el videoinforme completo con portada.

Uso:
  python exportar_clips.py --csv eventos.csv --video partido.mp4 [--salida carpeta]
         [--agrupar fase|etiqueta|jugador] [--incluir-pendientes] [--titulo "Texto"]

Requiere ffmpeg en el PATH. Solo usa la biblioteca estándar.
"""
import argparse, csv, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

NAVY, GOLD = "0x111b2e", "0xd8b46b"
ESTADOS_OK = {"aceptado", "corregido", "manual", ""}
FUENTES = [
    r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]


def num(s, defecto=None):
    s = (s or "").strip().replace(",", ".")
    if not s:
        return defecto
    if ":" in s:
        p = [float(x) for x in s.split(":")]
        return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
    return float(s)


def f3(x):  # número para ffmpeg, siempre con punto decimal
    return f"{x:.3f}".rstrip("0").rstrip(".")


def slug(s, n=40):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return (s or "x")[:n]


def leer_csv(ruta):
    raw = Path(ruta).read_text(encoding="utf-8-sig")
    primera = raw.splitlines()[0] if raw else ""
    sep = ";" if primera.count(";") >= primera.count(",") else ","
    return list(csv.DictReader(raw.splitlines(), delimiter=sep))


def ffmpeg(args, cwd):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-800:])


def filtro_clip(txt_a, txt_b):
    return ("scale=1280:720:force_original_aspect_ratio=decrease,"
            f"pad=1280:720:(ow-iw)/2:(oh-ih)/2:color={NAVY},fps=25,format=yuv420p,"
            f"drawbox=x=0:y=ih-90:w=iw:h=90:color={NAVY}@0.85:t=fill,"
            f"drawbox=x=0:y=ih-90:w=8:h=90:color={GOLD}:t=fill,"
            f"drawtext=fontfile=font.ttf:textfile={txt_a}:expansion=none:x=30:y=h-74:fontsize=30:fontcolor={GOLD},"
            f"drawtext=fontfile=font.ttf:textfile={txt_b}:expansion=none:x=30:y=h-34:fontsize=20:fontcolor=white")


def filtro_cartela(txt_a, txt_b):
    return (f"drawbox=x=(iw-160)/2:y=ih/2-70:w=160:h=4:color={GOLD}:t=fill,"
            f"drawtext=fontfile=font.ttf:textfile={txt_a}:expansion=none:x=(w-tw)/2:y=h/2-40:fontsize=54:fontcolor={GOLD},"
            f"drawtext=fontfile=font.ttf:textfile={txt_b}:expansion=none:x=(w-tw)/2:y=h/2+40:fontsize=26:fontcolor=white")


def escribe(tmp, nombre, texto):
    (tmp / nombre).write_text(texto, encoding="utf-8")
    return nombre


def cartela(tmp, salida, titulo, subtitulo, seg=2.5):
    a = escribe(tmp, "c_a.txt", titulo)
    b = escribe(tmp, "c_b.txt", subtitulo)
    ffmpeg(["-f", "lavfi", "-i", f"color=c={NAVY}:s=1280x720:d={seg}:r=25", "-vf", filtro_cartela(a, b),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-an", str(salida)], tmp)


def concat(tmp, piezas, salida):
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{Path(p).resolve().as_posix()}'\n" for p in piezas), encoding="utf-8")
    ffmpeg(["-f", "concat", "-safe", "0", "-i", "lista.txt", "-c", "copy", str(salida)], tmp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--salida")
    ap.add_argument("--agrupar", choices=["fase", "etiqueta", "jugador"], default="fase")
    ap.add_argument("--incluir-pendientes", action="store_true")
    ap.add_argument("--titulo", default="")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("No encuentro ffmpeg. Instálalo y vuelve a probar (ver LEEME.md).")
    video = Path(a.video).resolve()
    if not video.exists():
        sys.exit(f"No existe el vídeo: {video}")
    filas = leer_csv(a.csv)
    ok = ESTADOS_OK | ({"pendiente"} if a.incluir_pendientes else set())
    evs = [f for f in filas if (f.get("estado") or "").strip().lower() in ok]
    if not evs:
        sys.exit("No hay eventos validados en el CSV (los pendientes y rechazados no se exportan).")
    evs.sort(key=lambda f: num(f.get("tc_inicio"), 0))

    out = Path(a.salida or (Path(a.csv).resolve().parent / f"{video.stem}_clips")).resolve()
    for d in ("clips", "listas", "_tmp"):
        (out / d).mkdir(parents=True, exist_ok=True)
    tmp = out / "_tmp"
    fuente = next((f for f in FUENTES if os.path.exists(f)), None)
    if not fuente:
        sys.exit("No encuentro una fuente para el rótulo.")
    shutil.copy(fuente, tmp / "font.ttf")

    indice, grupos = [], {}
    total = len(evs)
    for i, f in enumerate(evs, 1):
        ti, tf = num(f.get("tc_inicio"), 0), num(f.get("tc_fin"), 0)
        if tf <= ti:
            tf = ti + 8
        etq, sig = f.get("etiqueta", "").strip(), (f.get("signo") or "").strip()
        sig = "−" if sig in ("-", "−") else sig
        quien = " ".join(x for x in [f.get("dorsal", "").strip(), f.get("jugador", "").strip()] if x)
        linea_b = " · ".join(x for x in [quien, f"min {f.get('minuto_juego', '').strip()}" if f.get("minuto_juego") else "",
                                        f.get("equipo", "").strip(), f.get("contexto", "").strip()] if x)
        ta = escribe(tmp, f"a_{i:03d}.txt", f"{etq}  {sig}".strip())
        tb = escribe(tmp, f"b_{i:03d}.txt", linea_b or f.get("partido", ""))
        nombre = f"{i:03d}_{slug(f.get('minuto_juego', '') or f3(ti), 8)}_{slug(etq)}.mp4"
        destino = out / "clips" / nombre
        print(f"[{i}/{total}] {etq} {sig}  {f3(ti)}–{f3(tf)} s")
        ffmpeg(["-ss", f3(ti), "-i", str(video), "-t", f3(tf - ti), "-vf", filtro_clip(ta, tb),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "25", "-an", str(destino)], tmp)
        clave = {"fase": f.get("fase", ""), "etiqueta": etq, "jugador": quien}[a.agrupar] or "Sin clasificar"
        grupos.setdefault(clave, []).append(destino)
        indice.append({"clip": f"clips/{nombre}", "minuto": f.get("minuto_juego", ""), "fase": f.get("fase", ""),
                       "etiqueta": etq, "signo": sig, "jugador": quien, "estado": f.get("estado", ""),
                       "descripcion": f.get("descripcion", "")})

    partido = (filas[0].get("partido") or "").strip()
    piezas = []
    portada = tmp / "00_portada.mp4"
    cartela(tmp, portada, a.titulo or "VIDEOINFORME", " · ".join(x for x in [partido, filas[0].get("fecha", "")] if x) or video.stem, 3)
    piezas.append(portada)
    for n, (g, clips) in enumerate(grupos.items(), 1):
        pos = sum(1 for p in indice if (p["fase"] if a.agrupar == "fase" else p["etiqueta"] if a.agrupar == "etiqueta" else p["jugador"]) == g and p["signo"] == "+")
        neg = sum(1 for p in indice if (p["fase"] if a.agrupar == "fase" else p["etiqueta"] if a.agrupar == "etiqueta" else p["jugador"]) == g and p["signo"] == "−")
        c = tmp / f"cartela_{n:02d}.mp4"
        pl = lambda n, a, b: f"{n} {a if n == 1 else b}"
        cartela(tmp, c, g.upper(), f"{pl(len(clips), 'acción', 'acciones')} · {pl(pos, 'positiva', 'positivas')} · {pl(neg, 'negativa', 'negativas')}")
        lista = out / "listas" / f"{n:02d}_{slug(g)}.mp4"
        concat(tmp, [c, *clips], lista)
        piezas.append(lista)
        print(f"Lista: {lista.name} ({len(clips)} clips)")
    final = out / "videoinforme.mp4"
    concat(tmp, piezas, final)

    with open(out / "indice_clips.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(indice[0].keys()), delimiter=";")
        w.writeheader(); w.writerows(indice)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nListo: {len(indice)} clips, {len(grupos)} listas y videoinforme en {out}")


if __name__ == "__main__":
    main()
