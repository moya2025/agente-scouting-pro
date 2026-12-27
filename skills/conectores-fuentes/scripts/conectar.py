#!/usr/bin/env python3
"""Conectores de fuentes del agente de scouting.

El agente trabaja SIN CONEXIÓN por defecto. Ninguna orden sale a internet si no lleva --online,
y además pide confirmación (o --si, que el agente solo pasa cuando el usuario ya ha dicho que sí en el chat).
AGENTE_SIN_RED=1 bloquea la red aunque se pida.

Órdenes:
  catalogo   [--acceso abierta|clave|manual|libreria|herramienta] [--json]
  estado     [--json]                                       sin red: credenciales, caché, paquetes
  plan       FUENTE OPERACION [opciones]                    sin red: qué peticiones haría y cuántas ya están en caché
  plan-liga  --liga ES1 --temporada 2024-25 --necesito resultados,eventos,jugadores,elo   sin red
  preparar   [FUENTE | --todas] [--instalar] [--sin-navegador]   deja cada fuente lista (cuenta, clave, paquete)
  probar     [FUENTE | --todas] --online [--si]             una petición mínima por fuente
  descargar  FUENTE OPERACION [opciones] --online [--si] [--refrescar]
  importar   FUENTE ARCHIVO                                 exportaciones manuales (FBref, notas…) al mismo almacén
  abrir      FUENTE                                         abre la web para consulta manual

Las claves se leen de variables de entorno o del llavero del sistema (paquete keyring). Nunca se escriben
en archivos ni se muestran. Todo lo descargado queda en datos/crudo/<fuente>/ con su línea en datos/manifiesto.csv.
"""
import argparse, csv, datetime, getpass, hashlib, importlib.util, json, os, shutil, subprocess, sys, time, urllib.error, urllib.request, webbrowser
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import adaptadores as ad  # noqa: E402

SERVICIO_LLAVERO = "agente-scouting"
SALIDA_SIN_PERMISO = 3


# ---------------------------------------------------------------- configuración

def parametro(seccion, clave, defecto):
    """club/parametros.json (carpeta de trabajo o AGENTE_CLUB) > config/parametros.json del agente > defecto."""
    rutas = []
    if os.environ.get("AGENTE_CLUB"): rutas.append(Path(os.environ["AGENTE_CLUB"]) / "parametros.json")
    rutas.append(Path.cwd() / "club" / "parametros.json")
    rutas += [p / "config" / "parametros.json" for p in AQUI.parents]
    for r in rutas:
        try:
            v = json.loads(r.read_text(encoding="utf-8")).get(seccion, {}).get(clave)
            if v is not None: return v
        except (OSError, ValueError):
            continue
    return defecto


def catalogo():
    for p in AQUI.parents:
        f = p / "config" / "fuentes.json"
        if f.exists():
            return {x["id"]: x for x in json.loads(f.read_text(encoding="utf-8"))["fuentes"]}
    sys.exit("No encuentro config/fuentes.json")


def carpeta_datos():
    d = Path(os.environ.get("AGENTE_DATOS") or (Path.cwd() / parametro("conexion", "carpeta_datos", "datos")))
    (d / "crudo").mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------- credenciales (nunca en archivos)

def _keyring():
    try:
        import keyring
        keyring.get_keyring()
        return keyring
    except Exception:
        return None


def credencial(nombre):
    if os.environ.get(nombre): return os.environ[nombre]
    kr = _keyring()
    if kr:
        try:
            return kr.get_password(SERVICIO_LLAVERO, nombre)
        except Exception:
            return None
    return None


def guardar_credencial(nombre, valor):
    kr = _keyring()
    if not kr: return False
    kr.set_password(SERVICIO_LLAVERO, nombre, valor)
    return True


def credenciales_ok(cfg):
    req = cfg.get("credenciales", [])
    if cfg.get("credenciales_opcionales"): return True
    return all(credencial(c) for c in req)


