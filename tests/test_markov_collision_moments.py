import unittest,itertools,math
import numpy as np
from src.statistics.markov_collision_moments import length_moments
from src.statistics.word_termination import TerminatingWords

def enumerate_moments(q,length):
 mass=moment=0.
 for chars in itertools.product(q.alphabet,repeat=length):
  w=''.join(chars);p=2**(-q.score(w)[0]);c=sum(a==b for i,a in enumerate(w) for b in w[i+1:]);mass+=p;moment+=p*c
 return mass,moment
class Uniform:
 alphabet=('a','b','c')
 def distribution(self,ctx):return [1/3]*3+[0] if ctx=='^^' else [.2,.2,.2,.4]
class MomentTests(unittest.TestCase):
 def test_uniform_closed_form(self):
  for r in length_moments(Uniform(),12)['moments']:
   n=r['length'];self.assertAlmostEqual(r['length_mass'],.6**(n-1)*.4,places=13);self.assertAlmostEqual(r['expected_pairs'],n*(n-1)/6,places=12)
 def test_enumeration(self):
  for words in [['a','b','aaa','ab','ba'],['abcc','cab','cc','a','abcabc']]:
   q=TerminatingWords(words,alphabet=('a','b','c'))
   for r in length_moments(q,6)['moments']:
    z,g=enumerate_moments(q,r['length']);self.assertAlmostEqual(r['length_mass'],z,places=12);self.assertAlmostEqual(r['collision_mass'],g,places=12)
 def test_eos_conditioning(self):
  q=TerminatingWords(['a']*30+['bbbb','bbab']*10,alphabet=('a','b'));r=length_moments(q,2)['moments'][1];z,g=enumerate_moments(q,2);self.assertAlmostEqual(r['expected_pairs'],g/z,places=12)
  prefix=[]
  for a,b in itertools.product(q.alphabet,repeat=2):prefix.append((q.distribution('^^')[q.symbols.index(a)]*q.distribution('^'+a)[q.symbols.index(b)],a==b))
  survival_only=sum(p*c for p,c in prefix)/sum(p for p,c in prefix);self.assertGreater(abs(survival_only-r['expected_pairs']),.001)
 def test_one_character(self):self.assertEqual(length_moments(Uniform(),1)['moments'][0]['expected_pairs'],0)
 def test_one_symbol(self):
  q=TerminatingWords(['a','aaaa'],alphabet=('a',))
  for r in length_moments(q,7)['moments']:self.assertAlmostEqual(r['expected_pairs'],r['length']*(r['length']-1)/2,places=12)
 def test_mass_accounting(self):
  q=TerminatingWords(['aa','abc','bbb'],alphabet=('a','b','c'))
  for r in length_moments(q,20)['moments']:self.assertAlmostEqual(r['mass_total'],1,places=12)
 def test_invalid_rows(self):
  class Bad(Uniform):
   def distribution(self,ctx):return [1,1,1,0]
  with self.assertRaises(ValueError):length_moments(Bad(),2)
 def test_invalid_length(self):
  for x in [0,-1,1.5]:
   with self.assertRaises(ValueError):length_moments(Uniform(),x)
if __name__=='__main__':unittest.main()
