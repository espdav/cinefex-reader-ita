import tempfile,unittest
from pathlib import Path
from bump_reader_cache import bump_reader_cache,READER_CURRENT,OLD_CONTENT,NEW_CONTENT,OLD_VIEW_OLDEST,OLD_VIEW,OLD_VIEW_EARLY,NEW_VIEW

class ReaderCacheBumpTests(unittest.TestCase):
 def test_bumps_only_reader_reference_and_is_idempotent(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp); (root/"issues").mkdir()
   for n in range(1,173):
    directory=root/"issues"/str(n); directory.mkdir()
    (directory/"index.html").write_text(f'<script src="{READER_CURRENT}"></script><script src="{OLD_CONTENT}"></script><script src="{OLD_VIEW_OLDEST if n==1 else OLD_VIEW_EARLY if n<=3 else OLD_VIEW}"></script>',encoding="utf-8")
   changed=bump_reader_cache(root)
   self.assertEqual(len(changed),172)
   self.assertTrue(all(NEW_CONTENT in p.read_text() and NEW_VIEW in p.read_text() and OLD_CONTENT not in p.read_text() and OLD_VIEW_OLDEST not in p.read_text() and OLD_VIEW not in p.read_text() and OLD_VIEW_EARLY not in p.read_text() for p in changed))
   self.assertEqual(bump_reader_cache(root),[])
 def test_refuses_partial_or_ambiguous_migration(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp); (root/"issues/1").mkdir(parents=True)
   (root/"issues/1/index.html").write_text(f'<script src="{READER_CURRENT}"></script><script src="{OLD_CONTENT}"></script><script src="{OLD_VIEW}"></script>',encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"exactly 172"): bump_reader_cache(root)
if __name__=="__main__": unittest.main()