# ---------------------------------------------------------------- permiso de red

def permiso(fuentes, a):
    """Devuelve True si se puede salir a internet para estas fuentes; si no, explica cómo pedirlo y sale con código 3."""
    nombres = ", ".join(sorted(set(fuentes)))
    if os.environ.get("AGENTE_SIN_RED") == "1":
        print(f"Red bloqueada (AGENTE_SIN_RED=1). No me conecto a: {nombres}.")
        sys.exit(SALIDA_SIN_PERMISO)
    permitidas = parametro("conexion", "fuentes_permitidas", "todas")
    if permitidas != "todas":
        fuera = [f for f in fuentes if f not in permitidas]
        if fuera:
            print(f"El club no permite conectar a: {', '.join(fuera)} (conexion.fuentes_permitidas)."); sys.exit(SALIDA_SIN_PERMISO)
    if not getattr(a, "online", False):
        print(f"Modo sin conexión. Para usar {nombres} hace falta conectarse: pide permiso al usuario y repite con --online.")
        sys.exit(SALIDA_SIN_PERMISO)
    if getattr(a, "si", False): return True
    if sys.stdin.isatty():
        r = input(f"¿Me conecto a {nombres}? Escribe SI para continuar: ").strip().upper()
        if r in ("SI", "SÍ"): return True
    print("Sin confirmación: no me conecto."); sys.exit(SALIDA_SIN_PERMISO)


# ---------------------------------------------------------------- manifiesto y cuota

CAMPOS_MANIFIESTO = ["fecha_utc", "fuente", "url", "archivo", "bytes", "sha256", "estado", "licencia"]


def registrar(datos, fila):
    f = datos / "manifiesto.csv"; nuevo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=CAMPOS_MANIFIESTO)
        if nuevo: w.writeheader()
        w.writerow({k: fila.get(k, "") for k in CAMPOS_MANIFIESTO})


def _cuota_archivo(datos, fuente):
    return datos / ".cuota" / f"{fuente}-{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d}.json"


def cuota_usada(datos, fuente):
    f = _cuota_archivo(datos, fuente)
    try: return json.loads(f.read_text())["usadas"]
    except (OSError, ValueError, KeyError): return 0


def cuota_sumar(datos, fuente, restantes=None):
    f = _cuota_archivo(datos, fuente); f.parent.mkdir(exist_ok=True)
    d = {"usadas": cuota_usada(datos, fuente) + 1}
    if restantes is not None: d["restantes_segun_api"] = restantes
    f.write_text(json.dumps(d))


# ---------------------------------------------------------------- descarga

class Parar(Exception):
    pass


