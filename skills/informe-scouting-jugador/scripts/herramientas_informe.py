"""Herramientas del informe editorial (portada + render PDF).

Uso:
  python herramientas_informe.py portada  <foto_recortada_o_retrato.png | -> <salida_cover_bg.jpg>   (- = sin retrato)
  python herramientas_informe.py render   <informe.html> <salida.pdf>
  python herramientas_informe.py fuentes  <carpeta_fonts>

- La foto debe venir del usuario (o de una fuente con derechos). Si tiene canal alfa se usa tal cual;
  si no, se coloca igualmente con fundido lateral e inferior.
- Fuentes: Libre Baskerville (titulares/portada), Playfair Display, Cormorant (opcional), Inter (cuerpo).
"""
import random
import subprocess
import sys
from pathlib import Path


def fuentes(dest):
    dest = Path(dest); dest.mkdir(parents=True, exist_ok=True)
    tmp = Path('/tmp/fontsrc'); tmp.mkdir(exist_ok=True)
    for pkg in ['@fontsource/libre-baskerville', '@fontsource/playfair-display', '@fontsource/cormorant-garamond']:
        subprocess.run(['npm', 'pack', pkg], cwd=tmp, check=True, capture_output=True)
    for t in tmp.glob('*.tgz'):
        subprocess.run(['tar', 'xzf', t.name], cwd=tmp, check=True)
        sub = tmp / t.stem; (tmp / 'package').rename(sub) if (tmp / 'package').exists() else None
    for f in tmp.rglob('*-latin-*.woff2'):
        (dest / f.name).write_bytes(f.read_bytes())
    print('fuentes en', dest)


def portada(foto, salida, W=1654, H=2339, escala=None, x0=-150, cabeza_y=690):
    from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
    random.seed(7)
    bg = Image.new('RGB', (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(12 + 6 * (1 - t)), int(22 + 10 * (1 - t)), int(42 + 16 * (1 - t))))
    layer = Image.new('RGB', (W, H), (0, 0, 0)); ld = ImageDraw.Draw(layer)
    for _ in range(80):
        x = random.randint(0, W); y = random.randint(650, 1500); r = random.randint(12, 60)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=random.choice([(70, 80, 100), (90, 90, 95), (60, 70, 90), (120, 110, 90)]))
    for _ in range(16):
        x = random.randint(0, W); y = random.randint(560, 900); r = random.randint(30, 90)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=(150, 135, 105))
    layer = layer.filter(ImageFilter.GaussianBlur(45))
    bg = Image.blend(bg, Image.composite(layer, bg, layer.convert('L').point(lambda v: min(255, v * 2))), 0.5)
    vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse([-500, 250, W + 300, H + 300], fill=255)
    bg = Image.composite(bg, Image.new('RGB', (W, H), (6, 12, 24)), vig.filter(ImageFilter.GaussianBlur(250))).convert('RGBA')

    if foto in (None, '-', ''):  # sin foto: fondo navy con textura, sin retrato
        bg.convert('RGB').save(salida, quality=93)
        print('portada sin retrato', salida)
        return
    ph = Image.open(foto).convert('RGBA')
    bbox = ph.split()[3].getbbox() or (0, 0, ph.width, ph.height)
    ph = ph.crop(bbox)
    banda_y = 1923  # inicio de la franja crema (243,5 mm)
    s = escala or (banda_y + 30 - cabeza_y) / ph.height
    ph = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS)
    rgb = ph.convert('RGB').filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    w, h = rgb.size
    g = Image.new('L', rgb.size, 0); gd = ImageDraw.Draw(g)
    for y in range(h):
        t = max(0, (y - h * 0.55) / (h * 0.45)); gd.line([(0, y), (w, y)], fill=int(150 * t))
    rgb = Image.composite(Image.new('RGB', rgb.size, (10, 18, 34)), rgb, g)
    a = ph.split()[3].filter(ImageFilter.GaussianBlur(1.3))
    fade = Image.new('L', rgb.size, 255); fd = ImageDraw.Draw(fade)
    for x in range(w):
        t = min(1, max(0, (x - w * 0.66) / (w * 0.30)))
        fd.line([(x, 0), (x, h)], fill=int(255 * (1 - t) ** 1.5))
    a = ImageChops.multiply(a, fade)
    ph = rgb.copy(); ph.putalpha(a)
    blk = Image.new('RGBA', ph.size, (0, 0, 0, 255)); blk.putalpha(a.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * .5)))
    bg.alpha_composite(blk, (x0 + 18, cabeza_y + 12)); bg.alpha_composite(ph, (x0, cabeza_y))
    bg.convert('RGB').save(salida, quality=93)
    print('portada', salida, 'escala', round(s, 2))


def render(html, pdf):
    import asyncio
    from playwright.async_api import async_playwright

    async def go():
        async with async_playwright() as p:
            exe = '/usr/bin/google-chrome' if Path('/usr/bin/google-chrome').exists() else None
            b = await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
            pg = await b.new_page()
            await pg.goto(Path(html).resolve().as_uri())
            await pg.wait_for_timeout(800)
            await pg.pdf(path=pdf, format='A4', print_background=True, prefer_css_page_size=True)
            await b.close()
    asyncio.run(go())
    print('pdf', pdf)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'portada':
        portada(sys.argv[2], sys.argv[3])
    elif cmd == 'render':
        render(sys.argv[2], sys.argv[3])
    elif cmd == 'fuentes':
        fuentes(sys.argv[2])
    else:
        sys.exit('Comandos: portada | render | fuentes')
