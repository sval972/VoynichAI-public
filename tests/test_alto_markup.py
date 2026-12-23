import unittest
from src.corpus.alto_markup import extract,delimiters,inventory,tag_end
class TestAlto(unittest.TestCase):
 def xml(self,content,extra=''):
  return ('<alto><TextLine ID="L">'+f'<String {extra} CONTENT="{content}"/>'+'</TextLine></alto>').encode()
 def test_unicode_offsets(self):
  raw='<alto>\r\n<TextLine ID="א"><String CONTENT="אב[ג]"/></TextLine></alto>'.encode();s=extract(raw)[0]['strings'][0];self.assertEqual(raw[s['content_byte_start']:s['content_byte_end']].decode(),'אב[ג]');self.assertEqual(s['content'],'אב[ג]')
 def test_entities(self):
  s=extract(self.xml('&amp;&#x5D0;&quot;&apos;&lt;&gt;'))[0]['strings'][0];self.assertEqual(s['content'],'&א"\'<>')
 def test_quote_and_greater(self):
  r=b"<alto><TextLine><String OTHER='CONTENT=\"fake\" >' CONTENT='a &quot;b&quot; > c'/></TextLine></alto>";self.assertEqual(extract(r)[0]['strings'][0]['content'],'a "b" > c')
 def test_empty_and_missing_ids(self):
  r=b'<alto><TextLine><String CONTENT=""/></TextLine></alto>';x=extract(r);self.assertIsNone(x[0]['line_id']);self.assertIsNone(x[0]['strings'][0]['string_id']);self.assertEqual(inventory(x)['empty_strings'],1)
 def test_attribute_whitespace(self):
  self.assertEqual(extract(self.xml('a\r\nb\tc&#10;d'))[0]['strings'][0]['content'],'a b c\nd')
 def test_balanced(self):self.assertEqual(delimiters('[x](y)'),[])
 def test_crossed_and_unclosed(self):self.assertTrue(delimiters('[(])'));self.assertEqual(delimiters('[a')[0]['kind'],'unmatched_open')
 def test_unsupported(self):
  for raw in [b'<!DOCTYPE alto><alto/>',b'<alto><String CONTENT="x"/></alto>',b'<alto><TextLine><String/></TextLine></alto>']:
   with self.assertRaises(ValueError):extract(raw)
 def test_ligature_and_marks(self):
  x=inventory(extract(self.xml('ﭏ[]():/\'·')));self.assertEqual(x['marks']['ﭏ'],1);self.assertEqual(x['decoded_codepoints'],9)
 def test_scanner_unterminated(self):
  with self.assertRaises(ValueError):tag_end(b'<a x="bad>',0)
if __name__=='__main__':unittest.main()