def bajar(p, cfgs, datos, refrescar=False):
    """Descarga una petición respetando caché, cuota y errores. Devuelve (estado, ruta)."""
    cfg = cfgs[p.fuente]
    destino = datos / "crudo" / p.fuente / p.destino
    if destino.exists() and not refrescar:
        return "cache", destino
    if p.fuente == "api-football":
        tope = int(parametro("conexion", "api_football_max_dia", 90))
        if cuota_usada(datos, p.fuente) >= tope:
            raise Parar(f"cuota diaria de API-Football alcanzada ({tope}); se reanuda mañana o sube el tope en conexion.api_football_max_dia")
    cab = {"User-Agent": parametro("conexion", "agente_usuario", "agente-scouting/0.6")}
    for h, nombre in p.cabeceras_credencial.items():
        v = credencial(nombre)
        if not v: raise Parar(f"falta la credencial {nombre}: ejecuta  python conectar.py preparar {p.fuente}")
        cab[h] = v
    intentos = 2
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(p.url, headers=cab), timeout=40) as r:
                cuerpo = r.read(); restantes = r.headers.get("x-ratelimit-requests-remaining")
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                registrar(datos, {"fecha_utc": _ahora(), "fuente": p.fuente, "url": p.url, "estado": "no_existe", "licencia": cfg.get("licencia", "")})
                return "no_existe", None
            if e.code in (401, 403):
                raise Parar(f"{p.fuente} rechaza el acceso (HTTP {e.code}). Revisa la clave o las condiciones; no se insiste ni se buscan rodeos.")
            if e.code == 429:
                raise Parar(f"{p.fuente} indica límite de peticiones (HTTP 429). Se para aquí; vuelve a intentarlo más tarde.")
            if i == intentos - 1: raise Parar(f"{p.fuente}: HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError) as e:
            if i == intentos - 1: raise Parar(f"{p.fuente}: sin respuesta ({getattr(e, 'reason', e)}). ¿Hay conexión?")
        time.sleep(float(parametro("conexion", "pausa_segundos", 1.0)) * 3)
    if p.fuente == "api-football":
        cuota_sumar(datos, p.fuente, restantes)
        try:
            j = json.loads(cuerpo)
            if j.get("errors"):
                raise Parar(f"API-Football responde con error: {j['errors']} (en el plan gratuito algunas temporadas no están disponibles)")
        except ValueError:
            pass
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(destino.suffix + ".part"); tmp.write_bytes(cuerpo); tmp.replace(destino)
    registrar(datos, {"fecha_utc": _ahora(), "fuente": p.fuente, "url": p.url, "archivo": str(destino.relative_to(datos)), "bytes": len(cuerpo),
                      "sha256": hashlib.sha256(cuerpo).hexdigest()[:16], "estado": "descargado", "licencia": cfg.get("licencia", "")})
    time.sleep(float(parametro("conexion", "pausa_segundos", 1.0)))
    return "descargado", destino


def _ahora():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None).isoformat() + "Z"


def paginas_siguientes(p, ruta):
    """API-Football /players: añade las páginas que falten según 'paging'."""
    try:
        j = json.loads(ruta.read_text(encoding="utf-8")); actual, total = j["paging"]["current"], j["paging"]["total"]
    except (OSError, ValueError, KeyError):
        return []
    sig = []
    for n in range(actual + 1, total + 1):
        sig.append(ad.Peticion(p.fuente, p.url.replace(f"page={actual}", f"page={n}"), p.destino.replace(f"_p{actual}.json", f"_p{n}.json"),
                               p.cabeceras_credencial, paginada=False))
    return sig


def ejecutar(peticiones, cfgs, datos, refrescar=False):
    res = {"descargado": 0, "cache": 0, "no_existe": 0, "archivos": [], "parada": None}
    cola = list(peticiones)
    try:
        while cola:
            p = cola.pop(0)
            estado, ruta = bajar(p, cfgs, datos, refrescar)
            res[estado] += 1
            if ruta: res["archivos"].append(str(ruta.relative_to(datos)))
            if p.paginada and ruta: cola = paginas_siguientes(p, ruta) + cola
    except Parar as e:
        res["parada"] = str(e)
    return res


# ---------------------------------------------------------------- órdenes

def args_operacion(a):
    return {"competicion": a.competicion, "temporada": a.temporada, "temporada_id": a.temporada_id, "codigo": a.codigo,
            "fecha": a.fecha, "max_partidos": a.max_partidos or parametro("conexion", "max_partidos_eventos", 20),
            "partidos": [int(x) for x in a.partidos.split(",")] if a.partidos else None}


def cmd_catalogo(a):
    cfgs = catalogo()
    filas = [c for c in cfgs.values() if not a.acceso or c["acceso"] == a.acceso]
    if a.json: print(json.dumps(filas, ensure_ascii=False, indent=1)); return
    for c in filas:
        print(f"{c['id']:16} {c['acceso']:11} {c.get('prioridad', '-'):2} {c['nombre']}")


