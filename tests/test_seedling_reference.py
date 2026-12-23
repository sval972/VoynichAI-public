import unittest,hashlib
from src.corpus.seedling_reference import byte_roles,reference_views
class Fixtures(unittest.TestCase):
 def verify(self,p):
  r=byte_roles(p);z=r['roles'];self.assertEqual(z[0]['start_byte'],0);self.assertEqual(z[-1]['end_byte'],len(p));self.assertTrue(all(a['end_byte']==b['start_byte'] for a,b in zip(z,z[1:])));self.assertEqual(b''.join(p[x['start_byte']:x['end_byte']] for x in z),p);self.assertTrue(all(hashlib.sha256(p[x['start_byte']:x['end_byte']]).hexdigest()==x['sha256'] for x in z));return r
 def test_LF(self):self.assertEqual(self.verify(b'h\n'*4+b'x\n'*100)['roles'][1]['line_count'],66)
 def test_CRLF(self):self.assertEqual(self.verify(b'h\r\n'*4+b'x\r\n'*100)['roles'][2]['line_count'],17)
 def test_no_terminal_LF(self):self.assertEqual(self.verify(b'h\n'*4+b'x\n'*99+b'x')['body_lines'],100)
 def test_empty(self):self.assertEqual(self.verify(b'')['total_LF_lines'],0)
 def test_short_header(self):self.assertEqual(self.verify(b'a\nb')['roles'][1]['byte_count'],0)
 def test_uneven(self):self.assertEqual([x['line_count'] for x in self.verify(b'h\n'*4+b'x\n'*7)['roles']],[4,4,1,2])
 def test_no_LF(self):self.assertEqual(self.verify(b'abc')['roles'][0]['byte_count'],3)
 def test_forbidden_invalid_bytes(self):
  p=b'h\n'*4+b'a\n'*66+b'\xff\n'*34;r=self.verify(p);z=r['roles'][1];self.assertEqual(p[z['start_byte']:z['end_byte']].decode('utf8'),'a\n'*66)
 def test_reference_invalid_bytes_refused(self):
  p=b'h\n'*4+b'\xff\n'*100;r=self.verify(p);z=r['roles'][1]
  with self.assertRaises(UnicodeDecodeError):p[z['start_byte']:z['end_byte']].decode('utf8')
 def test_literal(self):
  t=' א\u05b0 ך כ \u00a0A! ';v,a=reference_views(t);self.assertEqual(v['LITERAL_WS'],['א\u05b0','ך','כ','A!']);self.assertEqual(v['LETTER_RUN_NFC_LOWER'],['א\u05b0','ך','כ','a'])
 def test_nfc_lower(self):self.assertEqual(reference_views('A\u0301 É!')[0]['LETTER_RUN_NFC_LOWER'],['á','é'])
 def test_orphan_marks(self):v,a=reference_views('\u0301a !\u0301');self.assertEqual(v['LETTER_RUN_NFC_LOWER'],['a']);self.assertEqual(a['orphan_mark_count'],2)
 def test_long_tokens_retained(self):self.assertEqual(reference_views('a'*51)[0]['LITERAL_WS'],['a'*51])
 def test_byte_type(self):
  with self.assertRaises(TypeError):byte_roles('notbytes')
if __name__=='__main__':unittest.main()
