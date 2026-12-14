import unittest,tempfile,shutil,subprocess
from pathlib import Path
from local_video import probe,export_clip
class VideoTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"ffmpeg optional in bootstrap CI; required in media gate")
    def test_real_clip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"original.mp4";q=Path(d)/"clip.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=green:s=160x90:r=25","-t","2","-c:v","libx264",str(p)],check=True)
            h=probe(p)["sha256"];r=export_clip(p,q,.4,1.4)
            self.assertEqual(h,probe(p)["sha256"])
            self.assertAlmostEqual(float(r["clip"]["metadata"]["format"]["duration"]),1,delta=.1)
            with self.assertRaises(ValueError):export_clip(p,q,0,1)