def estado_dict():
    cfgs, datos = catalogo(), carpeta_datos()
    modo = "bloqueada" if os.environ.get("AGENTE_SIN_RED") == "1" else parametro("conexion", "modo", "offline")
    out = {"modo": modo, "datos": str(datos), "llavero": bool(_keyring()), "fuentes": []}
    for c in cfgs.values():
        e = {"id": c["id"], "acceso": c["acceso"], "nombre": c["nombre"]}
        if c["acceso"] in ("abierta", "clave", "manual"):
            carpeta = datos / "crudo" / c["id"]
            e["archivos_en_cache"] = sum(1 for f in carpeta.rglob("*") if f.is_file()) if carpeta.exists() else 0
        if c["acceso"] == "clave":
            e["credenciales"] = {n: bool(credencial(n)) for n in c.get("credenciales", [])}
            e["lista"] = credenciales_ok(c)
        pq = c.get("requiere_paquete")
        if pq and not pq.startswith("R:"):
            e["paquete_instalado"] = importlib.util.find_spec(pq.lower() if pq != "SoccerNet" else "SoccerNet") is not None
        if c.get("comprobar"):
            e["instalado"] = shutil.which(c["comprobar"]) is not None
        if c["id"] == "api-football":
            e["peticiones_hoy"] = cuota_usada(datos, c["id"])
        out["fuentes"].append(e)
    return out


def cmd_estado(a):
    e = estado_dict()
    if a.json: print(json.dumps(e, ensure_ascii=False, indent=1)); return
    print(f"Modo: {e['modo']} · datos en {e['datos']} · llavero del sistema: {'sí' if e['llavero'] else 'no (usa variables de entorno)'}\n")
    for f in e["fuentes"]:
        extra = []
        if "archivos_en_cache" in f: extra.append(f"{f['archivos_en_cache']} archivos en caché")
        if f["id"] == "soccernet": extra.append("etiquetas sin clave" + ("; vídeos con NDA listos" if f["credenciales"].get("SOCCERNET_PASSWORD") else "; vídeos: falta NDA"))
        elif "lista" in f: extra.append("clave lista" if f["lista"] else "FALTA CLAVE → preparar " + f["id"])
        if "paquete_instalado" in f: extra.append("paquete ok" if f["paquete_instalado"] else "paquete sin instalar")
        if "instalado" in f: extra.append("instalado" if f["instalado"] else "no instalado")
        if "peticiones_hoy" in f: extra.append(f"{f['peticiones_hoy']} peticiones hoy")
        print(f"  {f['id']:16} {f['acceso']:11} " + " · ".join(extra))


def planificar(fuente, op, a):
    cfgs, datos = catalogo(), carpeta_datos()
    if fuente not in ad.PLANIFICADORES:
        raise SystemExit(f"{fuente}: sin planificador de peticiones (usa 'descargar' directamente o es de consulta manual)")
    return ad.PLANIFICADORES[fuente](cfgs[fuente], op, args_operacion(a), datos / "crudo")


def resumen_plan(peticiones):
    datos = carpeta_datos(); cfgs = catalogo()
    en_cache = sum(1 for p in peticiones if (datos / "crudo" / p.fuente / p.destino).exists())
    faltan = sorted({n for p in peticiones for n in p.cabeceras_credencial.values() if not credencial(n)})
    return {"fuentes": sorted({p.fuente for p in peticiones}), "peticiones": len(peticiones), "en_cache": en_cache,
            "a_descargar": len(peticiones) - en_cache, "credenciales_que_faltan": faltan,
            "paginacion": any(p.paginada for p in peticiones),
            "licencias": {p.fuente: cfgs[p.fuente].get("atribucion", "") for p in peticiones}}


def cmd_plan(a):
    print(json.dumps(resumen_plan(planificar(a.fuente, a.operacion, a)), ensure_ascii=False, indent=1))


