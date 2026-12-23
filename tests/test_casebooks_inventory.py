import unittest
from src.corpus.casebooks_inventory import inventory,folio_group
class CasebookInventoryTests(unittest.TestCase):
 def wrap(self,body,header=''):
  return ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader>'+header+'</teiHeader><text><body>'+body+'</body></text></TEI>').encode()
 def test_recto_verso_and_disambiguator(self):
  a=folio_group([{'n':'234'}],[{'from':'0001Ar','to':'0001Ar'}]);b=folio_group([{'n':'234'}],[{'from':'0001Av','to':'0001Av'}]);self.assertEqual(a['key'],b['key']);self.assertNotEqual(a['key'],folio_group([{'n':'234'}],[{'from':'0001r','to':'0001r'}])['key'])
 def test_ambiguous_locations(self):
  for ids,loc in [([],[]),([{'n':'1'},{'n':'2'}],[{'from':'0001r','to':'0001r'}]),([{'n':'1'}],[{'from':'0001r','to':'0002r'}]),([{'n':'1'}],[{'from':'1r','to':'1r'}])]:self.assertIsNone(folio_group(ids,loc)['key'])
 def test_translation_separation(self):
  r=inventory(self.wrap('<div xml:id="o"><choice><orig>x</orig><reg>yz</reg></choice></div><div xml:id="t" decls="#translation"><gap/></div><link type="is-translation-of" target="#o #t"/>','<ab xml:id="translation"/>'),b'');self.assertEqual(r['translation_issues'],[]);self.assertTrue(r['divisions'][1]['translation']);self.assertFalse(r['choices'][0]['in_translation']);self.assertEqual(r['interventions']['gap'],{'all_body':1,'outside_translation':0})
 def test_invalid_link_retained(self):
  r=inventory(self.wrap('<div xml:id="a"/><link type="is-translation-of" target="#a #missing"/>'),b'');self.assertFalse(r['translation_links'][0]['valid']);self.assertTrue(r['translation_issues'])
 def test_contradictory_link(self):
  r=inventory(self.wrap('<div xml:id="a" decls="#translation"/><div xml:id="b"/><link type="is-translation-of" target="#a #b"/>','<ab xml:id="translation"/>'),b'');self.assertTrue(any('contradictory' in x for x in r['translation_issues']))
 def test_choice_families_and_glyph_ref(self):
  r=inventory(self.wrap('<div><choice><orig><g ref="#c">X</g></orig><reg type="gloss">Y</reg></choice><choice><sic>A</sic><corr>B</corr></choice></div>','<charDecl><glyph xml:id="c"/></charDecl>'),b'');self.assertEqual(len(r['choices']),2);self.assertTrue(r['glyphs'][0]['reference_resolves']);self.assertFalse(r['reading_extracted'])
 def test_markup_entity_is_structure_not_byte_span(self):
  raw=b'<!DOCTYPE TEI [<!ENTITY % entities SYSTEM "../schema/entities.dtd">%entities;]><TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div>&x;</div></body></text></TEI>'
  r=inventory(raw,b'<!ENTITY x "<choice><orig>a</orig><reg>b</reg></choice>">');self.assertEqual(len(r['choices']),1);self.assertNotIn('byte_start',r['choices'][0])
 def test_no_unknown_external_fetch(self):
  with self.assertRaises(ValueError):inventory(b'<!DOCTYPE TEI SYSTEM "bad"><TEI/>',b'')
if __name__=='__main__':unittest.main()
