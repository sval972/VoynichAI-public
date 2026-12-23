import unittest,itertools,math
from src.statistics.word_termination import TerminatingWords,pair_info,TailChoices,score_word,logsum2,RELATIONS
from src.statistics.development_models import partition
class Letters:
 def encode(self,w):return list(w),[dict(start=i,end=i+1,code=c) for i,c in enumerate(w)]
 def decode(self,u):return ''.join(u)
class Crossing(Letters):
 def encode(self,w):
  if w=='aiin':return ['aii','n'],[dict(start=0,end=3,code='aii'),dict(start=3,end=4,code='n')]
  return super().encode(w)
class Finite:
 def __init__(self,p):self.p=p;self.vocabulary=set(p)
 def score(self,w):return -math.log2(self.p[w]),[self.p[w]]
def row(word,relation,role='last',mapping=None,panel='ALL_EVA'):
 return dict(token=word,line_role=role,families={relation:pair_info(word,role,relation,mapping or Letters(),panel)})
class WordTests(unittest.TestCase):
 def test_hand_probabilities(self):
  q=TerminatingWords(['ab','a'],alphabet='ab',alpha=1,strength=1);self.assertAlmostEqual(q.distribution('^^')[0],67/69);self.assertEqual(q.distribution('^^')[-1],0);self.assertAlmostEqual(q.score('a')[0],-math.log2((67/69)*(35/72)));self.assertEqual(q.u['$'],2)
 def test_finite_prefix_conservation(self):
  q=TerminatingWords(['aba','b'],alphabet='ab');mass=0
  for n in range(1,8):
   for chars in itertools.product('ab',repeat=n):mass+=2**(-q.score(''.join(chars))[0])
  survival=0
  for chars in itertools.product('ab',repeat=7):
   w=''.join(chars);p=q.score(w)[1];survival+=math.prod(p[:-1])*(1-p[-1])
  self.assertAlmostEqual(mass+survival,1,places=12);self.assertGreater(survival,0);self.assertGreater(q.snapshot()['minimum_noninitial_eos_probability'],0)
 def test_unseen_context(self):
  q=TerminatingWords(['a'],alphabet='ab');self.assertAlmostEqual(sum(q.distribution('bb')),1);self.assertGreater(min(q.distribution('bb')),0)
 def test_symbols_rejected(self):
  for word in ['', 'a$', '^a','w']:
   with self.assertRaises(ValueError):TerminatingWords([word])
  q=TerminatingWords(['ar'])
  for word in ['', '$','^','w']:
   with self.assertRaises(ValueError):q.score(word)
 def test_long_word_and_logsum(self):
  q=TerminatingWords(['a'],alphabet='ab');bits,_=q.score('b'*4000);self.assertTrue(math.isfinite(bits));self.assertGreater(bits,1000);self.assertAlmostEqual(logsum2(-20000,-20000),-19999)
 def test_pair_involution(self):
  for rel,tails in RELATIONS.items():
   a=pair_info('xo'+tails[0],'last',rel,Letters(),'ALL_EVA');b=pair_info('xo'+tails[1],'last',rel,Letters(),'ALL_EVA');self.assertEqual(a['words'],b['words']);self.assertNotEqual(a['side'],b['side']);self.assertTrue(a['affected'] and b['affected'])
 def test_empty_base_and_first(self):
  self.assertFalse(pair_info('m','last','RM',Letters(),'ALL_EVA')['affected']);self.assertFalse(pair_info('am','first','RM',Letters(),'ALL_EVA')['affected'])
 def test_canonical_symmetry(self):
  for w in ['am','aiin']:
   self.assertFalse(pair_info(w,'last','IIN_M',Crossing(),'STA_BOUNDARY')['affected']);self.assertTrue(pair_info(w,'last','IIN_M',Crossing(),'ALL_EVA')['affected'])
 def test_zero_choice(self):
  c=TailChoices([],'RM');self.assertEqual(c.q('last'),dict(GLOBAL=.5,LINE=.5));self.assertEqual(c.snapshot()['role_counts']['interior'],dict(A=0,B=0))
 def test_role_backoff(self):
  c=TailChoices([row('ar','RM','interior'),row('br','RM','interior'),row('am','RM')],'RM');self.assertAlmostEqual(c.q('last')['GLOBAL'],.375);self.assertAlmostEqual(c.q('last')['LINE'],8.5/21);self.assertAlmostEqual(c.q('interior')['LINE'],7.5/22)
 def test_finite_mass_unequal_lengths(self):
  p={'aiin':.1,'am':.2,'biin':.25,'bm':.15,'x':.2,'m':.1};q=Finite(p);choices={'IIN_M':TailChoices([row('aiin','IIN_M')]*4+[row('am','IIN_M')],'IIN_M')}
  for role in ['first','interior','last']:
   for panel in ['ALL_EVA','STA_BOUNDARY']:
    for mode in ['GLOBAL','LINE']:
     total=sum(2**(-score_word(row(w,'IIN_M',role,Crossing(),panel),q,choices)['losses']['IIN_M_'+mode]) for w in p);self.assertAlmostEqual(total,1,places=12)
 def test_no_length_normalization_before_mass(self):
  q=Finite({'am':.04,'aiin':.01});choices={'IIN_M':TailChoices([],'IIN_M')};r=score_word(row('am','IIN_M'),q,choices);self.assertAlmostEqual(r['losses']['IIN_M_GLOBAL'],-math.log2(.025));self.assertNotAlmostEqual(r['losses']['IIN_M_GLOBAL'],-math.log2((.04**.5+.01**.25)*.5))
 def test_independent_families_not_transitive(self):
  q=Finite({'am':.2,'ar':.1,'al':.15,'aiin':.05});families={rel:pair_info('am','last',rel,Letters(),'ALL_EVA') for rel in RELATIONS};choices={rel:TailChoices([],rel) for rel in RELATIONS};r=score_word(dict(token='am',line_role='last',families=families),q,choices);self.assertAlmostEqual(2**-r['losses']['RM_GLOBAL'],.15);self.assertAlmostEqual(2**-r['losses']['IIN_M_GLOBAL'],.125);self.assertAlmostEqual(2**-r['losses']['LM_GLOBAL'],.175)
 def test_folio_and_holdout_guard(self):
  rows=[dict(split='train',folio_group='f'+str(i)) for i in range(5)];folds={'f'+str(i):i for i in range(5)};fit,ev=partition(rows,folds,2);self.assertEqual([r['folio_group'] for r in ev],['f2']);self.assertNotIn('f2',[r['folio_group'] for r in fit]);rows[0]['split']='test'
  with self.assertRaises(ValueError):partition(rows,folds,2)
if __name__=='__main__':unittest.main()