NECESIDADES = {   # qué fuente cubre cada necesidad, en orden de preferencia
    "resultados": [("football-data", "temporada"), ("openfootball", "temporada"), ("api-football", "partidos")],
    "estadisticas_partido": [("football-data", "temporada"), ("api-football", "partidos")],
    "clasificacion": [("api-football", "clasificacion")],
    "jugadores": [("api-football", "jugadores")],
    "eventos": [("statsbomb", "eventos")],
    "elo": [("clubelo", "fecha")],
}


def cmd_plan_liga(a):
    sys.path.insert(0, str(AQUI)); import base_ligas as bl
    con = bl.conectar_bd(carpeta_datos())
    codigos = bl.codigos_liga(con, a.liga)
    if not codigos: raise SystemExit(f"{a.liga} no está en la base de ligas (python base_ligas.py sembrar)")
    salida = {"liga": a.liga, "temporada": a.temporada, "necesidades": {}, "sin_cobertura": []}
    for nec in a.necesito.split(","):
        hecho = False
        for fuente, op in NECESIDADES.get(nec.strip(), []):
            cod = codigos.get(fuente)
            if fuente == "clubelo":
                a.fecha = a.fecha or f"{ad.anio_inicio(a.temporada) + 1}-01-15"
            elif not cod:
                continue
            a.codigo, a.competicion = cod, cod
            try:
                peticiones = planificar(fuente, "partidos" if (fuente == "statsbomb" and op == "eventos" and not _sb_partidos(a)) else op, a)
            except (LookupError, ValueError) as e:
                salida["necesidades"].setdefault(nec, []).append({"fuente": fuente, "aviso": str(e)}); continue
            r = resumen_plan(peticiones); r["fuente"] = fuente; r["operacion"] = op
            salida["necesidades"][nec] = r; hecho = True; break
        if not hecho and nec not in salida["necesidades"]: salida["sin_cobertura"].append(nec)
    total = sum(v.get("a_descargar", 0) for v in salida["necesidades"].values() if isinstance(v, dict))
    salida["pregunta_sugerida"] = (f"Para el informe necesito conectarme a {', '.join(sorted({v['fuente'] for v in salida['necesidades'].values() if isinstance(v, dict)}))} "
                                  f"({total} descargas; lo demás ya está en caché). ¿Me conecto?") if total else "Todo lo necesario está en caché: no hace falta conectarse."
    print(json.dumps(salida, ensure_ascii=False, indent=1))


def _sb_partidos(a):
    try:
        ad.statsbomb_partidos_en_cache(carpeta_datos() / "crudo", a.competicion, None, a.temporada); return True
    except LookupError:
        return False


def cmd_preparar(a):
    cfgs = catalogo()
    ids = list(cfgs) if a.todas else [a.fuente]
    for i in ids:
        c = cfgs[i]
        if c["acceso"] == "herramienta":
            if c.get("comprobar"): print(f"· {c['nombre']}: {'instalado' if shutil.which(c['comprobar']) else 'no instalado → ' + c['url']}")
            elif c.get("nota"): print(f"· {c['nombre']}: {c['nota']}")
            continue
        if c["acceso"] == "manual":
            print(f"· {c['nombre']}: consulta manual. {c.get('como_usar', '')}"); continue
        if c["acceso"] == "abierta":
            print(f"· {c['nombre']}: no necesita cuenta. Lista."); continue
        pq = c.get("requiere_paquete")
        if pq and not pq.startswith("R:") and importlib.util.find_spec(pq if pq == "SoccerNet" else pq.lower()) is None:
            if a.instalar:
                subprocess.run([sys.executable, "-m", "pip", "install", pq], check=False)
            else:
                print(f"· {c['nombre']}: falta el paquete {pq} → python -m pip install {pq}   (o repite con --instalar)")
        if c["acceso"] == "libreria": continue
        faltan = [n for n in c.get("credenciales", []) if not credencial(n)]
        if not faltan:
            print(f"· {c['nombre']}: clave lista."); continue
        if c.get("credenciales_opcionales"):
            print(f"· {c['nombre']}: lista sin cuenta para lo básico. Opcional: {c.get('donde_clave', '')} ({c['registro']}).")
            if not (a.fuente == i and sys.stdin.isatty()): continue
        print(f"\n· {c['nombre']}: necesita una cuenta gratuita (la creas tú: el agente no se registra en tu nombre).")
        print(f"  1) Regístrate: {c['registro']}\n  2) Copia la clave: {c.get('donde_clave', '')}")
        if not a.sin_navegador and sys.stdin.isatty():
            try: webbrowser.open(c["registro"])
            except Exception: pass
        if not sys.stdin.isatty():
            print("  3) Guárdala con  python conectar.py preparar " + i + "  en una terminal (pide la clave sin mostrarla)."); continue
        for n in faltan:
            v = getpass.getpass(f"  Pega {n} (no se verá; Intro para saltar): ").strip()
            if not v: continue
            if guardar_credencial(n, v):
                print(f"  {n} guardada en el llavero del sistema.")
            else:
                print(f"  No hay llavero disponible (python -m pip install keyring). Guárdala como variable de entorno tú mismo:\n"
                      f"    Windows PowerShell:  [Environment]::SetEnvironmentVariable('{n}', '<tu clave>', 'User')\n"
                      f"    macOS / Linux:       añade  export {n}=<tu clave>  a tu ~/.zshrc o ~/.bashrc")


