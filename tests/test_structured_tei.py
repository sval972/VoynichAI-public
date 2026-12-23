import unittest
from src.corpus.structured_tei import parse,inventory,TEI,MENOTA

def doc(body):return ('<TEI xmlns="'+TEI+'" xmlns:me="'+MENOTA+'"><teiHeader/><text><body>'+body+'</body></text></TEI>').encode()
def w(a='ab',b='ab',attrs=''):return '<w'+attrs+'><me:facs>'+a+'</me:facs><me:dipl>'+b+'</me:dipl></w>'
class StructuredTEITests(unittest.TestCase):
 def test_source_spans_mixed_content(self):
  raw=doc('<pb ed="ms" n="1r"/><lb ed="ms" n="1"/>'+w('a<am>x</am>b','a<ex>nn</ex>b'))
  root,meta,words,events=inventory(raw);r=words[0]
  self.assertEqual(raw[r['byte_start']:r['byte_end']].decode(),w('a<am>x</am>b','a<ex>nn</ex>b'))
  self.assertEqual(r['variants']['facs'][0]['text'],'axb');self.assertEqual(r['variants']['dipl'][0]['text'],'annb');self.assertEqual(r['flags'],[])
 def test_page_reset_and_missing_anchor(self):
  _,_,words,_=inventory(doc('<pb ed="ms" n="1"/><lb ed="ms" n="2"/>'+w()+'<pb ed="ms" n="2"/>'+w()))
  self.assertEqual(words[1]['physical_start']['line'],None);self.assertIn('missing_physical_anchor',words[1]['flags'])
 def test_editorial_not_physical(self):
  _,_,words,events=inventory(doc('<pb ed="edition" n="1"/><lb ed="edition" n="2"/>'+w()))
  self.assertEqual(words[0]['physical_start'],{'page':None,'column':None,'line':None});self.assertFalse(any(e['applied_to_physical_state'] for e in events))
 def test_intervention_and_unknown_retained(self):
  raw=doc('<add>'+w('a<mystery>z</mystery>','a b')+'</add>');_,_,words,_=inventory(raw);r=words[0]
  self.assertIn('intervention_add',r['flags']);self.assertIn('unsupported_word_markup',r['flags']);self.assertIn('whitespace_dipl',r['flags']);self.assertEqual(r['variants']['facs'][0]['text'],'az')
 def test_duplicate_id_and_missing_alternative(self):
  with self.assertRaises(ValueError):parse(doc(w(attrs=' xml:id="x"')+w(attrs=' xml:id="x"')))
  _,_,words,_=inventory(doc('<w><me:facs>a</me:facs></w>'));self.assertIn('dipl_alternative_count_0',words[0]['flags'])
 def test_internal_physical_line_original_only(self):
  _,_,words,events=inventory(doc('<pb ed="ms" n="1"/><lb ed="ms" n="1"/>'+w('a<lb ed="ms" n="2"/>b','a<lb ed="ms" n="9"/>b')+w()))
  self.assertIn('internal_milestone',words[0]['flags']);self.assertEqual(words[1]['physical_start']['line'],'2')
 def test_offline_entity_whitelist(self):
  raw=b'<!DOCTYPE TEI [<!ENTITY % ext SYSTEM "urn:local">%ext;]>'+doc(w('&foo;','b'))
  _,meta,words,_=inventory(raw,{'urn:local':b'<!ENTITY foo "&#x00E1;">'})
  self.assertEqual(words[0]['variants']['facs'][0]['text'],'\u00e1');self.assertEqual(words[0]['named_entity_references'],{'foo':1})
  with self.assertRaises(ValueError):parse(raw,{})
  with self.assertRaises(ValueError):parse(raw,{'urn:local':b'<!ENTITY % bad SYSTEM "https://example.invalid/x">%bad;'})
 def test_empty_replacement_and_selfclose_offsets(self):
  raw=doc(w('','\ufffd'));_,_,words,events=inventory(raw);self.assertIn('empty_facs',words[0]['flags']);self.assertIn('replacement_character_dipl',words[0]['flags'])
  root,meta=parse(doc('<gap reason="a > b"/>'));gap=next(x for x in root.elements() if x.tag.endswith('|gap'));self.assertEqual(doc('<gap reason="a > b"/>')[gap.start:gap.end],b'<gap reason="a > b"/>')

 def test_external_dtd_comments_are_not_corpus_comments(self):
  raw=b'<!DOCTYPE TEI [<!ENTITY % ext SYSTEM "urn:local">%ext;]>'+doc('<!--Corpus comment-->'+w('&foo;','b'))
  root,meta=parse(raw,{'urn:local':b'<!--Entity documentation--><!ENTITY foo "a">'})
  self.assertEqual(meta['comments'],[{'byte_start':raw.index(b'<!--Corpus comment-->'),'text':'Corpus comment'}])
