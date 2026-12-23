import unittest,math,itertools
import numpy as np
from src.statistics.unpaired_m import FrozenQ,solve_mass,CategoryChoices,category,rescore
from src.statistics.word_termination import TerminatingWords
class Memoryless:
 alphabet=('a','m')
 def distribution(self,context):return [.75,.25,0.] if context=='^^' else [.6,.2,.2]
class OnlyM:
 alphabet=('m',)
 def distribution(self,context):return [1.,0.] if context=='^^' else [.4,.6]
def record(w,role='last'):
 return dict(id=w,source='toy',fold=0,folio_group='f1',locus_id='f1.1',token_index=1,token=w,line_role=role,losses={'Q':2.},split='train')
def forward(solution,tol=1e-14):
 n=len(solution['alphabet']);table=np.array(solution['transition_rows']);initial=np.array(solution['first_distribution'][:-1]);one=np.array(solution['one_character_rows']);mass=(initial[:,None]*one[:,:-1]).reshape(-1);hit=np.array([s[-1]=='m' for s in solution['states']]);total=0.;other=0.
 for _ in range(10000):
  absorbed=mass*table[:,-1];total+=float(absorbed[hit].sum());other+=float(absorbed[~hit].sum());nxt=np.zeros(n*n)
  for i in range(n*n):
   for c in range(n):nxt[(i%n)*n+c]+=mass[i]*table[i,c]
  mass=nxt
  if mass.sum()<tol:break
 return total,float(mass.sum()),other
class UnpairedTests(unittest.TestCase):
 def test_analytic_memoryless(self):
  s=solve_mass(Memoryless());self.assertAlmostEqual(s['category_mass'],.2);self.assertAlmostEqual(s['one_character_word_mass'],.2);self.assertLessEqual(s['solution_error_bound'],1e-10)
 def test_single_character_excluded(self):
  s=solve_mass(OnlyM());self.assertAlmostEqual(s['category_mass'],.4);self.assertAlmostEqual(s['one_character_word_mass'],.6);self.assertEqual(category('m'),'O');self.assertEqual(category('am'),'M')
 def test_independent_forward_bounds(self):
  s=solve_mass(FrozenQ(TerminatingWords(['amam','am','a'],alphabet='am').snapshot()));lo,tail,other=forward(s);self.assertLessEqual(lo-1e-12,s['category_mass']);self.assertLessEqual(s['category_mass'],lo+tail+1e-12);self.assertAlmostEqual(lo+other+tail+s['one_character_word_mass'],1,places=12)
 def test_initial_normalization_and_saved_Q(self):
  q=TerminatingWords(['am','a','mam'],alphabet='am');f=FrozenQ(q.snapshot());self.assertEqual(f.distribution('^^')[-1],0)
  for n in range(1,5):
   for letters in itertools.product('am',repeat=n):self.assertEqual(q.score(''.join(letters)),f.score(''.join(letters)))
 def test_invalid_absorption(self):
  class Bad(OnlyM):
   def distribution(self,context):return [1.,0.]
  with self.assertRaises(ValueError):solve_mass(Bad())
 def test_invalid_probability(self):
  class Bad(Memoryless):
   def distribution(self,context):return [-.1,.9,.2]
  with self.assertRaises(ValueError):solve_mass(Bad())
 def test_finite_category_conservation(self):
  p={'m':.15,'am':.2,'bam':.1,'a':.4,'ba':.15};c=CategoryChoices([record('am')]*3+[record('a')]);z=.3
  for role in ['first','interior','last']:
   sums=dict(M_GLOBAL=0.,M_LINE=0.)
   for w,pw in p.items():
    r=record(w,role);r['losses']['Q']=-math.log2(pw);x=rescore(r,z,c)
    for k in sums:sums[k]+=2**(-x['losses'][k])
   for total in sums.values():self.assertAlmostEqual(total,1,places=12)
 def test_complement_ratio(self):
  c=CategoryChoices([]);r=record('a');x=rescore(r,.2,c);self.assertAlmostEqual(x['losses']['M_GLOBAL'],2-math.log2(.5/.8));self.assertEqual(rescore(record('am','first'),.2,c)['losses']['M_LINE'],2.)
 def test_unseen_role_and_empty_counts(self):
  c=CategoryChoices([]);self.assertEqual(c.probs('last'),dict(GLOBAL=.5,LINE=.5));c=CategoryChoices([record('am','interior')]);self.assertEqual(c.probs('last')['GLOBAL'],c.probs('last')['LINE']);self.assertAlmostEqual(c.probs('last')['GLOBAL'],.75)
 def test_holdout_and_word_rejection(self):
  r=record('am');r['split']='validation'
  with self.assertRaises(ValueError):CategoryChoices([r])
  with self.assertRaises(ValueError):category('')
  f=FrozenQ(TerminatingWords(['am']).snapshot())
  for w in ['', '$','w']:
   with self.assertRaises(ValueError):f.score(w)
if __name__=='__main__':unittest.main()
