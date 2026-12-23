import unittest,itertools
from collections import Counter
from fractions import Fraction
from src.statistics.conditional_layout import distribution,total,analyze

def table(n,l,m,x):return dict(interior_r=n-l-m+x,interior_m=m-x,last_r=l-x,last_m=x)
class Tests(unittest.TestCase):
 def test_exhaustive_margins(self):
  for n in range(8):
   for l in range(n+1):
    for m in range(n+1):
     counts=Counter(sum(i<l for i in chosen) for chosen in itertools.combinations(range(n),m));x=min(counts);lo,ws,den,ex=distribution(table(n,l,m,x));self.assertEqual(dict(counts),{lo+i:w for i,w in enumerate(ws)});self.assertEqual(sum(ws),den)
 def test_joint(self):
  ss=[dict(counts=table(4,2,2,2)),dict(counts=table(3,1,1,1))];r=total(ss);hist=Counter()
  for a in itertools.combinations(range(4),2):
   for b in itertools.combinations(range(3),1):hist[sum(i<2 for i in a)+sum(i<1 for i in b)]+=1
  self.assertEqual({r['distribution']['offset']+i:int(w) for i,w in enumerate(r['distribution']['weights'])},dict(hist))
 def test_empty(self):
  r=total([]);self.assertEqual(r['distribution'],dict(offset=0,weights=['1'],denominator='1'));self.assertEqual(r['upper_tail']['decimal'],1)
 def test_deterministic(self):
  r=total([dict(counts=table(5,5,2,2))]);self.assertEqual(r['excess']['decimal'],0);self.assertEqual(r['upper_tail']['decimal'],1)
 def test_bad(self):
  with self.assertRaises(ValueError):distribution(table(1,1,2,0))
 def test_folio_omission(self):
  ss=[dict(context=['a',g],counts=table(2,1,1,x),variable=True,occurrences=2) for g,x in [('f1',1),('f2',0)]];r=analyze(ss,True);self.assertEqual(r['reference']['excess']['decimal'],0);self.assertEqual(r['leave_one_folio_out']['f1']['excess']['decimal'],-.5);self.assertEqual(r['leave_one_folio_out']['f2']['excess']['decimal'],.5)
 def test_label_symmetry(self):
  c=table(8,3,5,2);d=dict(interior_r=c['interior_m'],interior_m=c['interior_r'],last_r=c['last_m'],last_m=c['last_r']);a,b=distribution(c),distribution(d);self.assertEqual(a[1],list(reversed(b[1])));self.assertEqual(a[2],b[2])
if __name__=='__main__':unittest.main()
