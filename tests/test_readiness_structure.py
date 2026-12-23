import unittest
from src.corpus.readiness_structure import html_headings,openiti_structure,exact_span
class ReadinessStructureTests(unittest.TestCase):
 def test_heading_markup_and_entities(self):
  text='é\n<h2 id="a">First <i>bold</i> &amp; last</h2>\n<p>body</p><h3>Next</h3>';r=html_headings(text);self.assertEqual([x['label'] for x in r],['First bold & last','Next']);self.assertEqual(r[0]['attrs'],{'id':'a'});s=exact_span(text,r[0]['char_start'],r[0]['char_end']);self.assertEqual(text.encode()[s['byte_start']:s['byte_end']].decode(),s['text']);self.assertTrue(s['text'].endswith('</h2>'))
 def test_no_heading(self):self.assertEqual(html_headings('<p>text</p>'),[])
 def test_unclosed(self):
  with self.assertRaises(ValueError):html_headings('<h2>text')
 def test_nested(self):
  with self.assertRaises(ValueError):html_headings('<h2><h3>x</h3></h2>')
 def test_openiti(self):
  s='######OpenITI#\n#META# x\n#META#Header#End#\n# أول\n~~ثان\n### || title\n# last';r=openiti_structure(s);self.assertEqual([x['kind'] for x in r],['paragraph','heading','paragraph']);self.assertEqual(r[1]['level'],2);self.assertEqual(s[r[0]['char_start']:r[0]['char_end']],'# أول\n~~ثان\n')
 def test_missing_header(self):
  with self.assertRaises(ValueError):openiti_structure('# text')
 def test_span_guard(self):
  with self.assertRaises(ValueError):exact_span('abc',0,5)

 def test_crlf_raw_offsets(self):
  s="é\r\n<h2>Hi</h2 >\r\n";r=html_headings(s)[0];a=exact_span(s,r["char_start"],r["char_end"]);self.assertEqual(s.encode()[a["byte_start"]:a["byte_end"]],b"<h2>Hi</h2 >")
