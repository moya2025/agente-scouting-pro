#!/usr/bin/env python3
"""Sirve las muestras locales como si fueran las fuentes reales (laboratorio sin internet y pruebas).

  python servidor_muestras.py [--puerto 8765]

Luego, en otra terminal, apunta el agente al servidor:
  Windows PowerShell:  $env:AGENTE_BASE_URL_FOOTBALL_DATA="http://127.0.0.1:8765/football-data"   (igual con STATSBOMB, OPENFOOTBALL, CLUBELO, API_FOOTBALL)
  macOS / Linux:       export AGENTE_BASE_URL_FOOTBALL_DATA=http://127.0.0.1:8765/football-data
La clave de prueba de API-Football es «clave-de-prueba».
"""
import argparse, http.server, threading
from pathlib import Path
from urllib.parse import urlsplit

MUESTRAS = Path(__file__).resolve().parent.parent / "assets" / "muestras"
CLAVE_PRUEBA = "clave-de-prueba"


def manejador(raiz, contador):
    class M(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            u = urlsplit(self.path); ruta = u.path.strip("/")
            if u.query: ruta += "__" + u.query.replace("&", "__").replace("=", "-")
            if ruta.startswith("api-football/") and self.headers.get("x-apisports-key") != CLAVE_PRUEBA:
                return self._enviar(401, b'{"message":"invalid key"}')
            f = (raiz / ruta).resolve()
            contador.append(ruta)
            if raiz not in f.parents or not f.is_file(): return self._enviar(404, b"no existe")
            self._enviar(200, f.read_bytes(), {"x-ratelimit-requests-remaining": "99"} if ruta.startswith("api-football/") else {})
        def _enviar(self, codigo, cuerpo, extra=None):
            self.send_response(codigo)
            for k, v in (extra or {}).items(): self.send_header(k, v)
            self.end_headers(); self.wfile.write(cuerpo)
    return M


def arrancar(puerto=0, raiz=MUESTRAS):
    """Arranca en segundo plano; devuelve (servidor, url_base, lista_de_peticiones_recibidas)."""
    contador = []
    s = http.server.ThreadingHTTPServer(("127.0.0.1", puerto), manejador(Path(raiz).resolve(), contador))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}", contador


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--puerto", type=int, default=8765); a = ap.parse_args()
    s, url, _ = arrancar(a.puerto)
    print(f"Muestras en {url}  (Ctrl+C para parar)")
    try: threading.Event().wait()
    except KeyboardInterrupt: s.shutdown()
