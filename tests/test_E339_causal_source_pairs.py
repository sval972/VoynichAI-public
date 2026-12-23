import unittest,copy
from src.corpus.causal_source_pairs import adjacent_source_pairs
def example(delimiter=' ',left='a',right='b'):
 return dict(language='LA',usage='fit',view='LA_E086_ASCII26',group='3',paragraph_id='p',paragraph_text_sha256='f'*64,spans=[dict(kind='word',span_index=0,start=0,end=len(left),surface=left.upper(),target=left,eligible=True,hyphen_adjacent=False,token_id='LA|p|0'),dict(kind='delimiter',span_index=1,start=len(left),end=len(left)+len(delimiter),surface=delimiter),dict(kind='word',span_index=2,start=len(left)+len(delimiter),end=len(left)+len(delimiter)+len(right),surface=right.upper(),target=right,eligible=True,hyphen_adjacent=False,token_id='LA|p|2')])
class SourcePairTests(unittest.TestCase):
 def test_original_whitespace_pair(self):r=adjacent_source_pairs(example(),'LA')[0];self.assertEqual((r['previous'],r['target']),('a','b'));self.assertEqual(r['previous_surface'],'A');self.assertEqual(r['previous_token_id'],'LA|p|0')
 def test_all_whitespace_delimiters(self):
  for gap in (' ','  ','\n','\t','\r\n'):self.assertEqual(len(adjacent_source_pairs(example(gap),'LA')),1)
 def test_punctuation_breaks(self):
  for gap in (', ','. ','; ',' - ',''):self.assertEqual(adjacent_source_pairs(example(gap),'LA'),[])
 def test_ineligible_break(self):
  for i in (0,2):r=example();r['spans'][i]['eligible']=False;self.assertEqual(adjacent_source_pairs(r,'LA'),[])
 def test_hyphen_adjacent_break(self):
  for i in (0,2):r=example();r['spans'][i]['hyphen_adjacent']=True;self.assertEqual(adjacent_source_pairs(r,'LA'),[])
 def test_paragraph_no_crossing(self):r=example();r['spans']=r['spans'][:2];self.assertEqual(adjacent_source_pairs(r,'LA'),[])
 def test_index_and_offset_gaps_rejected(self):
  r=example();r['spans'][2]['span_index']+=1
  with self.assertRaises(ValueError):adjacent_source_pairs(r,'LA')
  r=example();r['spans'][2]['start']+=1
  with self.assertRaises(ValueError):adjacent_source_pairs(r,'LA')
 def test_reserved_roles_rejected(self):
  for role in ('evaluation','calibration','documentary'):
   r=example();r['usage']=role
   with self.assertRaises(ValueError):adjacent_source_pairs(r,'LA')
 def test_no_canonical23_conversion(self):r=adjacent_source_pairs(example(left='w',right='jk'),'LA')[0];self.assertEqual((r['previous'],r['target']),('w','jk'))
 def test_invalid_alphabet_and_input_retention(self):
  r=example(left='é')
  with self.assertRaises(ValueError):adjacent_source_pairs(r,'LA')
  r=example();old=copy.deepcopy(r);adjacent_source_pairs(r,'LA');self.assertEqual(old,r)
