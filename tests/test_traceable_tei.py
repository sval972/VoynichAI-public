import unittest,html
from src.corpus.traceable_tei import extract_tei,digest
class TraceableTEITests(unittest.TestCase):
 def parse(self,s):return extract_tei(s.encode('utf-8'))
 def test_nested_notes_tails_additions(self):
  records,events=self.parse('<TEI><text><body><div subtype="book" n="2"><div subtype="chapter" n="1"><p>ab<note>x<hi>y</hi><note>z</note>q</note>c<add>d</add>e<foreign xml:lang="grc">f</foreign></p></div></div></body></text></TEI>');p=next(r for r in records if r['tag']=='p');self.assertEqual(p['text'],'abcdef');self.assertEqual((p['book'],p['chapter']),('2','1'));self.assertEqual([r['text'] for r in records if r['tag']=='note'],['xyzq','z']);self.assertEqual(''.join(e['text'] for e in events),'abxyzqcdef')
 def test_entities_and_raw_spans(self):
  s='<TEI><body><p>é\r\nA&amp;B&#x5d0;<add x="a&gt;b">c</add><pb n="1"/>Z</p></body></TEI>';raw=s.encode();records,events=extract_tei(raw);self.assertEqual(next(r['text'] for r in records if r['tag']=='p'),'é\nA&BאcZ')
  for r in records+events:self.assertEqual(digest(raw[r['byte_start']:r['byte_end']]),r['raw_sha256'])
  for e in events:self.assertEqual(html.unescape(raw[e['byte_start']:e['byte_end']].decode()).replace('\r\n','\n').replace('\r','\n'),e['text'])
 def test_comments_cdata(self):
  raw=b'<TEI><body><p>a<!--x-->b<![CDATA[c<d]]>e<?pi x?>f</p></body></TEI>';r,e=extract_tei(raw);self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'abc<def');self.assertEqual([raw[x['byte_start']:x['byte_end']].decode() for x in e],['a','b','c<d','e','f'])
 def test_whitespace_no_inserted_spaces(self):
  r,e=self.parse('<TEI><body><p>maxim\n<add>i</add> tails</p></body></TEI>');self.assertEqual(next(x['text'] for x in r if x['tag']=='p'),'maxim\ni tails')
 def test_outside_paragraph_coverage(self):
  r,e=self.parse('<TEI><body>outside<head>title</head><p>inside</p><l>verse</l></body></TEI>');self.assertEqual(''.join(x['text'] for x in e),'outsidetitleinsideverse');self.assertEqual([x['role'] for x in e],['other','head','paragraph','other'])
 def test_forbidden_dtd(self):
  with self.assertRaises(ValueError):self.parse('<!DOCTYPE TEI [<!ENTITY x "bad">]><TEI><body>&x;</body></TEI>')
 def test_malformed(self):
  with self.assertRaises(Exception):self.parse('<TEI><body><p>x</body></TEI>')
 def test_duplicate_labels_preserved(self):
  r,e=self.parse('<TEI><body><div subtype="book" n="1"><p>x</p></div><div subtype="book" n="1"><p>y</p></div></body></TEI>');d=[x for x in r if x['tag']=='div'];self.assertEqual([x['book'] for x in d],['1','1']);self.assertNotEqual(d[0]['id'],d[1]['id'])