PRUEBAS = {
    "statsbomb": ("competiciones", {}),
    "openfootball": ("temporada", {"codigo": "es.1", "temporada": "2024-25"}),
    "football-data": ("temporada", {"codigo": "SP1", "temporada": "2024-25"}),
    "clubelo": ("fecha", {"fecha": "2025-01-15"}),
    "api-football": ("status", {}),
}


def cmd_probar(a):
    cfgs = catalogo()
    ids = [i for i, c in cfgs.items() if c["acceso"] in ("abierta", "clave")] if a.todas else [a.fuente]
    permiso(ids, a)
    datos = carpeta_datos(); filas = []
    for i in ids:
        if i in PRUEBAS:
            op, extra = PRUEBAS[i]
            ns = argparse.Namespace(**{**vars(a), **{k: None for k in ("competicion", "temporada", "temporada_id", "codigo", "fecha", "partidos", "max_partidos")}, **extra})
            r = ejecutar(ad.PLANIFICADORES[i](cfgs[i], op, args_operacion(ns), datos / "crudo"), cfgs, datos, refrescar=True)
            filas.append((i, "OK" if not r["parada"] and r["descargado"] else "FALLA", r["parada"] or ", ".join(r["archivos"])))
        elif i == "kaggle":
            filas.append((i, *_kaggle(["datasets", "list", "-s", "football", "--csv"], probar=True)))
        elif i == "soccernet":
            ok = importlib.util.find_spec("SoccerNet") is not None
            filas.append((i, "OK" if ok else "FALLA", "paquete listo; etiquetas sin clave" + ("" if credencial("SOCCERNET_PASSWORD") else "; vídeos: falta NDA") if ok else "pip install SoccerNet"))
    for f in filas: print(f"{f[0]:16} {f[1]:6} {f[2]}")
    sys.exit(0 if all(f[1] == "OK" for f in filas) else 1)


def _entorno_con_credenciales(nombres):
    env = dict(os.environ)
    for n in nombres:
        v = credencial(n)
        if v: env[n] = v
    return env


def _kaggle(argumentos, probar=False, carpeta=None):
    if not shutil.which("kaggle"): return "FALLA", "falta el paquete: python -m pip install kaggle"
    if not credencial("KAGGLE_USERNAME") or not credencial("KAGGLE_KEY"): return "FALLA", "faltan KAGGLE_USERNAME/KAGGLE_KEY → preparar kaggle"
    r = subprocess.run(["kaggle", *argumentos], capture_output=True, text=True, env=_entorno_con_credenciales(["KAGGLE_USERNAME", "KAGGLE_KEY"]), cwd=carpeta)
    if r.returncode != 0: return "FALLA", (r.stderr or r.stdout).strip()[-200:]
    return "OK", (f"{max(0, len(r.stdout.splitlines()) - 1)} datasets encontrados" if probar else r.stdout.strip()[-300:])


