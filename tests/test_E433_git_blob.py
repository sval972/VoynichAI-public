import unittest,hashlib
from tools.E433_git_blob import git_blob,validate,source_url
class Fixtures(unittest.TestCase):
    def test_empty(self):self.assertEqual(git_blob(b''),'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391')
    def test_known_hello(self):self.assertEqual(git_blob(b'hello\n'),'ce013625030ba8dba906f756967f9e9ca394464a')
    def test_literal_newlines(self):self.assertNotEqual(git_blob(b'a\n'),git_blob(b'a\r\n'))
    def test_size_and_digest(self):
        b='אב'.encode('utf8');self.assertEqual(validate(b,len(b),git_blob(b)),hashlib.sha256(b).hexdigest())
        for size,digest in [(len(b)+1,git_blob(b)),(len(b),'0'*40),(-1,git_blob(b))]:
            with self.assertRaises(ValueError):validate(b,size,digest)
    def test_raw_only(self):
        with self.assertRaises(TypeError):git_blob('a')
    def test_paths(self):
        c='1'*40;self.assertTrue(source_url(c,'scripts/rebuild_overlay_defaults.py').endswith('/scripts/rebuild_overlay_defaults.py'))
        for path in ['../README.md','/README.md','scripts\\x.py','x.py?q=1','./README.md','a//b.py']:
            with self.assertRaises(ValueError):source_url(c,path)
if __name__=='__main__':unittest.main()
