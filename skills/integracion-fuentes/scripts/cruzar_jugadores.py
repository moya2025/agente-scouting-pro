#!/usr/bin/env python3
"""Cruza los jugadores de una fuente con la tabla maestra del club (ID propio).

Orden de métodos (de más a menos fiable):
  1. decisión ya tomada por una persona (decisiones.csv)
  2. ID del proveedor ya guardado en el maestro (columna id_<proveedor>)
  3. fecha de nacimiento + equipo  (o + nombre parecido si cambió de equipo)
  4. nombre parecido DENTRO del mismo equipo y temporada (iniciales, tildes, orden y alias de apodos)
  5. el dorsal solo desempata entre candidatos del mismo equipo, temporada y partido; nunca identifica solo

Umbrales: ≥ --auto (90) se acepta solo; entre --revisar (75) y --auto va a revision.csv; por debajo, «nuevo».

Uso:
  python cruzar_jugadores.py --maestro maestro.csv --fuente fuente.csv --proveedor wyscout \
     --nombre Jugador --equipo Equipo [--temporada Temporada] [--nacimiento Nacimiento] [--id IdWyscout] \
     [--dorsal Dorsal] [--alias-equipos equipos_alias.csv] [--decisiones decisiones.csv] \
     [--actualizar-maestro] [--salida carpeta]

maestro.csv: id_propio, nombre, nacimiento (AAAA-MM-DD), equipo, temporada, [alias «Pedri;P. González»], [dorsal], [id_<proveedor>…]
decisiones.csv (lo rellena una persona tras revisar): proveedor, clave_fuente, id_propio (o NUEVO)
"""
import argparse, json, re, unicodedata
from difflib import SequenceMatcher
from pathlib import Path
import pandas as pd

try:
    from rapidfuzz import fuzz as _rf
except Exception:  # sin dependencia obligatoria
    _rf = None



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

def norm(s):
    if s is None or (isinstance(s, float) and pd.isna(s)): return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9 ]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


STOP_EQ = {"fc", "cf", "cd", "ud", "sd", "rc", "ca", "club", "de", "futbol", "real", "the", "afc", "sc", "ac"}


def norm_equipo(s, alias):
    n = norm(s)
    n = alias.get(n, n)
    t = [w for w in n.split() if w not in STOP_EQ]
    return " ".join(t) or n


def _ratio(a, b):
    if _rf: return _rf.token_set_ratio(a, b)
    ta, tb = set(a.split()), set(b.split())
    inter = " ".join(sorted(ta & tb))
    ra = " ".join(sorted(ta - tb)); rb = " ".join(sorted(tb - ta))
    c1 = (inter + " " + ra).strip(); c2 = (inter + " " + rb).strip()
    pares = [(inter, c1), (inter, c2), (c1, c2)] if inter else [(" ".join(sorted(ta)), " ".join(sorted(tb)))]
    return max(SequenceMatcher(None, x, y).ratio() for x, y in pares) * 100