def cmd_descargar(a):
    cfgs, datos = catalogo(), carpeta_datos()
    c = cfgs.get(a.fuente) or sys.exit(f"Fuente desconocida: {a.fuente}")
    if c["acceso"] == "manual":
        sys.exit(f"{c['nombre']} es de consulta manual: {c.get('como_usar', '')}  Después usa: conectar.py importar {a.fuente} ARCHIVO")
    if c["acceso"] in ("libreria", "herramienta"):
        sys.exit(f"{c['nombre']} no es una fuente que se descargue.")
    if a.fuente == "kaggle": return _descargar_kaggle(a, c, datos)
    if a.fuente == "soccernet": return _descargar_soccernet(a, c, datos)
    peticiones = planificar(a.fuente, a.operacion, a)
    permiso([a.fuente], a)
    r = ejecutar(peticiones, cfgs, datos, a.refrescar)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(1 if r["parada"] else 0)


def _descargar_kaggle(a, c, datos):
    permiso(["kaggle"], a)
    if a.operacion == "buscar":
        print(_kaggle(["datasets", "list", "-s", a.texto or "football", "--csv"])[1]); return
    destino = datos / "crudo" / "kaggle" / a.codigo.replace("/", "__"); destino.mkdir(parents=True, exist_ok=True)
    est, msg = _kaggle(["datasets", "metadata", "-d", a.codigo, "-p", str(destino)])
    licencia = ""
    try:
        meta = json.loads((destino / "dataset-metadata.json").read_text(encoding="utf-8"))
        licencia = ", ".join(l.get("name", "") for l in meta.get("licenses", []))
    except (OSError, ValueError):
        pass
    est, msg = _kaggle(["datasets", "download", "-d", a.codigo, "-p", str(destino), "--unzip"])
    registrar(datos, {"fecha_utc": _ahora(), "fuente": "kaggle", "url": f"https://www.kaggle.com/datasets/{a.codigo}", "archivo": str(destino.relative_to(datos)),
                      "estado": "descargado" if est == "OK" else "error", "licencia": licencia or "sin licencia declarada: no usar en material que se venda"})
    print(f"{est} · licencia: {licencia or 'sin declarar'} · {msg}")


def _descargar_soccernet(a, c, datos):
    permiso(["soccernet"], a)
    if importlib.util.find_spec("SoccerNet") is None: sys.exit("Falta el paquete: python -m pip install SoccerNet")
    destino = datos / "crudo" / "soccernet"; partes = (a.partes or "train,valid,test").split(",")
    from SoccerNet.Downloader import SoccerNetDownloader
    d = SoccerNetDownloader(LocalDirectory=str(destino))
    if a.operacion == "videos":
        clave = credencial("SOCCERNET_PASSWORD") or sys.exit("Los vídeos exigen el NDA de SoccerNet: guarda SOCCERNET_PASSWORD con 'preparar soccernet'.")
        d.password = clave; d.downloadGames(files=["1_224p.mkv", "2_224p.mkv"], split=partes)
    else:
        d.downloadGames(files=["Labels-v2.json"], split=partes)
    registrar(datos, {"fecha_utc": _ahora(), "fuente": "soccernet", "url": c["url"], "archivo": str(destino.relative_to(datos)), "estado": "descargado", "licencia": c["licencia"]})
    print(f"SoccerNet {a.operacion} → {destino}")


