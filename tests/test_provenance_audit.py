import unittest
from src.corpus.provenance_audit import cleaning_stages,edits,text_inventory,case_inventory
class ProvenanceTests(unittest.TestCase):
 def test_order_and_calendar_digits(self):
  rows=cleaning_stages('1  <2 JAN.> A?\n2  [B].\n');self.assertEqual(rows[-1][1],' < jan> a b\n');self.assertEqual(len(rows),9)
 def test_preserve_private_and_marks(self):
  s='1  A\ue001\u0301\n';self.assertIn('\ue001\u0301',cleaning_stages(s)[-1][1]);self.assertEqual(text_inventory(s)['private_use_occurrences'],1)
 def test_rare_not_silently_applied(self):
  with self.assertRaises(ValueError):cleaning_stages('a'*20000+'z')
 def test_reject_comments_and_cr(self):
  for s in ['abc#x','a\r\nb']:
   with self.assertRaises(AssertionError):cleaning_stages(s)
 def test_offsets_cover_changes(self):
  a='abcXYZdef';b='abcQdef!';rs=edits(a,b);self.assertEqual([r['operation'] for r in rs],['replace','insert']);self.assertEqual(rs[0]['source_start'],3);self.assertEqual(rs[0]['target_end'],4)
 def test_inventory_separates_translation_and_choices(self):
  raw=b'<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div decls="#original"><p>a<choice><orig>x</orig><reg>yz</reg></choice><gap reason="damage"/></p></div><div decls="#translation"><p>translation</p></div><link type="is-translation-of"/></body></text></TEI>'
  r=case_inventory(raw,b'');self.assertEqual(len(r['choices']),1);self.assertEqual(len(r['body_divisions']),2);self.assertEqual(r['body_interventions']['gap'],1);self.assertTrue(r['body_text_is_not_clean_reading'])
 def test_unapproved_external_refused(self):
  with self.assertRaises(ValueError):case_inventory(b'<!DOCTYPE TEI SYSTEM "https://bad.example/dtd"><TEI/>',b'')
if __name__=='__main__':unittest.main()
