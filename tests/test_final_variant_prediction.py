import itertools,math,unittest
from copy import deepcopy
from src.statistics.final_variant_prediction import VariantChoices,JointModels,MODELS,PANELS,redistribute,score_event
from src.statistics.development_models import partition

def event(word,role='interior',marker='unmarked_unknown',compatible=True):
 reasons=[]
 if len(word)<2:reasons.append('empty_base')
 if role not in ('interior','last'):reasons.append('first_or_only_position')
 return dict(token=word,base=word[:-1],ending=word[-1],line_role=role,paragraph_role=marker,
   exclusions={'ALL_EVA':reasons,'STA_STANDALONE':reasons+([] if compatible else ['incompatible_units'])})

class PredictionTests(unittest.TestCase):
 def test_pair_mass_and_others(self):
  p=[.1,.6,.3];q=redistribute(p,'arm',.9)
  self.assertEqual(q[0],p[0]);self.assertAlmostEqual(q[1]+q[2],.9);self.assertEqual(p,[.1,.6,.3])
  for v in [0,1,-.1,float('nan')]:
   with self.assertRaises(ValueError):redistribute(p,'arm',v)
 def test_hand_shrinkage(self):
  c=VariantChoices([event('ar'),event('am'),event('am','last')],'ALL_EVA')
  g=2.5/4;b=(2+20*g)/23;q=c.qs('a','last','unmarked_unknown')
  self.assertAlmostEqual(q['GLOBAL'],g);self.assertAlmostEqual(q['BASE'],b)
  self.assertAlmostEqual(q['LINE'],(1+20*b)/21)
  self.assertEqual(c.qs('unseen','last','unmarked_unknown')['LINE'],g)
  self.assertEqual(c.qs('a','interior','marked_end')['MARKER'],b)
 def test_zero_events(self):
  c=VariantChoices([],'ALL_EVA');self.assertTrue(all(v==.5 for v in c.qs('a','last','marked_end').values()))
 def test_exclusion_and_unchanged_realizations(self):
  c=VariantChoices([event('am')]*10,'ALL_EVA');m=JointModels(['ar','am','aa','r'],alphabet='arm')
  for e in [event('ar','first'),event('r'),event('aa')]:
   s=score_event(m,c,e);self.assertEqual(len(set(s['losses'].values())),1)
  sc=VariantChoices([event('am')]*10,'STA_STANDALONE');e=event('ar',compatible=False)
  self.assertEqual(len(set(score_event(m,sc,e)['losses'].values())),1)
 def test_all_original_strings_normalize(self):
  train=[event('ar'),event('am','last'),event('arr'),event('amm','last')]*3
  m=JointModels([e['token'] for e in train],alphabet='arm')
  for panel in PANELS:
   c=VariantChoices(train,panel)
   for role,marker,length in itertools.product(['first','interior','last'],['marked_end','unmarked_unknown'],range(1,5)):
    sums={k:[] for k in MODELS}
    for chars in itertools.product('arm',repeat=length):
     word=''.join(chars);e=event(word,role,marker,compatible=word[:-1].endswith('a'))
     s=score_event(m,c,e)
     for k,v in s['losses'].items():sums[k].append(2**-v)
    for vals in sums.values():self.assertAlmostEqual(math.fsum(vals),1,places=12)
 def test_synthetic_line_positive(self):
  train=([event('ar')]*90+[event('am')]*10+[event('ar','last')]*10+[event('am','last')]*90)
  c=VariantChoices(train,'ALL_EVA');m=JointModels([e['token'] for e in train],alphabet='arm')
  scores=[score_event(m,c,e) for e in train]
  line=sum(s['losses']['LINE'] for s in scores)
  self.assertLess(line,sum(s['losses']['BASE'] for s in scores)-50)
  self.assertLess(line,sum(s['losses']['MARKER'] for s in scores)-50)
 def test_synthetic_balanced_null(self):
  train=[event('a'+c,role,mark) for c,role,mark in itertools.product('rm',['interior','last'],['marked_end','unmarked_unknown'])]*20
  fit=VariantChoices(train,'ALL_EVA')
  for e in train:self.assertTrue(all(v==.5 for v in fit.qs(e['base'],e['line_role'],e['paragraph_role']).values()))
 def test_evaluation_mutation_isolation(self):
  rr=[dict(split='train',folio_group='f1',tokens=['ar','am']),dict(split='train',folio_group='f2',tokens=['aa'])];folds={'f1':0,'f2':1}
  def fitted(records):
   fit,_=partition(records,folds,1);ev=[event(t) for r in fit for t in r['tokens']]
   return JointModels([e['token'] for e in ev]).snapshot(),VariantChoices(ev,'ALL_EVA').snapshot()
  a=fitted(rr);rr[1]['tokens']=['unknown','mmmmmm'];self.assertEqual(a,fitted(rr))
  rr[1]['split']='test'
  with self.assertRaises(ValueError):fitted(rr)
 def test_scoring_does_not_change_fit_counts(self):
  c=VariantChoices([event('ar')],'ALL_EVA');before=deepcopy(c.snapshot())
  c.qs('unseen','last','marked_end');self.assertEqual(before,c.snapshot())
 def test_panel_counts_and_capacity(self):
  rows=[event('ar'),event('am','last'),event('ir',compatible=False),event('r'),event('am','first')]
  a=VariantChoices(rows,'ALL_EVA');s=VariantChoices(rows,'STA_STANDALONE')
  self.assertEqual(sum(a.global_counts.values()),3);self.assertEqual(sum(s.global_counts.values()),2)
  ss=s.snapshot();self.assertEqual(ss['choice_rows']['LINE'],4);self.assertLessEqual(ss['choice_rows']['LINE'],ss['binary_conditional_row_bound'])
if __name__=='__main__':unittest.main()
