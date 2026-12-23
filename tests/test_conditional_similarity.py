import unittest,itertools
from collections import Counter
from src.statistics.conditional_similarity import *

def dp(a,b):
 row=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  nxt=[i]
  for j,y in enumerate(b,1):nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
  row=nxt
 return row[-1]

def fixture():
 return prepare([{'locus_id':'l1','folio_group':'f1','tokens':['abz','abz','acz','acz','acz','abz']},{'locus_id':'l2','folio_group':'f1','tokens':['acz','abz','abz','acz','abz','acz']},{'locus_id':'l3','folio_group':'f2','tokens':['adz','aez','adz','aez']}])

class ConditionalSimilarityTests(unittest.TestCase):
 def test_exhaustive_distance(self):
  words=[tuple(s) for n in range(5) for s in itertools.product('ab',repeat=n)]
  for a in words:
   for b in words:self.assertEqual(edit_category(a,b),min(2,dp(a,b)))
 def test_atomic_codes(self):
  self.assertEqual(edit_category(('X1','Y2'),('X1','Z3')),1);self.assertEqual(edit_category(('ab',),('a','b')),2)
 def test_transposition(self):self.assertEqual(edit_category(tuple('ab'),tuple('ba')),2)
 def test_roles(self):
  d=design(fixture(),'FOLIO');self.assertEqual(d['positions'][0]['role'],'first');self.assertEqual(d['positions'][5]['role'],'last');self.assertEqual(d['positions'][1]['role'],'interior')
 def test_immutable(self):
  r=prepare([{'locus_id':'x','folio_group':'f','tokens':['aa','aa','aa']}]);d=design(r,'FOLIO');self.assertEqual(d['recipients'],[]);self.assertEqual(d['support']['affected_pairs'],0);self.assertFalse(d['support']['pass'])
 def test_singleton(self):
  r=prepare([{'locus_id':'x','folio_group':'f','tokens':['abc']}]);d=design(r,'FOLIO');self.assertEqual(d['pairs'],[]);self.assertEqual(d['positions'][0]['role'],'singleton')
 def test_assignment_invariants(self):
  for scope in SCOPES:
   d=design(fixture(),scope)
   for rep in range(20):
    donor=assignment(d,rep);self.assertEqual(sorted(donor),sorted(d['recipients']));m=moved_forms(d,donor)
    for i,j in zip(d['recipients'],donor):
     a,b=d['positions'][i],d['positions'][j];self.assertEqual(a['role'],b['role']);self.assertEqual(a['folio_group'],b['folio_group'])
     if scope=='LOCUS':self.assertEqual(a['locus_id'],b['locus_id'])
    for a,b in zip(d['forms'],m):self.assertEqual((len(a),a[0],a[-1]),(len(b),b[0],b[-1]))
    self.assertEqual(Counter(d['forms']),Counter(m))
    self.assertEqual([(d['forms'][a][-1],d['forms'][b][0]) for a,b,g in d['pairs']],[(m[a][-1],m[b][0]) for a,b,g in d['pairs']])
 def test_locus_first_last_fixed(self):
  d=design(fixture(),'LOCUS');self.assertTrue(all(d['positions'][i]['role']=='interior' for i in d['recipients']))
 def test_score_decomposition(self):
  d=design(fixture(),'FOLIO');s=score(d['forms'],d['pairs'])
  for c in s['groups'].values():self.assertEqual(c['near'],c['equal']+c['one'])
  self.assertNotEqual(s['rates']['equal_group']['equal'],s['rates']['pair_weighted']['equal'])
 def test_repeatable(self):
  d=design(fixture(),'FOLIO');self.assertEqual(assignment(d,0),assignment(d,0));self.assertNotEqual(assignment(d,0),assignment(d,1))
 def test_zero_variance_summary(self):
  d=design(fixture(),'FOLIO');s=score(d['forms'],d['pairs']);a=summary(s,[s,s]);self.assertEqual(a['equal_group']['near']['residual'],0);self.assertEqual(a['equal_group']['near']['upper_rank'],1);self.assertTrue(a['equal_group']['near']['zero_reference_variance'])
 def test_synthetic_reproducibility(self):
  self.assertEqual(synthetic('copy',3),synthetic('copy',3));self.assertEqual(len(synthetic('copy',3)),64);self.assertNotEqual(synthetic('copy',3),synthetic('independent',3))
if __name__=='__main__':unittest.main()
