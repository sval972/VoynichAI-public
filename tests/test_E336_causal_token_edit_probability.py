import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.causal_token_edit_probability import CausalTokenEditModel as Edit,EndingContextModel as Ending,minimum_alignment,conditional_word_mixture as mixture,EditAnalysisLimit
PAIRS=(('',''),('a','a'),('ab','ba'),('ba','b'),('aa','aba'),('b','abb'))
WORDS=tuple(''.join(x) for n in range(5) for x in product('ab',repeat=n))
class CausalEditTests(unittest.TestCase):
 def setUp(self):self.edit=Edit('ab').fit(PAIRS);self.ending=Ending('ab').fit(PAIRS)
 def test_copy_alignment(self):r=minimum_alignment('ab','ab','ab');self.assertEqual(r['distance'],0);self.assertEqual([e['action'] for e in r['path']],['COPY','COPY','STOP'])
 def test_empty_alignment(self):self.assertEqual(minimum_alignment('','','ab')['path'][0]['action'],'STOP')
 def test_alignment_tie(self):r=minimum_alignment('ab','ba','ab');self.assertEqual(r['distance'],2);self.assertEqual(r['optimal_alignment_count'],3);self.assertEqual([e['action'] for e in r['path']],['DELETE','COPY','INSERT','STOP'])
 def test_copy_substitute_collision(self):p=self.edit.word_probability('a','a');literal=self.edit.action_probability('INTERIOR','COPY')*self.edit.action_probability('END','STOP');self.assertGreater(p,literal)
 def test_emptyword_early_and_final_stop(self):q=self.edit.action_probability('INTERIOR','STOP')+self.edit.action_probability('INTERIOR','DELETE')*self.edit.action_probability('END','STOP');self.assertEqual(self.edit.word_probability('a',''),q)
 def test_insert_empty_input(self):q=self.edit.action_probability('END','INSERT')*self.edit.emission_probability('INSERT','a');self.assertEqual(self.edit.word_probability('','aaa'),q**3*self.edit.action_probability('END','STOP'))
 def test_inputs_unchanged(self):pairs=[list(p) for p in PAIRS];Edit('ab').fit(pairs);self.assertEqual(pairs,[list(p) for p in PAIRS])
 def test_fit_once(self):
  with self.assertRaises(ValueError):self.edit.fit(PAIRS)
 def test_invalid_parameters(self):
  for x in (0,True,.5,-1):
   with self.assertRaises(ValueError):Edit('ab',action_alpha=x)
   with self.assertRaises(ValueError):Edit('ab',emission_alpha=x)
 def test_invalid_alphabet(self):
  for x in ('','aa','aB','aé'):
   with self.assertRaises(ValueError):Edit(x)
 def test_invalid_words(self):
  for x in (None,'A','a b','c','a'*4097):
   with self.assertRaises(ValueError):self.edit.word_probability('a',x)
   with self.assertRaises(ValueError):self.edit.word_probability(x,'a')
 def test_invalid_fitting_pairs(self):
  for records in ((),None,['ab'],[('a',)],[(None,'a')]):
   with self.assertRaises(ValueError):Edit('ab').fit(records)
 def test_action_rows(self):self.assertEqual(sum((self.edit.action_probability('INTERIOR',a) for a in ('COPY','DELETE','SUBSTITUTE','INSERT','STOP')),F()),1);self.assertEqual(sum((self.edit.action_probability('END',a) for a in ('INSERT','STOP')),F()),1)
 def test_emission_rows(self):
  for a in ('INSERT','SUBSTITUTE'):self.assertEqual(sum((self.edit.emission_probability(a,c) for c in 'ab'),F()),1)
 def test_effective_emission_rows(self):
  for r in self.edit.next_emission_rows('aba'):self.assertEqual(r['stop']+sum(r['emissions'].values(),F()),1);self.assertGreaterEqual(r['stop'],self.edit.stop_lower_bound())
 def test_empty_prefix(self):self.assertEqual(self.edit.prefix_probability('aba',''),1)
 def test_empty_target_positive(self):self.assertGreater(self.edit.word_probability('aba',''),0)
 def test_prefix_word_bridge(self):states=self.edit.prefix_state_masses('ab','ba');rows=self.edit.next_emission_rows('ab');self.assertEqual(sum((p*rows[i]['stop'] for i,p in states.items()),F()),self.edit.word_probability('ab','ba'))
 def test_word_survival_identity(self):self.assertEqual(sum((self.edit.word_probability('aba',w) for w in WORDS if len(w)<4),F())+sum((self.edit.prefix_probability('aba',w) for w in WORDS if len(w)==4),F()),1)
 def test_underflow(self):q=self.edit.word_probability('','a'*2000);self.assertGreater(q,0);self.assertEqual(float(q),0.0)
 def test_typed_word_limit(self):
  with self.assertRaises(EditAnalysisLimit):self.edit.word_probability('ab','ab',max_cells=1)
 def test_typed_prefix_limit(self):
  with self.assertRaises(EditAnalysisLimit):self.edit.prefix_probability('ab','ab',max_cells=1)
 def test_invalid_limits(self):
  for n in (True,0,1.0):
   with self.assertRaises(ValueError):self.edit.word_probability('a','b',max_cells=n)
 def test_empty_previous_ending_raw(self):
  for w in WORDS:self.assertEqual(self.ending.word_probability('',w),self.ending.base.canonical_probability(w,'OTHER'))
 def test_ending_first_row(self):
  for prev in ('','a','b','ab'):self.assertEqual(sum((self.ending.first_probability(prev,c) for c in 'ab$'),F()),1)
 def test_ending_word_survival(self):self.assertEqual(sum((self.ending.word_probability('ab',w) for w in WORDS if len(w)<4),F())+sum((self.ending.prefix_probability('ab',w) for w in WORDS if len(w)==4),F()),1)
 def test_ending_stop_bound(self):
  for prev in ('','a','b'):self.assertGreaterEqual(self.ending.word_probability(prev,''),self.ending.stop_lower_bound())
 def test_invalid_ending_fit(self):
  with self.assertRaises(ValueError):self.ending.fit(PAIRS)
  with self.assertRaises(ValueError):Ending('ab').fit(())
 def test_mixture_endpoints(self):self.assertEqual(mixture(self.ending,self.edit,'ab','ba',0),self.ending.word_probability('ab','ba'));self.assertEqual(mixture(self.ending,self.edit,'ab','ba',1),self.edit.word_probability('ab','ba'))
 def test_mixture_word_survival(self):
  total=sum((mixture(self.ending,self.edit,'ab',w) for w in WORDS if len(w)<4),F());survival=sum((F(3,4)*self.ending.prefix_probability('ab',w)+F(1,4)*self.edit.prefix_probability('ab',w) for w in WORDS if len(w)==4),F());self.assertEqual(total+survival,1)
 def test_invalid_mixture_weight_alphabet(self):
  for w in (True,.25,-1,2):
   with self.assertRaises(ValueError):mixture(self.ending,self.edit,'a','a',w)
  with self.assertRaises(ValueError):mixture(self.ending,Edit('abc').fit(PAIRS),'a','a')
 def test_unfitted_queries(self):
  with self.assertRaises(ValueError):Edit('ab').word_probability('a','a')
  with self.assertRaises(ValueError):Ending('ab').word_probability('a','a')