def parecido_nombre(a, b):
    """0–100. Entiende iniciales («J. Perez» ~ «Juan Perez Garcia») y orden («Perez J.»)."""
    na, nb = norm(a), norm(b)
    if not na or not nb: return 0.0
    if na == nb: return 100.0
    base = _ratio(na, nb)
    ta, tb = na.split(), nb.split()
    corto, largo = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
    plenos = [t for t in corto if len(t) > 1]; inic = [t for t in corto if len(t) == 1]
    if plenos and all(any(SequenceMatcher(None, p, l).ratio() >= .85 for l in largo) for p in plenos):
        resto = [l for l in largo if not any(SequenceMatcher(None, p, l).ratio() >= .85 for p in plenos)]
        if inic and all(any(r.startswith(i) for r in resto) for i in inic):
            base = max(base, 93.0)          # iniciales coherentes con los nombres que faltan
        elif not inic and len(plenos) >= 1:
            base = max(base, 86.0 if len(plenos) == 1 else 92.0)  # solo apellido(s): plausible, mejor revisar si es uno
    return round(base, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--maestro", required=True); ap.add_argument("--fuente", required=True); ap.add_argument("--proveedor", required=True)
    ap.add_argument("--nombre", required=True); ap.add_argument("--equipo", required=True); ap.add_argument("--temporada")
    ap.add_argument("--nacimiento"); ap.add_argument("--id"); ap.add_argument("--dorsal")
    ap.add_argument("--alias-equipos"); ap.add_argument("--decisiones")
    ap.add_argument("--auto", type=float, default=float(parametro("integracion", "umbral_cruce_auto", 90)))
    ap.add_argument("--revisar", type=float, default=float(parametro("integracion", "umbral_cruce_revision", 75)))
    ap.add_argument("--unico", action="store_true", help="La fuente tiene una fila por jugador: un mismo ID asignado dos veces pasa a revisión")
    ap.add_argument("--actualizar-maestro", action="store_true"); ap.add_argument("--salida", default="cruce")
    a = ap.parse_args()
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    M = pd.read_csv(a.maestro, dtype=str).fillna(""); F = pd.read_csv(a.fuente, dtype=str).fillna("")
    alias = {}
    if a.alias_equipos:
        for _, r in pd.read_csv(a.alias_equipos, dtype=str).fillna("").iterrows():
            alias[norm(r["alias"])] = norm(r["canonico"])
    idcol = f"id_{a.proveedor}"
    if idcol not in M: M[idcol] = ""
    M["_eq"] = M["equipo"].map(lambda s: norm_equipo(s, alias))
    M["_alias"] = M.get("alias", pd.Series([""] * len(M))).map(lambda s: [x for x in str(s).split(";") if x.strip()])
    dec = {}
    if a.decisiones and Path(a.decisiones).exists():
        for _, r in pd.read_csv(a.decisiones, dtype=str).fillna("").iterrows():
            if r["proveedor"] == a.proveedor: dec[r["clave_fuente"]] = r["id_propio"]
    filas = []
    for i, r in F.iterrows():
        nom = r[a.nombre]; eq = norm_equipo(r[a.equipo], alias)
        temp = r[a.temporada] if a.temporada else ""; nac = r[a.nacimiento][:10] if a.nacimiento else ""
        idf = r[a.id] if a.id else ""
        dors = r[a.dorsal] if a.dorsal else ""
        clave = idf or f"{norm(nom)}|{eq}|{temp}" + (f"|{dors}" if dors else "")
        res = {"fila": i, "clave_fuente": clave, "nombre_fuente": nom, "equipo_fuente": r[a.equipo], "temporada": temp,
               "id_propio": "", "nombre_maestro": "", "metodo": "", "puntuacion": 0.0, "estado": "nuevo", "alternativas": ""}
        def fijar(mrow, metodo, p, estado="auto"):
            res.update(id_propio=mrow["id_propio"], nombre_maestro=mrow["nombre"], metodo=metodo, puntuacion=p, estado=estado)
        if clave in dec:
            if dec[clave].upper() == "NUEVO": res.update(metodo="decision", estado="nuevo", puntuacion=100)
            else:
                m = M[M["id_propio"] == dec[clave]]
                if len(m): fijar(m.iloc[0], "decision", 100)
            filas.append(res); continue
        if idf:
            m = M[M[idcol] == idf]
            if len(m): fijar(m.iloc[0], "id_proveedor", 100); filas.append(res); continue
        if nac:
            c = M[M["nacimiento"].str[:10] == nac]
            ce = c[c["_eq"] == eq]
            if len(ce) == 1: fijar(ce.iloc[0], "nacimiento+equipo", 100); filas.append(res); continue
            if len(c):
                sc = c.assign(_p=c["nombre"].map(lambda x: parecido_nombre(nom, x)))
                best = sc.sort_values("_p", ascending=False).iloc[0]
                if best["_p"] >= 70:
                    fijar(best, "nacimiento+nombre", float(best["_p"]), "auto" if best["_p"] >= a.revisar else "revision")
                    filas.append(res); continue
        cand = M[M["_eq"] == eq]
        if a.temporada and "temporada" in M: cand = cand[(cand["temporada"] == temp) | (cand["temporada"] == "")]
        if len(cand):
            sc = cand.assign(_p=[max([parecido_nombre(nom, x)] + [parecido_nombre(nom, al) for al in als])
                                 for x, als in zip(cand["nombre"], cand["_alias"])]).sort_values("_p", ascending=False)
            best = sc.iloc[0]; p = float(best["_p"]); metodo = "nombre+equipo"
            if len(sc) > 1 and p - float(sc.iloc[1]["_p"]) < 5:
                if a.dorsal and r[a.dorsal] and "dorsal" in M:
                    md = sc[(sc["_p"] >= a.revisar) & (sc["dorsal"] == r[a.dorsal])]
                    if len(md) == 1: best = md.iloc[0]; p = float(best["_p"]); metodo = "nombre+equipo+dorsal"
                    else: p = min(p, a.auto - 0.1)
                else:
                    p = min(p, a.auto - 0.1)   # empate: que lo vea una persona
                res["alternativas"] = "; ".join(f"{x.nombre} ({x._p:.0f})" for x in sc.head(3).itertuples())
            if p >= a.auto: fijar(best, metodo, p)
            elif p >= a.revisar: fijar(best, metodo, p, "revision")
        filas.append(res)
    C = pd.DataFrame(filas)
    if a.unico and len(C):
        asign = C[(C["id_propio"] != "") & (C["estado"] != "nuevo")]
        rep = asign[asign.duplicated("id_propio", keep=False)]
        for idx in rep.index:
            C.loc[idx, "estado"] = "revision"
            C.loc[idx, "alternativas"] = (C.loc[idx, "alternativas"] + "; " if C.loc[idx, "alternativas"] else "") + \
                f"ID {C.loc[idx, 'id_propio']} asignado a {int((rep['id_propio'] == C.loc[idx, 'id_propio']).sum())} filas"
    if a.dorsal and "dorsal" in M and len(C):  # pista para la revisión humana: quién lleva ese dorsal en el maestro
        for idx in C[C["estado"] == "revision"].index:
            fila = F.loc[C.loc[idx, "fila"]]
            eq = norm_equipo(fila[a.equipo], alias)
            md = M[(M["_eq"] == eq) & (M["dorsal"] == str(fila[a.dorsal]))]
            if len(md) and md.iloc[0]["id_propio"] != C.loc[idx, "id_propio"]:
                C.loc[idx, "alternativas"] = (C.loc[idx, "alternativas"] + "; " if C.loc[idx, "alternativas"] else "") + \
                    f"el dorsal {fila[a.dorsal]} es de {md.iloc[0]['id_propio']} {md.iloc[0]['nombre']} en el maestro"
    C.to_csv(out / "cruce.csv", index=False, encoding="utf-8")
    C[C["estado"] == "revision"].to_csv(out / "revision.csv", index=False, encoding="utf-8")
    C[C["estado"] == "nuevo"].to_csv(out / "nuevos.csv", index=False, encoding="utf-8")
    F2 = F.copy(); F2["id_propio"] = C["id_propio"].where(C["estado"] == "auto", "")
    F2.to_csv(out / "fuente_con_id.csv", index=False, encoding="utf-8")
    if a.actualizar_maestro and a.id:
        for _, r in C[(C["estado"] == "auto") & (C["id_propio"] != "")].iterrows():
            M.loc[M["id_propio"] == r["id_propio"], idcol] = F.loc[r["fila"], a.id]
        M.drop(columns=["_eq", "_alias"]).to_csv(a.maestro, index=False, encoding="utf-8")
    plantilla = out / "decisiones_plantilla.csv"
    C[C["estado"] == "revision"][["clave_fuente", "nombre_fuente", "nombre_maestro", "id_propio", "alternativas"]] \
        .assign(proveedor=a.proveedor).to_csv(plantilla, index=False, encoding="utf-8")
    cuenta = C["estado"].value_counts().to_dict()
    print(json.dumps({"status": "aviso" if cuenta.get("revision") else "ok",
                      "summary": f"{len(C)} filas · auto {cuenta.get('auto', 0)} · revisión {cuenta.get('revision', 0)} · nuevos {cuenta.get('nuevo', 0)}",
                      "metodos": C["metodo"].value_counts().to_dict(),
                      "next_actions": ["Revisa revision.csv y copia tus decisiones a decisiones.csv (proveedor, clave_fuente, id_propio o NUEVO)"]
                      if cuenta.get("revision") else ["Cruce completo: usa fuente_con_id.csv"],
                      "artifacts": [str(out / f) for f in ("cruce.csv", "revision.csv", "nuevos.csv", "fuente_con_id.csv")],
                      "motor_nombres": "rapidfuzz" if _rf else "difflib"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