def cmd_importar(a):
    cfgs, datos = catalogo(), carpeta_datos()
    if a.fuente not in cfgs: sys.exit(f"Fuente desconocida: {a.fuente}")
    origen = Path(a.archivo)
    destino = datos / "crudo" / a.fuente / "manual" / f"{datetime.date.today():%Y%m%d}_{origen.name}"
    destino.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(origen, destino)
    b = destino.read_bytes()
    registrar(datos, {"fecha_utc": _ahora(), "fuente": a.fuente, "url": "exportación manual", "archivo": str(destino.relative_to(datos)), "bytes": len(b),
                      "sha256": hashlib.sha256(b).hexdigest()[:16], "estado": "manual", "licencia": cfgs[a.fuente].get("licencia", "")})
    print(f"Importado: {destino}")
    if destino.suffix.lower() == ".csv":
        import base_ligas as bl, contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): bl.cmd_cargar(argparse.Namespace())
        n = bl.conectar_bd(datos).execute("SELECT filas FROM importaciones WHERE archivo=?", (str(destino.relative_to(datos / "crudo")),)).fetchone()
        print(f"Cargado en la base (tabla datos_manuales): {n[0] if n else 0} filas. Consulta:  base_ligas.py consultar manual")
    else:
        print("Guardado en la caché. Solo los CSV se cargan en la base; exporta la tabla como CSV si quieres consultarla.")


def cmd_abrir(a):
    c = catalogo()[a.fuente]; webbrowser.open(c["url"]); print(f"Abierto {c['url']} para consulta manual. {c.get('como_usar', '')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="orden", required=True)
    def comunes(p):
        p.add_argument("--online", action="store_true", help="permite salir a internet (solo tras permiso del usuario)")
        p.add_argument("--si", action="store_true", help="el usuario ya confirmó en el chat")
    p = sp.add_parser("catalogo"); p.add_argument("--acceso"); p.add_argument("--json", action="store_true"); p.set_defaults(f=cmd_catalogo)
    p = sp.add_parser("estado"); p.add_argument("--json", action="store_true"); p.set_defaults(f=cmd_estado)
    for nombre, fn in (("plan", cmd_plan), ("descargar", cmd_descargar)):
        p = sp.add_parser(nombre); p.add_argument("fuente"); p.add_argument("operacion")
        for o in ("--competicion", "--temporada", "--temporada-id", "--codigo", "--fecha", "--partidos", "--texto", "--partes"): p.add_argument(o)
        p.add_argument("--max-partidos", type=int); p.add_argument("--refrescar", action="store_true"); comunes(p); p.set_defaults(f=fn)
    p = sp.add_parser("plan-liga"); p.add_argument("--liga", required=True); p.add_argument("--temporada", required=True)
    p.add_argument("--necesito", default="resultados,estadisticas_partido,jugadores,eventos,elo"); p.add_argument("--fecha")
    for o in ("--temporada-id", "--partidos", "--codigo", "--competicion"): p.add_argument(o)
    p.add_argument("--max-partidos", type=int); p.set_defaults(f=cmd_plan_liga)
    p = sp.add_parser("preparar"); p.add_argument("fuente", nargs="?"); p.add_argument("--todas", action="store_true")
    p.add_argument("--instalar", action="store_true"); p.add_argument("--sin-navegador", action="store_true"); p.set_defaults(f=cmd_preparar)
    p = sp.add_parser("probar"); p.add_argument("fuente", nargs="?"); p.add_argument("--todas", action="store_true"); comunes(p); p.set_defaults(f=cmd_probar)
    p = sp.add_parser("importar"); p.add_argument("fuente"); p.add_argument("archivo"); p.set_defaults(f=cmd_importar)
    p = sp.add_parser("abrir"); p.add_argument("fuente"); p.set_defaults(f=cmd_abrir)
    a = ap.parse_args()
    if a.orden in ("preparar", "probar") and not a.fuente and not a.todas: ap.error("indica una FUENTE o --todas")
    a.f(a)


if __name__ == "__main__":
    main()
