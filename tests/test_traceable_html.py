import unittest,hashlib
from src.corpus.traceable_html import extract_html
class TraceableHTMLTests(unittest.TestCase):
 def test_page_and_inline(self):
  raw=b'<html><body><p>ab<span class="pagenum"><a id="p1">[1]</a></span><i>cd</i><br>ef</p></body></html>';r,e=extract_html(raw);self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'abcd\nef');self.assertEqual(next(x['text'] for x in r if x['tag']=='span'),'[1]');self.assertEqual(''.join(x['text'] for x in e if x['suppressed_page_navigation']),'[1]')
 def test_entities_and_offsets(self):
  raw='<html><body><p>é\r\n&amp; &#x5d0; &nbsp;</p></body></html>'.encode();r,e=extract_html(raw);self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'é\r\n& א \xa0')
  for x in r+e:self.assertEqual(hashlib.sha256(raw[x['byte_start']:x['byte_end']]).hexdigest(),x['raw_sha256'])
 def test_footnotes_preserved(self):
  r,e=extract_html(b'<html><body><p>x<sup>2</sup><span class="footnote">note</span>y</p></body></html>');self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'x2notey')
 def test_hidden_script_no_execute(self):
  r,e=extract_html(b'<html><body><p>x<script>bad()</script>y</p></body></html>');self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'xy');self.assertTrue(any(x['suppressed_script_style'] for x in e))
 def test_roles(self):
  r,e=extract_html(b'<html><body><div class="tnote"><p>editor</p></div><div id="pg-footer"><p>license</p></div></body></html>');self.assertEqual([x['role'] for x in r if x['tag']=='p'],['transcriber_note','gutenberg_footer'])
 def test_images_not_fetched(self):
  r,e=extract_html(b'<html><body><p>text<img src="remote.png" alt="description">tail</p></body></html>');self.assertEqual(next(x['attrs']['src'] for x in r if x['tag']=='img'),'remote.png');self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'texttail')
 def test_malformed(self):
  for raw in [b'<html><body><p>x</body></html>',b'<html><body><span/></body></html>']:
   with self.assertRaises(ValueError):extract_html(raw)
 def test_void_and_heading(self):
  r,e=extract_html(b'<html><body><h2>A<br/>B</h2><hr></body></html>');self.assertEqual(next(x['text'] for x in r if x['tag']=='h2'),'A\nB')
