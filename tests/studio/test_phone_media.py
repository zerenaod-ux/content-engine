import hashlib,subprocess,tempfile,unittest
from pathlib import Path
from studio_lib.phone_media import prepare
class PhoneMedia(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.folder=tempfile.TemporaryDirectory();cls.root=Path(cls.folder.name);cls.source=cls.root/'source.mp4'
  subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=navy:s=128x224:r=10','-f','lavfi','-i','sine=frequency=440:sample_rate=24000','-t','0.5','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(cls.source)],check=True)
 @classmethod
 def tearDownClass(cls):cls.folder.cleanup()
 def test_small_encoded_media_is_delivered_byte_exact(self):
  target=self.root/'phone.mp4';r=prepare(self.source,target)
  self.assertTrue(r['original_preserved']);self.assertEqual(self.source.read_bytes(),target.read_bytes());self.assertEqual(r['source_sha256'],r['delivered_sha256'])
 def test_unreadably_small_transport_budget_is_held(self):
  with self.assertRaisesRegex(ValueError,'cannot preserve readable'):prepare(self.source,self.root/'refused.mp4',limit=1)


def test_high_sample_rate_audio_is_resampled_to_48k(tmp_path):
    """2026-12-14: Instagram refused the drawbridge video because its audio was 96 kHz."""
    import subprocess
    from studio_lib import phone_media as p
    src = tmp_path / 'a.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=320x568:rate=30', '-f', 'lavfi', '-i',
                    'sine=sample_rate=96000', '-t', '1', '-c:v', 'libx264', '-c:a', 'aac', '-ar', '96000', str(src)], check=True)
    out = tmp_path / 'b.mp4'
    p.prepare(src, out)
    a = next(s for s in p.probe(out)['streams'] if s['codec_type'] == 'audio')
    assert int(a['sample_rate']) == 48000
