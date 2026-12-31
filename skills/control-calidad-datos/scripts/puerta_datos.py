#!/usr/bin/env python3
"""Gate of real local SQLite coverage + immutable-file verification; no networking."""
import argparse, csv, datetime as dt, fnmatch, hashlib, json, sqlite3, sys
from pathlib import Path
TABLES = {'partidos','jugadores_temporada','jugadores_partido','estadisticas_equipo_partido','alineaciones','eventos_partido','clasificacion'}
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def quote(name):
    if not isinstance(name,str) or not name.isidentifier(): raise ValueError('identificador inválido')
    return '"' + name + '"'
def instant(x):
    d=dt.datetime.fromisoformat(x.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('fecha sin zona horaria')
    return d
def audit(db,manifest,policy,now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    if not db.is_file() or not manifest.is_file(): return {'status':'BLOQUEADO','checks':[{'reason':'Falta base o manifiesto de extracción'}]}
    cfg=json.loads(policy.read_text(encoding='utf-8'))
    req=cfg['requirements']
    if not isinstance(req,list) or not req: raise ValueError('política vacía')
    root=manifest.parent.resolve()
    with manifest.open(encoding='utf-8-sig',newline='') as f: records=list(csv.DictReader(f))
    out=[]
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        for r in req:
            source,league,season,table=(r[x] for x in ('source','league','season','table'))
            patterns=r['file_patterns']; cols=r['columns']; min_rows=r['min_rows']; max_age=r['max_age_hours']
            if table not in TABLES or not isinstance(min_rows,int) or min_rows<1 or not 0<max_age<=168 or not patterns or not cols: raise ValueError('requisito inválido')
            if not all(isinstance(v,str) and v for v in patterns+cols): raise ValueError('columnas/patrones inválidos')
            if not isinstance(r.get('max_data_lag_days'),int) or not 1<=r['max_data_lag_days']<=60: raise ValueError('max_data_lag_days obligatorio (1-60)')
            date_col=r.get('date_column')
            if not isinstance(date_col,str) or not date_col.isidentifier(): raise ValueError('date_column obligatorio')
            if not isinstance(r.get('min_nonnull_fraction'),(int,float)) or not 0<r['min_nonnull_fraction']<=1: raise ValueError('fracción inválida')
            reasons=[]; sources=[]; last_data=None
            for pat in patterns:
                candidates=[m for m in records if m.get('fuente')==source and m.get('estado')=='descargado' and fnmatch.fnmatchcase(m.get('archivo',''),pat)]
                valid=False
                for m in reversed(candidates):
                    try:
                        path=(root/m['archivo']).resolve()
                        if not path.is_relative_to(root) or not path.is_file() or not m.get('licencia'): continue
                        delta=(now-instant(m['fecha_utc'])).total_seconds()/3600
                        if delta<0 or delta>max_age: continue
                        sha=m['sha256']
                        # v0.8 stores 16 hexadecimal characters; retain actual full hash in the result.
                        full=digest(path)
                        if len(sha) not in (16,64) or full[:len(sha)]!=sha or path.stat().st_size!=int(m['bytes']): continue
                        sources.append({'file':m['archivo'],'sha256':full,'retrieved_at':m['fecha_utc'],'license':m['licencia']})
                        valid=True;break
                    except (OSError,ValueError,KeyError): continue
                if not valid: reasons.append('Falta archivo fresco, íntegro y con licencia: '+pat)
            fields={v[1] for v in con.execute('PRAGMA table_info('+quote(table)+')')}
            if not {'fuente','liga_id','temporada'}.issubset(fields):
                reasons.append('Tabla o dimensiones inexistentes'); n=0; coverage={}
            else:
                missing=[c for c in cols if c not in fields]
                if missing: reasons.append('Métricas no disponibles: '+', '.join(missing))
                exists=[c for c in cols if c in fields]
                select='count(*)'+''.join(',sum(case when '+quote(c)+' is not null then 1 else 0 end)' for c in exists)
                row=con.execute('SELECT '+select+' FROM '+quote(table)+' WHERE fuente=? AND liga_id=? AND temporada=?',(source,league,season)).fetchone()
                n=row[0];coverage={c:(row[i+1] or 0)/n if n else 0 for i,c in enumerate(exists)}
                if date_col not in fields:
                    reasons.append('Sin fecha efectiva de dato: '+date_col)
                else:
                    # Calendario futuro y partidos sin resultado no certifican frescura.
                    condition=' AND goles_local IS NOT NULL AND goles_visitante IS NOT NULL' if table=='partidos' else ''
                    if table=='partidos' and not {'goles_local','goles_visitante'}.issubset(fields): reasons.append('Sin columnas de marcador')
                    else:
                        last_data=con.execute('SELECT max(date('+quote(date_col)+')) FROM '+quote(table)+' WHERE fuente=? AND liga_id=? AND temporada=? AND date('+quote(date_col)+')<=?'+condition,(source,league,season,now.date().isoformat())).fetchone()[0]
                        if not last_data or (now.date()-dt.date.fromisoformat(last_data)).days>r['max_data_lag_days']:
                            reasons.append('Corte de datos desactualizado o desconocido: '+str(last_data))
                if n<min_rows: reasons.append(f'Registros {n} < {min_rows}')
                for c,v in coverage.items():
                    if v<r['min_nonnull_fraction']: reasons.append(f'Cobertura {c}: {v:.1%}')
            out.append({'source':source,'league':league,'season':season,'table':table,'rows':n,'last_data_date':last_data,'coverage':coverage,'evidence':sources,'reasons':reasons,'ok':not reasons})
    return {'status':'DATOS_APTOS' if all(x['ok'] for x in out) else 'BLOQUEADO','policy_sha256':digest(policy),'checked_at':now.isoformat(),'checks':out,'warning':'No certifica identidad, vínculo archivo-fila, licencia comercial ni evaluación deportiva; exige validación posterior.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--db',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--policy',type=Path,required=True);a=p.parse_args()
    try: result=audit(a.db,a.manifest,a.policy);print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['status']=='DATOS_APTOS' else 1
    except (OSError,ValueError,KeyError,TypeError,sqlite3.Error) as e:
        print(json.dumps({'status':'CONFIG_INVALIDA','reason':str(e)},ensure_ascii=False));return 2
if __name__=='__main__':sys.exit(main())
