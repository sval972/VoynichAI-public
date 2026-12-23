import unittest
from src.statistics.pooled_layout import PooledChoices,score,ALPHABET
from src.statistics.final_variant_prediction import VariantChoices,redistribute

def event(base,ending,line='interior',marker='unmarked_unknown'):
 return dict(base=base,ending=ending,line_role=line,paragraph_role=marker,exclusions={'ALL_EVA':[]})
def fit(events):return PooledChoices(VariantChoices(events,'ALL_EVA').snapshot())
class Tests(unittest.TestCase):
 def test_empty(self):
  self.assertEqual(set(fit([]).qs('x','last','marked_end').values()),{.5})
 def test_unseen_transfer(self):
  m=fit([event('a','m','last')]*30+[event('a','r')]*30)
  q=m.qs('never','last','unknown');self.assertGreater(q['POOL_LINE'],.5);self.assertEqual(q['POOL_LINE'],q['POOL_LINE_BASE'])
 def test_balanced_null(self):
  es=[event(b,c,z,p) for b in ['a','b'] for c in 'rm' for z in ['last','interior'] for p in ['marked_end','unmarked_unknown']]
  self.assertEqual(set(fit(es).qs('a','last','marked_end').values()),{.5})
 def test_marker_alternative(self):
  es=[event('a','m',z,'marked_end') for z in ['last','interior']]*20+[event('a','r',z) for z in ['last','interior']]*20
  q=fit(es).qs('a','last','marked_end');self.assertEqual(q['POOL_LINE'],.5);self.assertGreater(q['POOL_MARKER'],.5)
 def test_empty_role(self):
  m=fit([event('a','m')]*10);q=m.qs('a','last','absent');self.assertAlmostEqual(q['POOL_LINE'],10.5/11);self.assertAlmostEqual(q['POOL_LINE_BASE'],q['POOL_LINE'])
 def test_pair(self):
  p=[1/25]*25
  for q in [.01,.5,.99]:
   new=redistribute(p,ALPHABET,q);self.assertAlmostEqual(sum(new),1);self.assertAlmostEqual(new[ALPHABET.index('r')]+new[ALPHABET.index('m')],.08)
   self.assertTrue(all(new[i]==p[i] for i,c in enumerate(ALPHABET) if c not in 'rm'))
 def test_snapshot_isolation(self):
  events=[event('a','r')];m=fit(events);before=m.snapshot();events.append(event('a','m','last'));self.assertEqual(before,m.snapshot())
 def test_eligibility_and_nonpair(self):
  model=fit([event('a','m','last')]*30);p=[1/25]*25
  for eligible,ending in [(False,'m'),(True,'x')]:
   r=dict(id='x',configuration='x',locus_id='x',token_index=1,folio_group='x',fold=0,token='a'+ending,base='a',ending=ending,line_role='last',paragraph_role='marked_end',panel='ALL_EVA',eligible=eligible,affected=False,seen_base=True,baseline_character_probabilities=[.04,.04],baseline_final_distribution=p,losses={k:9.287712379549449 for k in ['M2P','GLOBAL','BASE','LINE','MARKER']})
   result=score(r,model);self.assertEqual(set(result['losses'].values()),{9.287712379549449})
if __name__=='__main__':unittest.main()
