import unittest
from src.corpus.structured_tei import parse
from src.corpus.casebooks_readings import extract,topology,lexical
class CasebookReadingTests(unittest.TestCase):
 def go(self,s,header=''):
  raw=('<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader>'+header+'</teiHeader><text><body><div>'+s+'</div></body></text></TEI>').encode();root,_=parse(raw);return extract(root)
 def test_phrase_translation_and_tail(self):
  x=self.go('<p>first <foreign xml:id="o">latin</foreign><seg xml:id="t" decls="#translation">English words</seg><link type="is-translation-of" target="#o #t"/> last</p>','<ab xml:id="translation"/>');self.assertTrue(x['roles']['pass']);self.assertEqual(x['runs'][0]['pairs'],[['latin','latin']]);self.assertNotIn('English',''.join(b['original'] for b in x['blocks']))
 def test_regularization_gloss_not_selected(self):
  x=self.go('<p>a <choice><orig>abbr</orig><reg>expanded</reg><reg type="gloss">translation</reg></choice> b</p>');self.assertEqual(x['runs'][0]['pairs'],[['abbr','expanded']])
 def test_gloss_only_retains_original(self):
  x=self.go('<p>a <choice><orig>latin</orig><reg type="gloss">English</reg></choice> b</p>');self.assertEqual(x['runs'][0]['pairs'],[['latin','latin']])
 def test_multiword_replacement_barrier(self):
  x=self.go('<p>a good <choice><orig>x</orig><reg>two words</reg></choice> fine z</p>');self.assertEqual(x['runs'],[]);self.assertEqual(x['choices'][0]['reason'],'changed_whitespace_topology')
 def test_edges_always_trimmed(self):
  for s in ['one','one two']:
   self.assertEqual(self.go('<p>'+s+'</p>')['runs'],[])
  self.assertEqual(self.go('<p>a b c d</p>')['runs'][0]['pairs'],[['b','b'],['c','c']])
 def test_excluded_token_breaks_run(self):
  x=self.go('<p>a b 123 c d</p>');self.assertEqual([r['pairs'] for r in x['runs']],[[['b','b']],[['c','c']]])
 def test_uncertainty_and_line_barriers(self):
  x=self.go('<p>a b c<gap/>d e f<lb/>g h i</p>');self.assertEqual([r['pairs'] for r in x['runs']],[[['b','b']],[['e','e']],[['h','h']]])
 def test_corrections_not_silently_applied(self):
  x=self.go('<p>a b <choice><sic>wrong</sic><corr>right</corr></choice> c d</p>');self.assertFalse(x['choices'][0]['accepted']);self.assertEqual(x['runs'],[])
 def test_glyph_preserved_and_private_use_allowed(self):
  x=self.go('<p>a <g ref="#g">\ue001</g> b</p>','<charDecl><glyph xml:id="g"/></charDecl>');self.assertEqual(x['runs'][0]['pairs'],[['\ue001','\ue001']]);self.assertTrue(lexical('a\u0304'));self.assertFalse(lexical('a!'))
 def test_role_conflict_fails_case(self):
  x=self.go('<div xml:id="o"><seg xml:id="t" decls="#translation">bad</seg></div><link type="is-translation-of" target="#o #t"/>','<ab xml:id="translation"/>');self.assertFalse(x['roles']['pass']);self.assertEqual(x['events'],[])
 def test_certainty_and_nested_choice_barriers(self):
  self.assertEqual(self.go('<p>a b <hi cert="high">c</hi> d e</p>')['runs'],[])
  x=self.go('<p>a <choice><orig><choice><orig>x</orig><reg>y</reg></choice></orig><reg>z</reg></choice> b</p>');self.assertFalse(x['choices'][0]['accepted'])
 def test_topology_preserves_edge_whitespace(self):
  self.assertNotEqual(topology('a'),topology(' a'));self.assertEqual(topology('a\tb'),topology('abc  def'))
if __name__=='__main__':unittest.main()
