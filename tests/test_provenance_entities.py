import unittest
from src.corpus.structured_tei import parse
class EntityDeclarationTests(unittest.TestCase):
 def test_duplicate_general_entity_uses_first_and_is_reported_once(self):
  raw=b'<!DOCTYPE TEI [<!ENTITY % entities SYSTEM "entities.dtd">%entities;]><TEI>&x;</TEI>'
  root,meta=parse(raw,{'entities.dtd':b'<!ENTITY x "a"><!ENTITY x "b">'})
  self.assertEqual(root.text(),'a');self.assertEqual([(x['name'],x['parameter']) for x in meta['entity_declarations']],[('entities',True),('x',False)])
if __name__=='__main__':unittest.main()
