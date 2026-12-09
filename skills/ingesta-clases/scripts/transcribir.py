#!/usr/bin/env python3
"""Transcribe en tu ordenador los vídeos de clase a texto con marcas de tiempo (Whisper, sin enviar nada fuera).

Instalación (una vez): pip install faster-whisper
Uso: python transcribir.py CARPETA_O_VIDEO [--modelo small] [--idioma es]
Salida por vídeo: <nombre>.txt (texto con [mm:ss]) y <nombre>.srt. Con CPU: modelo "base" ≈ rápido, "small" ≈ más preciso.
La primera vez descarga el modelo de Internet.

Windows con Control de aplicaciones (Smart App Control) que bloquea las DLL de PyAV: el script lo detecta y
decodifica el audio con ffmpeg (el del sistema o el de `pip install imageio-ffmpeg`), sin usar PyAV.
"""
import argparse, shutil, subprocess, sys, types
from pathlib import Path

VID = {".mp4", ".mkv", ".mov", ".m4a", ".mp3", ".wav", ".webm"}


def fmt(t, srt=False):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}" if srt else f"{int(h * 60 + m):02d}:{int(s):02d}"


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def audio_ffmpeg(video, exe):
    import numpy as np
    raw = subprocess.run([exe, "-v", "error", "-i", str(video), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ruta"); ap.add_argument("--modelo", default="small"); ap.add_argument("--idioma", default="es")
    a = ap.parse_args()
    sin_av = False
    try:
        import av  # noqa: F401
    except ImportError:
        sin_av = True  # PyAV no instalado o bloqueado por Windows: se usará ffmpeg
        sys.modules["av"] = types.ModuleType("av")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Falta faster-whisper: ejecuta  python -m pip install faster-whisper")
    exe = ffmpeg_exe() if sin_av else None
    if sin_av and not exe:
        sys.exit("PyAV no carga y no hay ffmpeg: ejecuta  python -m pip install imageio-ffmpeg")
    p = Path(a.ruta); videos = sorted(x for x in (p.iterdir() if p.is_dir() else [p]) if x.suffix.lower() in VID)
    modelo = WhisperModel(a.modelo, device="auto", compute_type="int8")
    for v in videos:
        if v.with_suffix(".txt").exists(): print("ya transcrito:", v.name); continue
        print("transcribiendo:", v.name, flush=True)
        entrada = audio_ffmpeg(v, exe) if sin_av else str(v)
        segs, info = modelo.transcribe(entrada, language=a.idioma, vad_filter=not sin_av)
        txt, srt = [], []
        for i, s in enumerate(segs, 1):
            txt.append(f"[{fmt(s.start)}] {s.text.strip()}"); srt.append(f"{i}\n{fmt(s.start, True)} --> {fmt(s.end, True)}\n{s.text.strip()}\n")
        v.with_suffix(".txt").write_text("\n".join(txt), encoding="utf-8"); v.with_suffix(".srt").write_text("\n".join(srt), encoding="utf-8")
        print("  listo:", v.with_suffix(".txt").name, f"({len(txt)} fragmentos)")


if __name__ == "__main__":
    main()
