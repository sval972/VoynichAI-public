import unittest,hashlib
from src.corpus.traceable_canon import extract_canon
class Canon(unittest.TestCase):
 def parse(self,body):return extract_canon(('<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>'+body+'</body></text></TEI>').encode())
 def test_unicode(self):
  n,e=self.parse('<p>عربي עץ</p>');self.assertEqual(n[0]['inclusive_text'],'عربي עץ')
 def test_attribute_angle(self):
  n,e=self.parse('<p n="a>b">x</p>');self.assertEqual(n[0]['attrs']['n'],'a>b');self.assertEqual(n[0]['inclusive_text'],'x')
 def test_books(self):
  n,e=self.parse('<div type="book"><div><p>x</p></div></div><div type="book"><p>y</p></div>');pp=[r for r in n if r['tag']=='p'];self.assertTrue(pp[0]['book_path'].endswith('div[1]'));self.assertTrue(pp[1]['book_path'].endswith('div[2]'))
 def test_tails(self):
  n,e=self.parse('<p> a<lb/> b<add>c</add> d </p>');self.assertEqual(n[0]['inclusive_text'],' a bc d ');self.assertEqual(''.join(x['text'] for x in e),' a bc d ')
 def test_entities(self):
  n,e=self.parse('<p>&lt;x&gt;&amp;&#x5D0;</p>');self.assertEqual(n[0]['inclusive_text'],'<x>&א')
 def test_choice(self):
  n,e=self.parse('<p>a<choice><sic>b</sic><corr cert="medium">c</corr></choice>d</p>');self.assertEqual(n[0]['inclusive_text'],'abcd');self.assertFalse(n[0]['model_reading']);self.assertEqual(len(n[0]['annotation_ids']),3);self.assertEqual(len([x for x in e if x['text']=='b'][0]['annotation_ids']),2)
 def test_brackets(self):
  n,e=self.parse('<p>[x]] &lt;y&gt;</p>');self.assertEqual(n[0]['inclusive_text'],'[x]] <y>')
 def test_cdata(self):
  n,e=self.parse('<p><![CDATA[<x>&]]></p>');self.assertEqual(n[0]['inclusive_text'],'<x>&')
 def test_empty(self):
  n,e=self.parse('<p/><lb n="1"/>');self.assertEqual(n[0]['inclusive_text'],'');self.assertEqual(len(e),0)
 def test_dtd(self):
  with self.assertRaises(ValueError):extract_canon(b'<!DOCTYPE TEI [<!ENTITY x "x">]><TEI/>')
if __name__=='__main__':unittest.main()
