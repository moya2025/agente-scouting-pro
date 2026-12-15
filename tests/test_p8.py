import unittest,tempfile,sqlite3,zipfile
from pathlib import Path
from contextlib import closing
from local_backup import backup_sqlite,verify_backup
class BackupTest(unittest.TestCase):
    def test_backup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"db";z=Path(d)/"b.zip"
            with closing(sqlite3.connect(p)) as db:
                db.execute("CREATE TABLE t(x)")
                db.execute("INSERT INTO t VALUES(1)")
                db.commit()
            self.assertEqual(backup_sqlite(p,z),verify_backup(z))
            with zipfile.ZipFile(z,"a") as f:f.writestr("extra","bad")
            with self.assertRaises(ValueError):verify_backup(z)
