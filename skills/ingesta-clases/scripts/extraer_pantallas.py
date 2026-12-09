#!/usr/bin/env python3
"""Extrae las pantallas distintas de un vídeo de clase y monta hojas de contacto con marca de tiempo.

Uso: python extraer_pantallas.py CLASE.mp4 [--cada 15] [--umbral 6] [--max-hojas 3] [--salida carpeta]
Salida: carpeta/frames/*.jpg (pantallas únicas), carpeta/hojas/*.jpg (6 por hoja, 3×2) e index.tsv (segundo → archivo).
Requiere ffmpeg y Pillow. Funciona sin GPU.
"""
import argparse, glob, os, subprocess
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat


def fuente():
    for f in ("/usr/share/fonts/opentype/inter/Inter-Bold.otf", r"C:\Windows\Fonts\arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, 22)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--cada", type=int, default=15)
    ap.add_argument("--umbral", type=float, default=6); ap.add_argument("--max-hojas", type=int, default=3); ap.add_argument("--salida")
    a = ap.parse_args(); out = Path(a.salida or Path(a.video).stem); (out / "frames").mkdir(parents=True, exist_ok=True); (out / "hojas").mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"fps=1/{a.cada},scale=960:-2", str(out / "frames" / "raw_%04d.jpg")], check=True)
    fs = sorted(glob.glob(str(out / "frames" / "raw_*.jpg"))); keep, prev = [], None
    for i, f in enumerate(fs):
        im = Image.open(f).convert("L").resize((96, 54))
        if prev is None or ImageStat.Stat(ImageChops.difference(im, prev)).mean[0] > a.umbral:
            keep.append((i * a.cada, f)); prev = im
        else:
            os.remove(f)
    (out / "index.tsv").write_text("\n".join(f"{t}\t{Path(f).name}" for t, f in keep), encoding="utf-8")
    cap = a.max_hojas * 6; sel = keep if len(keep) <= cap else [keep[int(i * len(keep) / cap)] for i in range(cap)]
    F = fuente()
    for s in range(0, len(sel), 6):
        W, H = 640, 360; sheet = Image.new("RGB", (W * 3, H * 2), "white"); d = ImageDraw.Draw(sheet)
        for k, (t, f) in enumerate(sel[s:s + 6]):
            x, y = (k % 3) * W, (k // 3) * H; sheet.paste(Image.open(f).resize((W, H)), (x, y))
            d.rectangle([x, y, x + 80, y + 28], fill="black"); d.text((x + 6, y + 2), f"{t // 60:02d}:{t % 60:02d}", font=F, fill="yellow")
        sheet.save(out / "hojas" / f"hoja_{s // 6 + 1}.jpg", quality=80)
    print(f"{len(fs)} muestras → {len(keep)} pantallas distintas → {len(glob.glob(str(out / 'hojas' / '*.jpg')))} hojas en {out.resolve()}")


if __name__ == "__main__":
    main()
