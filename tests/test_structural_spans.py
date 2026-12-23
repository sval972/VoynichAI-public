import unittest,hashlib
from src.corpus.structural_spans import inventory
class Spans(unittest.TestCase):
 def test_unicode(self):
  b='#META# v\n\n# عربي\n~~עץ\n\n# last'.encode();ll,pp=inventory(b)
  self.assertEqual(len(pp),2);self.assertEqual(b''.join(b[r['byte_start']:r['byte_end']] for r in ll),b)
  self.assertEqual(b[pp[0]['byte_start']:pp[0]['byte_end']].decode(),'# عربي\n~~עץ\n\n')
 def test_crlf(self):
  b=b'header\r\n# a\r\n~~b\r\n# c';ll,pp=inventory(b);self.assertEqual(pp[0]['byte_start'],8);self.assertEqual(pp[0]['byte_end'],18);self.assertEqual(pp[1]['byte_end'],len(b))
 def test_prefixes(self):
  ll,pp=inventory(b'#META# v\n### | head\n#\n# x\n~~y\n');self.assertEqual([r['kind'] for r in ll],['metadata','other','other','paragraph','continuation']);self.assertEqual(len(pp),1)
 def test_empty(self):self.assertEqual(inventory(b''),([],[]))
 def test_no_paragraph(self):self.assertEqual(inventory(b'prefix')[1],[])
 def test_no_newline(self):self.assertEqual(inventory(b'# a')[1][0]['byte_end'],3)
 def test_invalid_utf8(self):
  with self.assertRaises(UnicodeDecodeError):inventory(b'\xff')
 def test_hash(self):
  b=b'# a\n\n# b\n';ll,pp=inventory(b);self.assertEqual([r['sha256'] for r in pp],[hashlib.sha256(b'# a\n\n').hexdigest(),hashlib.sha256(b'# b\n').hexdigest()])
if __name__=='__main__':unittest.main()
