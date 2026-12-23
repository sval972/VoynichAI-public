import unittest
from src.corpus.control_views import normalize,segment,transform_verse,select_blocks,ROLES
class ControlViewsTest(unittest.TestCase):
 def test_final_forms(self):self.assertEqual(normalize('\u05da\u05dd\u05df\u05e3\u05e5','Hebrew'),{'HE_FINAL':'\u05da\u05dd\u05df\u05e3\u05e5','HE_FOLDED':'\u05db\u05de\u05e0\u05e4\u05e6'})
 def test_pointing_slashes(self):self.assertEqual(normalize('\u05d1\u05b0/\u05e8\u05b5\u05d0','Hebrew')['HE_FINAL'],'\u05d1\u05e8\u05d0')
 def test_hebrew_foreign(self):
  with self.assertRaises(ValueError):normalize('abc','Hebrew')
 def test_arabic_marks(self):self.assertEqual(normalize('\u0671\u064e\u0644\u0640\u0644\u0651\u0647','Arabic')['AR_LETTERS'],'\u0671\u0644\u0644\u0647')
 def test_arabic_distinct(self):self.assertEqual(normalize('\u0627\u0623\u0625\u0622\u0671','Arabic')['AR_LETTERS'],'\u0627\u0623\u0625\u0622\u0671')
 def test_ligatures(self):self.assertEqual(normalize('C\u00c6lum\u0152','Latin'),{'LA_LITERAL':'c\u00e6lum\u0153','LA_EXPANDED':'caelumoe','LA_ABJAD':'clm'})
 def test_no_silent_merges(self):self.assertEqual(normalize('IJUVY\u00c1','Latin')['LA_ABJAD'],'jvy\u00e1')
 def test_apostrophes(self):
  text="'Jacob\u2019s' a--b dogs' don't";spans=segment(text,'English');self.assertEqual(''.join(s['surface'] for s in spans),text);self.assertEqual([normalize(s['surface'],'English')['EN_LETTERS'] for s in spans if s['kind']=='word'],['jacobs','a','b','dogs','dont'])
 def test_foreign_and_combining_fail(self):
  for text in ['a\u05d0','e\u0301']:
   with self.assertRaises(ValueError):segment(text,'English')
 def test_zero(self):self.assertEqual(normalize('aeiou','English')['EN_ABJAD'],'');self.assertEqual(normalize('\u064e','Arabic')['AR_LETTERS'],'')
 def test_empty_segments(self):self.assertEqual(segment('','Latin'),[])
 def test_mixed_verse(self):
  row={'candidate':'Hebrew','book':'GEN','id':'Gen.31.47','base_words':[{'source_word_id':str(i),'morphology_language':x,'form':'\u05d0'} for i,x in enumerate(['H','A'])]};result=transform_verse(row);self.assertEqual(result['mixed_flag_ids'],['1']);self.assertTrue(all(not t['eligible'] for t in result['tokens']));row['base_words'][1]['morphology_language']='unknown'
  with self.assertRaises(ValueError):transform_verse(row)
 def test_budgets(self):
  rows=[{'tokens':[{'token_id':str(i),'eligible':True,'outputs':{'x':'w' if i else ''}} for i in range(5001)]}];fit=select_blocks(rows,'x','fit');self.assertTrue(fit['pass_gate']);self.assertEqual(fit['blocks'][0]['token_ids'],[str(i) for i in range(1,5001)]);cal=select_blocks(rows,'x','calibration');self.assertEqual(len(cal['blocks']),4);self.assertEqual(cal['blocks'][-1]['token_ids'][-1],'2000');rows[0]['tokens'].pop();self.assertFalse(select_blocks(rows,'x','fit')['pass_gate'])
 def test_roles(self):self.assertEqual(ROLES,{'GEN':'fit','EXO':'fit','LEV':'calibration','NUM':'evaluation','DEU':'evaluation'})
if __name__=='__main__':unittest.main()
