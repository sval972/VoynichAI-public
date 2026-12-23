import itertools,math,random,unittest
from src.corpus.atomic_units import UnitMap
from src.statistics.surface_models import SurfaceModels
H='##BIT STA1 Eva-\n#=~\n<(comment)>\n#(comment)\n'
class SurfaceModelTests(unittest.TestCase):
 def model(self,body='A1 a\nB1 b\nC1 ab\n',tokens=('ab','ab','a','b','ba')):return SurfaceModels(tokens,UnitMap(H+body))
 def enumeration(self,m,n,kind):
  byword={};mass=0.;paths={}
  def visit(word,previous,weight,units):
   nonlocal mass
   if len(word)==n:
    mass+=weight;byword[word]=byword.get(word,0.)+weight;paths[word]=paths.get(word,0)+1;return
   ps=m.rows(kind,len(word),n)[previous]
   for j,spelling in enumerate(m.spellings):
    if len(word)+len(spelling)<=n:visit(word+spelling,j+1,weight*ps[j],units+[m.units[j]])
  visit('',0,1.,[]);return mass,byword,paths
 def test_all_surface_mass_and_preimages_exhaustive(self):
  m=self.model()
  for kind in ['SU','S1P']:
   for n in range(1,7):
    z,masses,paths=self.enumeration(m,n,kind);self.assertAlmostEqual(z,m.completion(kind,n)[0][0],places=12);total=0.
    for cs in itertools.product('ab',repeat=n):
     word=''.join(cs);loss,d=m.score(word,kind);total+=d['surface_probability']
     self.assertAlmostEqual(d['preimage_mass'],masses[word],places=12);self.assertEqual(d['preimage_count'],paths[word])
     self.assertAlmostEqual(loss,-math.log2(masses[word]/z),places=12)
     self.assertLessEqual(d['canonical_mass'],d['preimage_mass']*(1+1e-12))
    self.assertAlmostEqual(total,1.,places=12)
 def test_multiple_encodings_are_summed(self):
  m=self.model();_,d=m.score('ab','SU');self.assertEqual(d['preimage_count'],2)
  self.assertGreater(d['preimage_mass'],d['canonical_mass']);self.assertLess(d['canonical_preimage_share'],1.)
 def test_generation_transition_mass_all_states(self):
  m=self.model()
  for kind in ['SU','S1P']:
   for n in range(1,7):
    for i in range(n):
     for s in range(len(m.states)):
      ps=m.conditional(kind,n,i,s);self.assertAlmostEqual(sum(ps),1.,places=11)
      self.assertTrue(all(p==0 for p,w in zip(ps,m.widths) if i+w>n))
 def test_single_character_reduction(self):
  m=self.model('A1 a\nB1 b\n')
  for kind in ['SU','S1P']:
   word='aabbab';mass=1.;prev=0
   for i,c in enumerate(word):
    j=m.spellings.index(c);mass*=m.rows(kind,i,len(word))[prev][j];prev=j+1
   loss,d=m.score(word,kind);self.assertAlmostEqual(d['length_normalizer'],1.);self.assertAlmostEqual(d['surface_probability'],mass)
   self.assertEqual(d['preimage_count'],1)
 def test_decoded_offsets_for_fitting(self):
  m=self.model(tokens=('aba',));self.assertEqual(m.tables['S1P'][('C1',0,0)]['A1'],1)
  self.assertNotIn(('C1',0,1),m.tables['S1P'])
 def test_unseen_units_stay_positive(self):
  m=self.model(tokens=('a',));self.assertTrue(all(p>0 for p in m.distribution('SU')))
  for kind in ['SU','S1P']:self.assertTrue(math.isfinite(m.score('bbb',''+kind)[0]))
 def test_generated_length_and_replay(self):
  m=self.model()
  for kind in ['SU','S1P']:
   a=random.Random(8);b=random.Random(8)
   for n in range(1,20):
    x=m.generate(n,kind,a);self.assertEqual(x,m.generate(n,kind,b));self.assertEqual(len(x[0]),n);self.assertEqual(m.mapper.decode(x[1]),x[0])
 def test_invalid_requests_and_missing_singletons(self):
  m=self.model()
  for word in ['', 'a b','a?','A']:
   with self.assertRaises(ValueError):m.score(word,'SU')
  for length in [0,-1,1.5]:
   with self.assertRaises(ValueError):m.completion('SU',length)
  with self.assertRaises(ValueError):m.completion('bad',2)
  with self.assertRaises(ValueError):self.model('C1 ab\n',tokens=('ab',))
if __name__=='__main__':unittest.main()
