import unittest
from src.corpus.alto_markup import extract
from src.corpus.literal_export_inventory import audit,character_fact
class TestLiteralExport(unittest.TestCase):
 def runxml(self,xml):
  raw=xml.encode('utf-8');return audit(extract(raw),raw)
 def single(self,text):return self.runxml('<alto><TextLine ID="L"><String CONTENT="'+text+'"/></TextLine></alto>')
 def test_allowed_letters_and_ligature(self):
  z=self.single('אב ﭏ');self.assertEqual(z['eligible_lines'],1);self.assertEqual(z['candidate_lines'],0);self.assertEqual(z['decoded_codepoints'],4)
 def test_punctuation_is_candidate_not_repair(self):
  z=self.single('אב:');self.assertEqual(z['candidate_lines'],1);self.assertFalse(z['rows'][0]['eligibility']['eligible']);self.assertEqual(z['rows'][0]['strings'][0]['decoded_codepoints'],[1488,1489,58])
 def test_editorial_delimiters_excluded(self):
  for value in ('[אב]','&lt;אב&gt;','אב[]:'):self.assertEqual(self.single(value)['candidate_lines'],0)
 def test_no_letter_no_candidate(self):
  for value in ('',':',' '):self.assertEqual(self.single(value)['candidate_lines'],0)
 def test_latin_remains_unknown(self):
  z=self.single('אבz:');self.assertEqual(z['candidate_lines'],0);self.assertEqual(z['rows'][0]['outside_codepoints'],[58,122])
 def test_separators_not_folded(self):
  z=self.single('א&#xA0;ב');self.assertEqual(z['candidate_lines'],1);self.assertEqual(z['rows'][0]['strings'][0]['decoded_codepoints'],[1488,160,1489])
 def test_marks_not_folded(self):
  z=self.single('א&#x5B0;');self.assertEqual(z['candidate_lines'],0);self.assertEqual(next(row['category'] for row in z['inventory'] if row['codepoint']==0x5b0),'Mn')
 def test_multi_string_kept_separate(self):
  z=self.runxml('<alto><TextLine><String CONTENT="א:"/><String CONTENT="ב"/></TextLine></alto>');self.assertEqual(z['strings'],2);self.assertEqual(z['candidate_lines'],0);self.assertEqual(z['rows'][0]['eligibility']['reasons'],['requires_exactly_one_String'])
 def test_entity_spans_and_repeated_counts(self):
  z=self.single('א&#58;&#58;');self.assertEqual(z['inventory'][0]['count'],2);self.assertEqual(z['rows'][0]['strings'][0]['raw_content_utf8'],'א&#58;&#58;');self.assertEqual([x['decoded_position'] for x in z['outside_occurrences']],[1,2])
 def test_unicode_scalar_rejection(self):
  for n in (-1,0x110000,0xd800,True,'58'):
   with self.assertRaises(ValueError):character_fact(n)
 def test_literal_mismatch_rejected(self):
  raw=b'<alto><TextLine><String CONTENT="a"/></TextLine></alto>';lines=extract(raw);lines[0]['strings'][0]['raw_content_utf8']='b'
  with self.assertRaises(ValueError):audit(lines,raw)
 def test_span_order_and_bounds(self):
  raw=b'<alto><TextLine><String CONTENT="a"/></TextLine></alto>'
  for key,val in [('line_index',2),('content_byte_end',999)]:
   lines=extract(raw)
   if key=='line_index':lines[0][key]=val
   else:lines[0]['strings'][0][key]=val
   with self.assertRaises(ValueError):audit(lines,raw)
 def test_no_mutation(self):
  import copy
  raw='<alto><TextLine><String CONTENT="א:"/></TextLine></alto>'.encode();lines=extract(raw);before=copy.deepcopy(lines);audit(lines,raw);self.assertEqual(lines,before)
if __name__=='__main__':unittest.main()

