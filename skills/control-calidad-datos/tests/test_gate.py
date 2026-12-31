import csv,datetime as dt,hashlib,json,sqlite3,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from puerta_datos import audit
class Test(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name);self.db=self.p/'ligas.sqlite';self.m=self.p/'manifiesto.csv';self.pol=self.p/'policy.json';self.raw=self.p/'raw.json'
  self.raw.write_text('{"data":[1]}');self.now=dt.datetime(2026,12,31,8,tzinfo=dt.timezone.utc)
  with sqlite3.connect(self.db) as c:
   c.execute('create table jugadores_temporada(fuente,liga_id,temporada,jugador_id,minutos,goles,asistencias,fecha_dato)')
   c.execute("insert into jugadores_temporada values('a','ES2','2026-27','1',900,5,0,'2026-12-30')")
  self.r={'source':'a','league':'ES2','season':'2026-27','table':'jugadores_temporada','columns':['minutos','goles','asistencias'],'min_rows':1,'max_age_hours':36,'date_column':'fecha_dato','max_data_lag_days':14,'min_nonnull_fraction':1,'file_patterns':['raw.json']}
  self.policy();self.manifest()
 def tearDown(self):self.t.cleanup()
 def policy(self):self.pol.write_text(json.dumps({'requirements':[self.r]}))
 def manifest(self,age=1,license='test'):
  row={'fuente':'a','estado':'descargado','archivo':'raw.json','fecha_utc':(self.now-dt.timedelta(hours=age)).isoformat(),'licencia':license,'sha256':hashlib.sha256(self.raw.read_bytes()).hexdigest(),'bytes':self.raw.stat().st_size}
  with self.m.open('w') as f:
   w=csv.DictWriter(f,fieldnames=row);w.writeheader();w.writerow(row)
 def result(self):return audit(self.db,self.m,self.pol,self.now)['status']
 def test_pass(self):self.assertEqual(self.result(),'DATOS_APTOS')
 def test_stale(self):self.manifest(40);self.assertEqual(self.result(),'BLOQUEADO')
 def test_hash(self):self.raw.write_text('changed');self.assertEqual(self.result(),'BLOQUEADO')
 def test_license(self):self.manifest(1,'');self.assertEqual(self.result(),'BLOQUEADO')
 def test_missing_metric(self):self.r['columns'].append('xg');self.policy();self.assertEqual(self.result(),'BLOQUEADO')
 def test_missing_source(self):self.r['source']='b';self.policy();self.assertEqual(self.result(),'BLOQUEADO')
 def test_null_not_zero(self):
  with sqlite3.connect(self.db) as c:c.execute('update jugadores_temporada set asistencias=NULL')
  self.assertEqual(self.result(),'BLOQUEADO')
 def test_stale_content(self):
  with sqlite3.connect(self.db) as c:c.execute("update jugadores_temporada set fecha_dato='2026-09-20'")
  self.assertEqual(self.result(),'BLOQUEADO')
 def test_future_only(self):
  with sqlite3.connect(self.db) as c:c.execute("update jugadores_temporada set fecha_dato='2027-01-15'")
  self.assertEqual(self.result(),'BLOQUEADO')
 def test_wrong_season(self):self.r['season']='2025-26';self.policy();self.assertEqual(self.result(),'BLOQUEADO')
 def test_no_requirements(self):
  self.pol.write_text('{"requirements":[]}')
  with self.assertRaises(ValueError):self.result()
if __name__=='__main__':unittest.main()
